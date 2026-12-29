// Compiled after the unchanged batch_replay.rs to share Pos, finish, and score.
// For each possible entry cache only terms independent of earlier fills.
type Setup = [f64; 20];

#[unsafe(no_mangle)]
pub unsafe extern "C" fn prepare_single(
    n: usize,
    events: *const Event,
    bars: *const Bar,
    terms: *const Rule,
    forecasts: *const Forecast,
    prepared: *mut Setup,
) -> i32 {
    std::panic::catch_unwind(|| {
        let (events, bars, r, f, rows) = unsafe {
            (
                read(events, 2 * n),
                read(bars, n),
                &*terms,
                read(forecasts, n),
                write(prepared, n),
            )
        };
        for j in 0..n {
            let b = &bars[j];
            let row = &mut rows[j];
            let (op, cl) = (events[2 * j], events[2 * j + 1]);
            assert!(
                op[0] == j as f64 && cl[0] == op[0] && op[2] == 1. && cl[2] == 0. && cl[3] > 0.
            );
            row[0] = cl[3] - events[1][3] + 1.;
            row[1] = b[0];
            for k in 0..2 {
                let s = if k == 1 { 1. } else { -1. };
                let entry = if k == 1 { b[7] + r[0] } else { b[3] - r[0] };
                let dist = entry * b[11];
                let stop = entry - s * r[2] * dist;
                let target = entry + s * r[3] * dist;
                let pos = Pos {
                    entry,
                    s,
                    mark: entry,
                    stop,
                    qty: 1.,
                    ..Default::default()
                };
                let multiplier = 0.25 + 0.75 * f[j][k][0][1] * (1. - 0.5 * f[j][k][0][9]);
                let base = 2 + 9 * k;
                row[base..base + 9].copy_from_slice(&[
                    entry,
                    dist,
                    stop,
                    target,
                    pos.risk(r),
                    multiplier,
                    b[12],
                    500. / entry,
                    if stop.min(target) <= r[0] { 1. } else { 0. },
                ]);
            }
        }
    })
    .map_or(-1, |_| 0)
}

// Single-symbol tapes have no other position at admission. All three exposure
// limits and both risk limits still apply. The halt is checked at every close.
fn run_single(p: &Pack, cache: &[Setup], signal: &[i8], trace: &mut [Trace]) -> Output {
    let l = p.limits;
    let r = &p.terms[0];
    let mut out: Output = [0.; 34];
    let (mut balance, mut peak, mut halted) = (l[0], l[0], false);
    let (mut win, mut loss, mut nw, mut nl) = (0., 0., 0., 0.);
    let mut days = [f64::NAN; 396];
    let mut pos = Pos::default();
    let mut equity = balance;
    for (j, a) in cache.iter().enumerate() {
        let tr = &mut trace[j];
        if pos.qty > 0. {
            pos.force = halted && a[1] != 1.;
            out[9] += 1.;
            tr[0] = 9.;
        } else {
            let side = signal[j];
            let mut status = if a[1] != 0. {
                a[1] as usize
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
                let k = if side > 0 { 11 } else { 2 };
                let entry = a[k];
                let risk = a[k + 4];
                let cap = (l[1] * equity)
                    .min(l[2] * equity)
                    .min(l[3] * equity)
                    .min(r[10]);
                let budget = (l[4] * equity).min(l[5] * equity);
                if cap <= 0. || budget <= 0. || a[k + 8] != 0. {
                    status = 6;
                } else {
                    let mut q = (cap / entry).min(budget / risk);
                    if l[7] == 0. {
                        q *= a[k + 5];
                    } else {
                        q = q.min(a[k + 7]);
                    }
                    q = grid(q.min(r[8]), a[k + 6]);
                    if !allowed(q, entry, r) {
                        status = 7;
                    } else {
                        pos = Pos {
                            key: j,
                            s: side as f64,
                            qty: q,
                            entry,
                            mark: entry,
                            dist: a[k + 1],
                            stop: a[k + 2],
                            initial: a[k + 2],
                            target: a[k + 3],
                            ..Default::default()
                        };
                        out[14] = out[14].max(entry * q / equity);
                        out[15] = out[15].max(risk * q / equity);
                        tr[1] = q;
                        tr[2] = entry;
                    }
                }
            }
            if status != 0 {
                out[8] += 1.;
                if status >= 4 {
                    out[6 + status] += 1.;
                }
                tr[0] = status as f64;
                tr[6] = balance;
                days[a[0] as usize] = balance;
                continue;
            }
        }
        let b = &p.bars[j];
        let (reason, fill) = pos.step(b, r);
        if reason != 0 {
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
            assert!(fill > 0. && allowed(q, fill, r) && grid(q, b[13]) == q);
            tr[3] = reason as f64;
            tr[4] = fill;
            tr[5] = pnl;
            tr[7] = pos.key as f64;
            if !pos.suspect && reason != 1 && reason != 8 {
                score(&mut out, p, &pos, pnl, q);
            }
            pos.qty = 0.;
            equity = balance;
        } else {
            equity = balance + pos.net(pos.mark - pos.s * r[0], r);
        }
        peak = peak.max(equity);
        halted |= equity <= peak * (1. - l[8]);
        out[2] = out[2].max(1. - equity / peak);
        tr[6] = equity;
        days[a[0] as usize] = equity;
    }
    assert!(pos.qty == 0.);
    finish(
        out,
        l,
        equity,
        days,
        cache.last().unwrap()[0] as usize,
        halted,
        win,
        loss,
        nw,
        nl,
    )
}

/// # Safety
/// Same dimensions as replay_batch except the first input holds n prepared rows.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn single(
    n: usize,
    m: usize,
    k: usize,
    _workers: usize,
    cache: *const Setup,
    bars: *const Bar,
    terms: *const Rule,
    forecasts: *const Forecast,
    limits: *const f64,
    actions: *const i8,
    out: *mut Output,
    trace: *mut Trace,
) -> i32 {
    std::panic::catch_unwind(|| unsafe {
        assert!(m == 1 && k == 1 && n > 0);
        let p = Pack {
            events: &[],
            bars: read(bars, n),
            terms: read(terms, 1),
            f: read(forecasts, n),
            limits: read(limits, 9),
        };
        assert!(p.limits[7] == 0. || p.limits[7] == 2.);
        *out = run_single(&p, read(cache, n), read(actions, n), write(trace, n));
    })
    .map_or(-1, |_| 0)
}
