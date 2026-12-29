//! Streaming single-position executor. Each decision belongs to the preceding close.
use crate::market::{Bar, CAP, MONTH};
use std::io::{self, BufRead, Write};

#[derive(Clone, Copy, Default)]
struct Position {
    units: f64,
    entry: f64,
    stop: f64,
    target: f64,
    age: usize,
    fee: f64,
}

#[derive(Clone, Copy)]
struct Terms {
    side: f64,
    tick: f64,
    fee: f64,
    holding: usize,
    trailing: bool,
}
#[derive(Clone, Copy, Default)]
struct Decision {
    enter: bool,
    exit: bool,
    stop: f64,
    target: f64,
    atr: bool,
    entry_adjust: f64,
}
#[derive(Default)]
struct Account {
    pos: Position,
    realized: f64,
}

impl Account {
    // All stop/target distances use entry fill as reference. No new entry on exit bars.
    fn step(
        &mut self,
        b: Bar,
        d: Decision,
        t: Terms,
        last: bool,
    ) -> (f64, f64, f64, f64, f64, f64, &'static str) {
        let s = t.side;
        let mut opened = 0.;
        let mut costs = 0.;
        let mut slip = 0.;
        let p = &mut self.pos;
        if p.age == 0 && b.ok && d.enter {
            opened = b.o + d.entry_adjust + s * t.tick;
            let unit = if d.atr { 1. } else { opened / 10000. };
            let units = s * CAP * 0.2 / opened;
            costs = opened * units.abs() * t.fee;
            slip = t.tick * units.abs();
            *p = Position {
                units,
                entry: opened,
                fee: costs,
                age: 0,
                stop: if d.stop > 0. {
                    opened - s * d.stop * unit
                } else {
                    -s * f64::INFINITY
                },
                target: if d.target > 0. {
                    opened + s * d.target * unit
                } else {
                    s * f64::INFINITY
                },
            };
        }
        let mut exit = 0.;
        let mut trade = 0.;
        let mut reason = "flat";
        let mut unrealized = 0.;
        if p.units != 0. {
            let (bad, good) = if s > 0. { (b.l, b.h) } else { (b.h, b.l) };
            let (price, why) = if p.age > 0 && d.exit && b.ok {
                (b.o, "signal")
            } else if p.age > 0 && s * (b.o - p.stop) <= 0. {
                (b.o, "gap_stop")
            } else if p.age > 0 && s * (b.o - p.target) >= 0. {
                (b.o, "gap_target")
            } else if s * (bad - p.stop) <= 0. {
                (p.stop, "stop")
            } else if s * (good - p.target) >= 0. {
                (p.target, "target")
            } else if p.age + 1 >= t.holding || last {
                (b.c, "time")
            } else {
                (0., "hold")
            };
            reason = why;
            if why == "hold" {
                p.age += 1;
                unrealized = p.units * (b.c - p.entry) - p.fee;
                if t.trailing && p.stop.is_finite() {
                    let dist = if d.atr {
                        d.stop
                    } else {
                        p.entry * d.stop / 10000.
                    };
                    if dist > 0. {
                        p.stop = s * (s * p.stop).max(s * b.c - dist)
                    }
                }
            } else {
                exit = price - s * t.tick;
                assert!(exit > 0.);
                let fee = exit * p.units.abs() * t.fee;
                costs += fee;
                slip += p.units.abs() * t.tick;
                trade = p.units * (exit - p.entry) - p.fee - fee;
                self.realized += trade;
                *p = Position::default();
            }
        }
        let equity = CAP + self.realized + unrealized;
        assert!(equity.is_finite() && equity > 0.);
        (opened, exit, trade, costs, slip, equity, reason)
    }
}

pub fn run() {
    let mut lines = io::stdin().lock().lines();
    let mut out = io::BufWriter::new(io::stdout().lock());
    while let Some(Ok(line)) = lines.next() {
        let mut it = line.split_whitespace();
        let symbol = it.next().unwrap();
        let (tick, fee) = match symbol {
            "AAPL" => (0.01, 0.0001),
            "EURUSD" => (0.00001, 0.000035),
            "BTCUSDT" | "ETHUSDT" => (0.01, 0.001),
            _ => panic!("unsupported instrument"),
        };
        let t = Terms {
            side: it.next().unwrap().parse().unwrap(),
            tick,
            fee,
            holding: it.next().unwrap().parse().unwrap(),
            trailing: it.next() == Some("1"),
        };
        let count: usize = it.next().unwrap().parse().unwrap();
        assert!(count > 0 && t.side.abs() == 1. && t.holding > 0);
        let mut account = Account::default();
        let mut previous = MONTH[0];
        let mut pending_exit = false;
        for i in 0..count {
            let row = lines.next().unwrap().unwrap();
            let x: Vec<f64> = row.split_whitespace().map(|v| v.parse().unwrap()).collect();
            assert!(x.len() == 12 && x.iter().all(|v| v.is_finite()));
            let b = Bar {
                t: x[0] as i64,
                end: x[1] as i64,
                o: x[2],
                h: x[3],
                l: x[4],
                c: x[5],
                ok: x[6] == 1.,
            };
            assert!(b.t >= previous && b.end > b.t && b.end <= MONTH[13]);
            assert!(b.l > tick && b.l <= b.o.min(b.c) && b.h >= b.o.max(b.c));
            previous = b.end;
            let d = Decision {
                enter: x[7] == 1.,
                exit: pending_exit || x[8] == 1.,
                stop: x[9],
                target: x[10],
                atr: x[11] == 1.,
                entry_adjust: 0.,
            };
            assert!(d.stop >= 0. && d.target >= 0.);
            let (entry, exit, net, fee, slip, equity, reason) =
                account.step(b, d, t, i + 1 == count);
            pending_exit = d.exit && !b.ok && account.pos.age > 0;
            writeln!(out, "{entry} {exit} {net} {fee} {slip} {equity} {reason}").unwrap();
        }
        out.flush().unwrap();
    }
}

pub fn simulate(bars: &[f64], decisions: &[f64], terms: &[f64], results: &mut [f64]) {
    let t = Terms {
        side: terms[0],
        tick: terms[1],
        fee: terms[2],
        holding: terms[3] as usize,
        trailing: terms[4] != 0.,
    };
    assert!(
        t.side.abs() == 1.
            && t.holding > 0
            && [0.01, 0.00001].contains(&t.tick)
            && (0.0..1.).contains(&t.fee)
    );
    let mut account = Account::default();
    let mut previous = MONTH[0];
    let mut pending = false;
    for (i, (x, y)) in bars
        .as_chunks::<7>()
        .0
        .iter()
        .zip(decisions.as_chunks::<4>().0.iter())
        .enumerate()
    {
        let b = Bar {
            t: x[0] as i64,
            end: x[1] as i64,
            o: x[2],
            h: x[3],
            l: x[4],
            c: x[5],
            ok: x[6] != 0.,
        };
        assert!(b.t >= previous && b.end > b.t && b.end <= MONTH[13]);
        assert!(b.l > t.tick && b.l <= b.o.min(b.c) && b.h >= b.o.max(b.c));
        previous = b.end;
        let unit = if terms[5] != 0. { y[2] } else { 1. };
        let d = Decision {
            enter: y[0] != 0.,
            exit: pending || y[1] != 0.,
            stop: terms[6] * unit,
            target: terms[7] * unit,
            atr: terms[5] != 0.,
            entry_adjust: y[3],
        };
        assert!(d.stop >= 0. && d.target >= 0.);
        let (entry, exit, trade, fee, slip, equity, reason) =
            account.step(b, d, t, (i + 1) * 7 == bars.len());
        pending = d.exit && !b.ok && account.pos.age > 0;
        let code = match reason {
            "flat" => 0.,
            "hold" => 1.,
            "signal" => 2.,
            "gap_stop" => 3.,
            "gap_target" => 4.,
            "stop" => 5.,
            "target" => 6.,
            "time" => 7.,
            _ => unreachable!(),
        };
        results[7 * i..7 * i + 7].copy_from_slice(&[entry, exit, trade, fee, slip, equity, code]);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn bar(o: f64, h: f64, l: f64, c: f64) -> Bar {
        Bar {
            t: 0,
            end: 1,
            o,
            h,
            l,
            c,
            ok: true,
        }
    }
    fn terms(side: f64) -> Terms {
        Terms {
            side,
            tick: 0.01,
            fee: 0.001,
            holding: 3,
            trailing: false,
        }
    }
    #[test]
    fn adverse_first_and_both_ticks() {
        for s in [-1., 1.] {
            let t = terms(s);
            let d = Decision {
                enter: true,
                stop: 1.,
                target: 2.,
                atr: true,
                entry_adjust: 0.,
                exit: false,
            };
            let (a, b, net, fee, slip, _, reason) =
                Account::default().step(bar(100., 104., 96., 102.), d, t, false);
            assert_eq!(reason, "stop");
            assert_eq!(a, 100. + s * 0.01);
            assert_eq!(b, a - s * 1.01);
            assert!((slip - 2000. / a * 0.02).abs() < 1e-10);
            assert!((net + fee + 2000. / a * 1.01).abs() < 1e-9);
        }
    }
    #[test]
    fn gap_and_forced_liquidation() {
        let mut a = Account::default();
        let d = Decision {
            enter: true,
            stop: 100.,
            ..Default::default()
        };
        assert_eq!(
            a.step(bar(100., 101., 100., 101.), d, terms(1.), false).6,
            "hold"
        );
        let r = a.step(bar(95., 99., 94., 96.), d, terms(1.), false);
        assert_eq!((r.1, r.6), (94.99, "gap_stop"));
        assert_eq!(
            a.step(bar(100., 101., 100., 101.), d, terms(1.), true).6,
            "time"
        );
        assert_eq!(a.pos.age, 0);
    }
}
