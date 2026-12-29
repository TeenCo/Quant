//! Replay and audit the frozen single-cell ABI, keeping the original numerical kernel.
use std::slice::{from_raw_parts as read, from_raw_parts_mut as write};
type Replay = unsafe extern "C" fn(
    usize,
    usize,
    usize,
    usize,
    *const f64,
    *const f64,
    *const f64,
    *const f64,
    *const f64,
    *const i8,
    *mut f64,
    *mut f64,
) -> i32;
type Trace = [f64; 8];
type ResultRow = [f64; 34];
type Bar = [f64; 18];
type Fill = [f64; 6];

struct Cell<'a> {
    run: Replay,
    events: &'a [f64],
    bars: &'a [Bar],
    terms: &'a [f64],
    forecasts: &'a [f64],
    limits: &'a [[f64; 9]],
    days: &'a [i64],
    // Entry and continuation bitsets differ for venue reopening attribution.
    flags: &'a [[u32; 2]],
}

fn close(a: f64, b: f64) {
    assert!(a.is_finite() && b.is_finite() && (a - b).abs() <= 1e-10 * (1. + b.abs()));
}

impl Cell<'_> {
    fn audited(
        &self,
        mode: usize,
        sig: &[i8],
        tr: &mut [Trace],
        out: &mut ResultRow,
        daily: &mut [f64; 395],
        decisions: &mut [i64; 10],
        fills: &mut [Fill],
        issues: &mut [u32],
    ) {
        tr.fill([0.; 8]);
        let n = sig.len();
        let r = self.terms;
        let (tick, rate) = (r[0], r[1]);
        let status = unsafe {
            (self.run)(
                n,
                1,
                1,
                1,
                self.events.as_ptr(),
                self.bars.as_ptr().cast(),
                r.as_ptr(),
                self.forecasts.as_ptr(),
                self.limits[mode].as_ptr(),
                sig.as_ptr(),
                out.as_mut_ptr(),
                tr.as_mut_ptr().cast(),
            )
        };
        assert_eq!(status, 0);
        let (mut count, mut flagged, mut fees, mut ticks, mut net) = (0, 0, 0., 0., 0.);
        let mut open = None;
        decisions.fill(0);
        for (i, row) in tr.iter().enumerate() {
            decisions[row[0] as usize] += 1;
            assert!(row[6] > 0. && row[6].is_finite());
            if row[1] != 0. {
                assert!(open.replace(i).is_none());
            }
            if row[3] == 0. {
                continue;
            }
            let j = open.take().unwrap();
            assert_eq!(j as f64, row[7]);
            let (q, entry, exit) = (tr[j][1], tr[j][2], row[4]);
            let s = sig[j] as f64;
            let (a, b) = (&self.bars[j], &self.bars[i]);
            assert!(q > 0. && exit > 0. && s.abs() == 1. && a[0] == 0.);
            let (op, cl) = if s > 0. { (3, 6) } else { (7, 10) };
            assert_eq!(entry, a[10 - op] + s * tick);
            let d = entry * a[11];
            let raw = match row[3] as u8 {
                1..=3 => b[op],
                4 => entry - s * r[2] * d,
                5 => {
                    s * self.bars[j..i]
                        .iter()
                        .fold(s * entry - r[2] * d, |v, x| v.max(s * x[cl] - r[4] * d))
                }
                6 => entry + s * r[3] * d,
                7 | 8 => b[cl],
                _ => panic!("invalid exit reason"),
            };
            assert!((raw - s * tick - exit).abs() <= 1e-12 + 1e-13 * exit);
            let fee = q * rate * (entry + exit);
            let pnl = q * s * (exit - entry) - fee;
            close(pnl, row[5]);
            fees += fee;
            ticks += 2. * tick * q;
            net += pnl;
            fills[count] = [j as f64, i as f64, q * s, entry, exit, row[3]];
            let mut mask = self.flags[j][0];
            for v in &self.flags[j + 1..i + 1] {
                mask |= v[1];
            }
            if mask != 0 {
                issues[flagged] = mask;
                flagged += 1;
            }
            count += 1;
        }
        assert!(open.is_none() && out[17] == 0. && out[16] == flagged as f64);
        assert!(out[3] == count as f64 && decisions[0] as usize == count);
        assert_eq!(out[8], decisions[1..8].iter().sum::<i64>() as f64);
        assert_eq!(out[9], decisions[9] as f64);
        for j in 4..8 {
            assert_eq!(out[j + 6], decisions[j] as f64);
        }
        close(fees, out[6]);
        close(ticks, out[7]);
        close(net / 10000., out[0]);
        let mut prev = 10000.;
        let mut growth = 1.;
        for (y, &idx) in daily.iter_mut().zip(self.days) {
            let level = if idx == 0 {
                10000.
            } else {
                tr[idx as usize - 1][6]
            };
            *y = level / prev - 1.;
            growth *= 1. + *y;
            prev = level;
        }
        assert!((growth - 1. - out[0]).abs() < 1e-10);
    }
}

/// # Safety
/// Caller validates frozen dimensions and provides disjoint contiguous output buffers.
/// Each output row corresponds to one (schedule, sizing mode) pair.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn audit_batch(
    run: Replay,
    n: usize,
    m: usize,
    events: *const f64,
    bars: *const Bar,
    terms: *const f64,
    forecasts: *const f64,
    limits: *const [f64; 9],
    days: *const i64,
    flags: *const [u32; 2],
    actions: *const i8,
    output: *mut ResultRow,
    returns: *mut [f64; 395],
    decisions: *mut [i64; 10],
    fills: *mut Fill,
    issues: *mut u32,
) -> i32 {
    std::panic::catch_unwind(|| {
        assert!(n > 0 && m > 0 && m <= 64);
        let (cell, inputs, out, y, dec, id, why) = unsafe {
            (
                Cell {
                    run,
                    events: read(events, 20 * n),
                    bars: read(bars, n),
                    terms: read(terms, 11),
                    forecasts: read(forecasts, 172 * n),
                    limits: read(limits, 2),
                    days: read(days, 395),
                    flags: read(flags, n),
                },
                read(actions, m * n),
                write(output, 2 * m),
                write(returns, 2 * m),
                write(decisions, 2 * m),
                write(fills, 2 * m * n),
                write(issues, 2 * m * n),
            )
        };
        std::thread::scope(|scope| {
            for (worker, ((((o, d), c), f), w)) in out
                .chunks_mut(m)
                .zip(y.chunks_mut(m))
                .zip(dec.chunks_mut(m))
                .zip(id.chunks_mut(m * n))
                .zip(why.chunks_mut(m * n))
                .enumerate()
            {
                let cell = &cell;
                scope.spawn(move || {
                    let mut tr = vec![[0.; 8]; n];
                    for i in 0..m {
                        let j = worker * m + i;
                        let sig = &inputs[j / 2 * n..(j / 2 + 1) * n];
                        cell.audited(
                            j % 2,
                            sig,
                            &mut tr,
                            &mut o[i],
                            &mut d[i],
                            &mut c[i],
                            &mut f[i * n..(i + 1) * n],
                            &mut w[i * n..(i + 1) * n],
                        );
                    }
                });
            }
        });
    })
    .map_or(-1, |_| 0)
}
