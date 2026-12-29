//! Path-dependent replay of supplied entry schedules. No candidate generation or ranking.
use std::slice::{from_raw_parts as read, from_raw_parts_mut as write};
type Bar = [f64; 18];
type Event = [f64; 10];
type Rule = [f64; 11];
type Forecast = [[[f64; 43]; 2]; 2];
type Output = [f64; 34];
type Trace = [f64; 8];

#[derive(Default, Copy, Clone)]
struct Pos {
    key: usize,
    s: f64,
    qty: f64,
    entry: f64,
    mark: f64,
    stop: f64,
    initial: f64,
    target: f64,
    dist: f64,
    age: usize,
    suspect: bool,
    adverse: bool,
    force: bool,
}
impl Pos {
    fn risk(&self, r: &Rule) -> f64 {
        self.qty
            * (self.s * (self.mark - self.stop) + r[0] + r[1] * (self.entry + self.stop.abs()))
                .max(0.)
    }
    fn net(&self, price: f64, r: &Rule) -> f64 {
        self.qty * (self.s * (price - self.entry) - r[1] * (self.entry + price))
    }
    fn step(&mut self, b: &Bar, r: &Rule) -> (usize, f64) {
        let s = self.s;
        let (o, mut bad, good, c) = if s > 0. {
            (b[3], b[5], b[4], b[6])
        } else {
            (b[7], b[8], b[9], b[10])
        };
        self.suspect |= b[2] != 0.;
        self.mark = c;
        self.age += 1;
        let (reason, price) =
            if self.force || s * (o - self.stop) <= 0. || s * (o - self.target) >= 0. {
                bad = o;
                (
                    if self.force {
                        1
                    } else if s * (o - self.stop) <= 0. {
                        2
                    } else {
                        3
                    },
                    o,
                )
            } else if s * (bad - self.stop) <= 0. {
                (if self.stop == self.initial { 4 } else { 5 }, self.stop)
            } else if s * (good - self.target) >= 0. {
                (6, self.target)
            } else if self.age >= r[5] as usize {
                (7, c)
            } else if b[1] != 0. {
                (8, c)
            } else {
                (0, c)
            };
        self.adverse |= s * (bad - self.entry) <= -0.5 * (self.entry - self.initial).abs();
        if reason == 0 && r[4] > 0. {
            self.stop = s * (s * self.stop).max(s * c - r[4] * self.dist);
        }
        (reason, price - s * r[0])
    }
}
// Integer or reciprocal-decimal venue increments. Repair a product rounded over a lot edge.
fn grid(n: f64, g: f64) -> f64 {
    if g == 0. {
        return n;
    }
    if g < 0. {
        return (n / (-g)).floor() * (-g);
    }
    let i = (n * g).floor();
    if i / g > n {
        (i - 1.) / g
    } else if (i + 1.) / g <= n {
        (i + 1.) / g
    } else {
        i / g
    }
}
fn allowed(q: f64, price: f64, r: &Rule) -> bool {
    q > 0. && q >= r[7] && q <= r[8] && q * price >= r[6]
}
struct Pack<'a> {
    events: &'a [Event],
    bars: &'a [Bar],
    terms: &'a [Rule],
    f: &'a [Forecast],
    limits: &'a [f64],
}
fn linked(e: &Event, n: usize, a: usize, b: usize, threshold: f64) -> bool {
    if a == b {
        return true;
    }
    let (i, j) = (a.min(b), a.max(b));
    e[4 + i * (2 * n - i - 1) / 2 + (j - i - 1)] >= threshold
}
fn replay(p: &Pack, signal: &[i8], trace: &mut [Trace]) -> Output {
    let l = p.limits;
    let mode = l[7] as usize;
    let mut out: Output = [0.; 34];
    let (mut balance, mut equity, mut peak) = (l[0], l[0], l[0]);
    let mut halted = false;
    let mut holdings = [Pos::default(); 4];
    let mut order = [0usize; 4];
    let mut active = 0;
    let (mut win, mut loss, mut nw, mut nl) = (0., 0., 0., 0.);
    let mut days = [f64::NAN; 396];
    let (mut first, mut last) = (0usize, 0usize);
    for e in p.events {
        let j = e[0] as usize;
        let a = e[1] as usize;
        let r = &p.terms[a];
        if e[2] != 0. {
            if holdings[a].qty != 0. {
                holdings[a].force = halted && p.bars[j][0] != 1.;
                out[9] += 1.;
                if !trace.is_empty() {
                    trace[j][0] = 9.;
                }
                continue;
            }
            let side = signal[j];
            if side == 0 && trace.is_empty() {
                out[8] += 1.;
                continue;
            }
            let b = &p.bars[j];
            let mut status = if b[0] != 0. {
                b[0] as usize
            } else if side == 0 {
                3
            } else if halted {
                4
            } else if side < 0 && r[9] != 0. {
                5
            } else {
                0
            };
            if status == 0 {
                let s = side as f64;
                let entry = if side > 0 { b[7] + r[0] } else { b[3] - r[0] };
                let dist = entry * b[11];
                let stop = entry - s * r[2] * dist;
                let target = entry + s * r[3] * dist;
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
                let (mut risk, mut gross, mut cluster) = (0., 0., 0.);
                for &k in &order[..active] {
                    let other = &holdings[k];
                    risk += other.risk(&p.terms[k]);
                    gross += other.qty * other.mark;
                    if linked(e, p.terms.len(), a, k, l[6]) {
                        cluster += other.qty * other.mark;
                    }
                }
                if active > 1 {
                    for &k in &order[..active] {
                        if linked(e, p.terms.len(), a, k, l[6]) {
                            let mut total = 0.;
                            for &z in &order[..active] {
                                if linked(e, p.terms.len(), k, z, l[6]) {
                                    total += holdings[z].qty * holdings[z].mark;
                                }
                            }
                            cluster = cluster.max(total);
                        }
                    }
                }
                let cap = (l[1] * equity)
                    .min(l[2] * equity - gross)
                    .min(l[3] * equity - cluster)
                    .min(r[10]);
                let budget = (l[4] * equity).min(l[5] * equity - risk);
                if cap <= 0. || budget <= 0. || stop.min(target) <= r[0] {
                    status = 6;
                } else {
                    let unit_risk = pos.risk(r);
                    let mut q = (cap / entry).min(budget / unit_risk);
                    if mode < 2 {
                        let f = &p.f[j][(side > 0) as usize][mode];
                        q *= 0.25 + 0.75 * f[1] * (1. - 0.5 * f[9]);
                    } else if mode == 2 {
                        q = q.min(500. / entry);
                    }
                    q = grid(q.min(r[8]), b[12]);
                    if !allowed(q, entry, r) {
                        status = 7;
                    } else {
                        pos.qty = q;
                        holdings[a] = pos;
                        order[active] = a;
                        active += 1;
                        out[14] = out[14].max((gross + entry * q) / equity);
                        out[15] = out[15].max((risk + unit_risk * q) / equity);
                        if !trace.is_empty() {
                            trace[j][1] = q;
                            trace[j][2] = entry;
                        }
                    }
                }
            }
            if status != 0 {
                out[8] += 1.;
                if status >= 4 {
                    out[6 + status] += 1.;
                }
            }
            if !trace.is_empty() {
                trace[j][0] = status as f64;
            }
        } else {
            if holdings[a].qty != 0. {
                let pos = &mut holdings[a];
                let b = &p.bars[j];
                let (reason, fill) = pos.step(b, r);
                if reason != 0 {
                    assert!(fill > 0.);
                    let q = pos.qty;
                    let pnl = pos.net(fill, r);
                    balance += pnl;
                    if pnl > 0. {
                        win += pnl;
                        nw += 1.;
                    } else if pnl < 0. {
                        loss -= pnl;
                        nl += 1.;
                    }
                    out[3] += 1.;
                    out[6] += q * r[1] * (pos.entry + fill);
                    out[7] += 2. * r[0] * q;
                    out[16] += pos.suspect as u8 as f64;
                    let ok = allowed(q, fill, r) && grid(q, b[13]) == q;
                    out[17] += (!ok) as u8 as f64;
                    if !trace.is_empty() {
                        trace[j][3] = reason as f64;
                        trace[j][4] = fill;
                        trace[j][5] = pnl;
                        trace[j][7] = pos.key as f64;
                    }
                    if ok && !pos.suspect && reason != 1 && reason != 8 {
                        score(&mut out, p, pos, pnl, q);
                    }
                    pos.qty = 0.;
                    let idx = order[..active].iter().position(|k| *k == a).unwrap();
                    order.copy_within(idx + 1..active, idx);
                    active -= 1;
                }
            }
            if e[3] >= 0. {
                let mut floating = 0.;
                for &k in &order[..active] {
                    let pos = &holdings[k];
                    let terms = &p.terms[k];
                    floating += pos.net(pos.mark - pos.s * terms[0], terms);
                }
                equity = balance + floating;
                peak = peak.max(equity);
                halted |= equity <= peak * (1. - l[8]);
                out[2] = out[2].max(1. - equity / peak);
                if !trace.is_empty() {
                    trace[j][6] = equity;
                }
                let day = e[3] as usize;
                if first == 0 {
                    first = day;
                    days[0] = l[0];
                }
                last = day - first + 1;
                days[last] = equity;
            }
        }
    }
    assert!(active == 0 && last > 0);
    finish(out, l, equity, days, last, halted, win, loss, nw, nl)
}
fn score(out: &mut Output, p: &Pack, pos: &Pos, pnl: f64, q: f64) {
    let f = &p.f[pos.key][(pos.s > 0.) as usize];
    if f[0][0] >= 30. {
        out[18] += 1.;
        let bps = pnl * 1e4 / (pos.entry * q);
        for (k, v) in f.iter().enumerate() {
            let base = 19 + k * 5;
            out[base] += (v[1] - (bps > 0.) as u8 as f64).powi(2);
            out[base + 1] += (v[9] - pos.adverse as u8 as f64).powi(2);
            out[base + 2] += (v[7] - bps).abs();
            out[base + 3] -= if bps > 0. {
                v[1].ln()
            } else {
                (1. - v[1]).ln()
            };
            out[base + 4] += (v[10] <= bps && bps <= v[12]) as u8 as f64;
        }
    }
}
fn finish(
    mut out: Output,
    l: &[f64],
    equity: f64,
    mut days: [f64; 396],
    last: usize,
    halted: bool,
    win: f64,
    loss: f64,
    nw: f64,
    nl: f64,
) -> Output {
    out[0] = equity / l[0] - 1.;
    let mut sum = 0.;
    let mut prev = l[0];
    for i in 1..=last {
        if days[i].is_nan() && prev.is_normal() {
            days[i] = 0.;
            continue;
        }
        let now = if days[i].is_nan() { prev } else { days[i] };
        days[i] = now / prev - 1.;
        sum += days[i];
        prev = now;
    }
    let mean = sum / last as f64;
    let ss = days[1..=last]
        .iter()
        .map(|x| (x - mean).powi(2))
        .sum::<f64>();
    out[1] = if ss > 0. && last > 1 {
        mean / (ss / (last - 1) as f64).sqrt() * 365f64.sqrt()
    } else {
        f64::NAN
    };
    out[4] = if loss > 0. { win / loss } else { f64::NAN };
    out[5] = if nl > 0. && nw > 0. {
        (win / nw) / (loss / nl)
    } else {
        f64::NAN
    };
    if out[18] > 0. {
        for i in 19..29 {
            out[i] /= out[18];
        }
    }
    out[29] = halted as u8 as f64;
    out[30] = nw;
    out[31] = nl;
    out[32] = win;
    out[33] = loss;
    out
}

/// # Safety
/// Caller supplies contiguous, shape-checked buffers through batch_replay.py.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn replay_batch(
    n: usize,
    m: usize,
    k: usize,
    workers: usize,
    events: *const Event,
    bars: *const Bar,
    terms: *const Rule,
    f: *const Forecast,
    limits: *const f64,
    actions: *const i8,
    out: *mut Output,
    trace: *mut Trace,
) -> i32 {
    std::panic::catch_unwind(|| {
        assert!(n > 0 && m > 0 && (1..=4).contains(&k));
        let (p, inputs, results) = unsafe {
            (
                Pack {
                    events: read(events, 2 * n),
                    bars: read(bars, n),
                    terms: read(terms, k),
                    f: read(f, n),
                    limits: read(limits, 9),
                },
                read(actions, m * n),
                write(out, m),
            )
        };
        if !trace.is_null() {
            assert_eq!(m, 1);
            results[0] = replay(&p, inputs, unsafe { write(trace, n) });
        } else {
            let chunk = m.div_ceil(workers.clamp(1, 16));
            let run = |x: &[i8], y: &mut [Output]| {
                for (signal, row) in x.chunks_exact(n).zip(y) {
                    *row = replay(&p, signal, &mut []);
                }
            };
            if chunk == m {
                run(inputs, results);
            } else {
                std::thread::scope(|scope| {
                    for (x, y) in inputs.chunks(chunk * n).zip(results.chunks_mut(chunk)) {
                        scope.spawn(move || run(x, y));
                    }
                });
            }
        }
    })
    .map_or(-1, |_| 0)
}

#[cfg(fused)]
mod fused;
