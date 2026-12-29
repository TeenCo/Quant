//! Single-instrument replay. Only unit cash flows are independent of account state.
use super::*;
#[path = "schedule_bank.rs"]
mod bank;
#[path = "capped.rs"]
mod capped;

#[derive(Default, Clone, Copy)]
struct Route {
    entry: f64,
    risk: f64,
    scale: f64,
    mark: [f64; 4],
    fill: f64,
    end: usize,
    flags: u8,
    status: u8,
    lot: f64,
    exit_lot: f64,
    // Scores at unit size. Error and interval hits still use realized bps.
    metrics: [[f64; 6]; 2],
    scored: bool,
}
impl Route {
    fn size(&self, p: &Pack, equity: f64) -> Result<f64, usize> {
        if self.status != 0 {
            return Err(self.status as usize);
        }
        let l = p.limits;
        let r = &p.terms[0];
        let cap = (l[1] * equity).min(r[10]);
        let budget = l[4] * equity;
        if cap <= 0. || budget <= 0. {
            return Err(6);
        }
        let mut q = (cap / self.entry).min(budget / self.risk);
        if l[7] == 2. {
            q = q.min(500. / self.entry)
        } else {
            q *= self.scale
        }
        q = grid(q.min(r[8]), self.lot);
        if allowed(q, self.entry, r) {
            Ok(q)
        } else {
            Err(7)
        }
    }
    fn build(p: &Pack, j: usize, d: usize) -> Self {
        let r = &p.terms[0];
        let b = &p.bars[j];
        let mut route = Self::default();
        if b[0] != 0. {
            route.status = b[0] as u8;
            return route;
        }
        if d == 0 && r[9] != 0. {
            route.status = 5;
            return route;
        }
        let s = if d == 1 { 1. } else { -1. };
        let entry = if d == 1 { b[7] + r[0] } else { b[3] - r[0] };
        let dist = entry * b[11];
        let stop = entry - s * r[2] * dist;
        let target = entry + s * r[3] * dist;
        if stop.min(target) <= r[0] {
            route.status = 6;
            return route;
        }
        let mut pos = Pos {
            key: j,
            s,
            entry,
            mark: entry,
            stop,
            initial: stop,
            target,
            dist,
            qty: 1.,
            ..Default::default()
        };
        route.entry = entry;
        route.lot = b[12];
        route.risk = pos.risk(r);
        route.scale = if p.limits[7] < 2. {
            let v = &p.f[j][d][p.limits[7] as usize];
            0.25 + 0.75 * v[1] * (1. - 0.5 * v[9])
        } else {
            1.
        };
        for i in j..p.bars.len() {
            let (reason, fill) = pos.step(&p.bars[i], r);
            if reason != 0 {
                route.end = i;
                route.fill = fill;
                route.flags = pos.suspect as u8 + 2 * pos.adverse as u8 + 4 * (reason == 8) as u8;
                route.mark[i - j] = pos.net(fill, r);
                route.exit_lot = p.bars[i][13];
                if route.flags & 5 == 0 && p.f[j][d][0][0] >= 30. {
                    route.scored = true;
                    let mut tmp = [0.; 34];
                    score(&mut tmp, p, &pos, route.mark[i - j], 1.);
                    for (k, v) in p.f[j][d].iter().enumerate() {
                        let a = 19 + 5 * k;
                        route.metrics[k] = [tmp[a], tmp[a + 1], v[7], tmp[a + 3], v[10], v[12]];
                    }
                }
                return route;
            }
            route.mark[i - j] = pos.net(pos.mark - s * r[0], r);
        }
        panic!("unclosed route")
    }
}
struct Plan {
    cache: Option<capped::Cache>,
    paths: Vec<[Route; 2]>,
    day: Vec<usize>,
    last: usize,
    // If neither side can enter at initial equity, no schedule can change equity.
    flat: Option<Output>,
}
impl Plan {
    fn new(p: &Pack) -> Option<Self> {
        if p.terms.len() != 1
            || p.terms[0][5] > 4.
            || p.terms[0][5] < 1.
            || p.limits[0] * (1. - p.limits[8]) >= p.limits[0]
        {
            return None;
        }
        let first = p.events[1][3];
        let mut day = Vec::new();
        for (j, pair) in p.events.chunks_exact(2).enumerate() {
            if pair[0][0] != j as f64
                || pair[1][0] != j as f64
                || pair[0][2] != 1.
                || pair[1][2] != 0.
                || pair[1][3] < first
                || first <= 0.
            {
                return None;
            }
            day.push((pair[1][3] - first) as usize + 1);
        }
        let last = *day.last().unwrap();
        assert!(last < 396);
        let paths: Vec<_> = (0..day.len())
            .map(|j| [Route::build(p, j, 0), Route::build(p, j, 1)])
            .collect();
        let flat = paths
            .iter()
            .flatten()
            .all(|t| t.size(p, p.limits[0]).is_err())
            .then(|| replay(p, &vec![0; day.len()], &mut []));
        let cache = capped::Cache::build(p, &paths, flat.is_some());
        let cache_used = cache.is_some();
        Some(Self {
            cache,
            paths: if cache_used { Vec::new() } else { paths },
            day,
            last,
            flat,
        })
    }
    fn run(&self, p: &Pack, signal: &[i8]) -> Output {
        let l = p.limits;
        let r = &p.terms[0];
        let mut out: Output = [0.; 34];
        let mut days = [f64::NAN; 396];
        let (mut balance, mut peak) = (l[0], l[0]);
        let (mut win, mut loss, mut nw, mut nl) = (0., 0., 0., 0.);
        let mut j = 0;
        while j < signal.len() {
            let s = signal[j];
            if s == 0 {
                j += 1;
                continue;
            }
            let t = &self.paths[j][(s > 0) as usize];
            let q = match t.size(p, balance) {
                Ok(q) => q,
                Err(status) => {
                    if status >= 4 {
                        out[6 + status] += 1.
                    }
                    j += 1;
                    continue;
                }
            };
            assert!(t.fill > 0.);
            out[14] = out[14].max(t.entry * q / balance);
            out[15] = out[15].max(t.risk * q / balance);
            out[9] += (t.end - j) as f64;
            for i in j..=t.end {
                let eq = balance + q * t.mark[i - j];
                peak = peak.max(eq);
                // A halt can force a different exit on the next available open.
                if eq <= peak * (1. - l[8]) {
                    return replay(p, signal, &mut []);
                }
                out[2] = out[2].max(1. - eq / peak);
                days[self.day[i]] = eq;
            }
            let pnl = q * t.mark[t.end - j];
            balance += pnl;
            if pnl > 0. {
                win += pnl;
                nw += 1.
            } else if pnl < 0. {
                loss -= pnl;
                nl += 1.
            }
            out[3] += 1.;
            out[6] += q * r[1] * (t.entry + t.fill);
            out[7] += 2. * r[0] * q;
            out[16] += (t.flags & 1) as f64;
            let ok = allowed(q, t.fill, r) && grid(q, t.exit_lot) == q;
            out[17] += (!ok) as u8 as f64;
            if ok && t.scored {
                let bps = pnl * 1e4 / (t.entry * q);
                if (bps > 0.) != (t.mark[t.end - j] * 1e4 / t.entry > 0.) {
                    return replay(p, signal, &mut []);
                }
                out[18] += 1.;
                for (k, &[win_err, adv_err, ev, log, low, high]) in t.metrics.iter().enumerate() {
                    let a = 19 + 5 * k;
                    out[a] += win_err;
                    out[a + 1] += adv_err;
                    out[a + 2] += (ev - bps).abs();
                    out[a + 3] += log;
                    out[a + 4] += (low <= bps && bps <= high) as u8 as f64;
                }
            }
            j = t.end + 1;
        }
        out[8] = signal.len() as f64 - out[9] - out[3];
        finish(out, l, balance, days, self.last, false, win, loss, nw, nl)
    }
}

/// # Safety
/// Caller validates shapes as in replay_batch plus width*n signed votes and
/// one lexicographic starting combination per worker.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn fused_batch(
    n: usize,
    m: usize,
    k: usize,
    workers: usize,
    width: usize,
    votes: usize,
    events: *const Event,
    bars: *const Bar,
    terms: *const Rule,
    f: *const Forecast,
    limits: *const f64,
    rows: *const i8,
    first: *const usize,
    out: *mut Output,
) -> i32 {
    std::panic::catch_unwind(|| {
        assert!(n > 0 && m > 0 && (1..=4).contains(&k) && (1..=16).contains(&workers));
        let chunk = m.div_ceil(workers);
        let (p, x, ix, y) = unsafe {
            (
                Pack {
                    events: read(events, 2 * n),
                    bars: read(bars, n),
                    terms: read(terms, k),
                    f: read(f, n),
                    limits: read(limits, 9),
                },
                read(rows, width * n),
                read(first, m.div_ceil(chunk) * votes),
                write(out, m),
            )
        };
        let plan = Plan::new(&p);
        let run = |dest: &mut [Output], start: &[usize]| {
            if let Some(plan) = &plan
                && let Some(cache) = &plan.cache
            {
                bank::prefixes(x, n, start, dest.len(), |i, a, b, t| {
                    dest[i] = cache.run(&p, plan, a, b, t);
                });
                return;
            }
            bank::enumerate(x, n, start, dest.len(), |i, s| {
                dest[i] = match &plan {
                    Some(a) => a.run(&p, s),
                    None => replay(&p, s, &mut []),
                };
            });
        };
        std::thread::scope(|scope| {
            for (dest, start) in y.chunks_mut(chunk).zip(ix.chunks_exact(votes)) {
                let run = &run;
                scope.spawn(move || run(dest, start));
            }
        });
    })
    .map_or(-1, |_| 0)
}
