use std::{fs, path::Path};

#[cfg(test)]
mod tests {
    use super::*;
    fn sample() -> Market {
        let bar = Bar {
            t: MONTH[0],
            end: MONTH[0] + 1,
            o: 100.,
            h: 103.,
            l: 99.,
            c: 102.,
            ok: true,
        };
        Market {
            bars: vec![bar; 51],
            tick: 0.01,
            fee: 0.001,
            annual: 252.,
        }
    }
    #[test]
    fn adverse_ticks_and_fees() {
        let mut m = sample();
        for side in [-1, 1] {
            let f = m.fill(50, side);
            assert_eq!(f.entry, 100. + side as f64 * 0.01);
            assert_eq!(f.exit, 102. - side as f64 * 0.01);
            assert!((f.net - (f.q * (f.exit - f.entry) - f.fee)).abs() < 1e-10);
            assert!((f.fee - f.q.abs() * 202. * 0.001).abs() < 1e-10);
        }
        m.bars[50].ok = false;
        assert_eq!(m.fill(50, 1).net, 0.);
    }
    #[test]
    fn no_future_signal() {
        let mut m = sample();
        m.bars[49].c = 104.;
        let before = signals(&m);
        m.bars[50].c = 5.;
        assert_eq!(signals(&m), before);
        assert_eq!(before[396][50], 1);
        assert_eq!(before[0][50], 1);
    }
    #[test]
    fn adjacent_rules_stay_in_family() {
        for i in 0..N {
            assert!((2..=4).contains(&Rule::nearby(i).count()));
            for other in Rule::nearby(i) {
                assert_eq!(Rule::at(i).0, Rule::at(other).0);
                assert!(Rule::nearby(other).any(|j| j == i));
            }
        }
    }
    #[test]
    fn cash_and_concentration() {
        let mut st = Stats::default();
        for _ in 0..100 {
            st.push(Fill::default())
        }
        assert!(st.sr().is_nan() && st.pf().is_nan() && !st.passes(1.));
        for _ in 0..20 {
            st.push(Fill {
                side: 1,
                net: -1.,
                ..Default::default()
            })
        }
        st.push(Fill {
            side: 1,
            net: 30.,
            ..Default::default()
        });
        assert!(st.eligible() && !st.passes(1.));
        assert!((st.risk - 0.002).abs() < 1e-12);
        assert_eq!(st.pf(), 1.5);
    }
    #[test]
    #[should_panic(expected = "outside development dates")]
    fn rejects_late_bar() {
        let dir = std::env::temp_dir().join(format!("v3-window-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        fs::write(dir.join("AAPL.txt"), "27305280 27305281 10 10 10 10 1").unwrap();
        Market::read(&dir, "AAPL");
    }
}
pub const MONTH: [i64; 14] = [
    26736480, 26779680, 26824320, 26868960, 26909280, 26953920, 26997120, 27041760, 27084960,
    27129600, 27174240, 27217440, 27262080, 27305280,
];
pub const CAP: f64 = 10000.;
pub const WARM: usize = 50;
pub const N: usize = 814;

#[derive(Clone, Copy)]
pub struct Bar {
    pub t: i64,
    pub end: i64,
    pub o: f64,
    pub h: f64,
    pub l: f64,
    pub c: f64,
    pub ok: bool,
}
pub struct Market {
    pub bars: Vec<Bar>,
    pub tick: f64,
    pub fee: f64,
    pub annual: f64,
}
impl Market {
    pub fn read(root: &Path, symbol: &str) -> Self {
        let (tick, fee, annual) = match symbol {
            "BTCUSDT" | "ETHUSDT" => (0.01, 0.001, 365.),
            "AAPL" => (0.01, 0.0001, 252.),
            "EURUSD" => (0.00001, 0.000035, 252.),
            _ => panic!("unsupported symbol"),
        };
        let mut bars = Vec::new();
        let mut prev = MONTH[0];
        for line in fs::read_to_string(root.join(format!("{symbol}.txt")))
            .unwrap()
            .lines()
        {
            let x: Vec<_> = line.split_whitespace().collect();
            assert_eq!(x.len(), 7);
            let b = Bar {
                t: x[0].parse().unwrap(),
                end: x[1].parse().unwrap(),
                o: x[2].parse().unwrap(),
                h: x[3].parse().unwrap(),
                l: x[4].parse().unwrap(),
                c: x[5].parse().unwrap(),
                ok: match x[6] {
                    "0" => false,
                    "1" => true,
                    _ => panic!("bad tradability"),
                },
            };
            assert!(
                b.t >= prev && b.t < b.end && b.end <= MONTH[13],
                "outside development dates or overlapping"
            );
            assert!(
                [b.o, b.h, b.l, b.c]
                    .iter()
                    .all(|v| v.is_finite() && *v > tick)
            );
            prev = b.end;
            bars.push(b);
        }
        Self {
            bars,
            tick,
            fee,
            annual,
        }
    }
    pub fn fold(&self, m: usize) -> (usize, usize, usize) {
        let index = |i: usize| self.bars.partition_point(|b| b.t < MONTH[i]);
        let (start, cut, end) = (index(m - 8), index(m), index(m + 1));
        assert!(cut >= start + 150 && end > cut);
        (start + WARM, cut, end)
    }
    pub fn fill(&self, i: usize, side: i8) -> Fill {
        let b = self.bars[i];
        if side == 0 || !b.ok {
            return Fill::default();
        }
        let entry = b.o + side as f64 * self.tick;
        let exit = b.c - side as f64 * self.tick;
        let q = CAP * 0.2 * side as f64 / entry;
        let fee = q.abs() * (entry + exit) * self.fee;
        let slip = q.abs() * (2. * self.tick);
        let gross = q * (b.c - b.o);
        Fill {
            side,
            entry,
            exit,
            q,
            fee,
            slip,
            gross,
            net: gross - fee - slip,
        }
    }
}

#[derive(Default, Copy, Clone)]
pub struct Fill {
    pub side: i8,
    pub entry: f64,
    pub exit: f64,
    pub q: f64,
    pub fee: f64,
    pub slip: f64,
    pub gross: f64,
    pub net: f64,
}

#[derive(Clone, Copy, Debug)]
pub struct Rule(pub bool, pub usize, pub usize);
impl Rule {
    pub fn at(id: usize) -> Self {
        assert!(id < N);
        if id < 396 {
            Self(true, id / 36 + 2, id % 36 + 15)
        } else {
            Self(false, (id - 396) / 11 + 3, (id - 396) % 11 * 5)
        }
    }
    pub fn name(self) -> String {
        format!(
            "{} {} {}",
            if self.0 { "ma" } else { "breakout" },
            self.1,
            self.2
        )
    }
    pub fn features(self) -> [f64; 4] {
        [
            self.0 as u8 as f64,
            self.1 as f64 / 40.,
            self.2 as f64 / 50.,
            (!self.0) as u8 as f64,
        ]
    }
    pub fn nearby(id: usize) -> impl Iterator<Item = usize> {
        let (start, width, end) = if id < 396 { (0, 36, 396) } else { (396, 11, N) };
        let col = (id - start) % width;
        [
            (id >= start + width, id.wrapping_sub(width)),
            (id + width < end, id + width),
            (col > 0, id.wrapping_sub(1)),
            (col + 1 < width, id + 1),
        ]
        .into_iter()
        .filter(|x| x.0)
        .map(|x| x.1)
    }
    pub fn signal(self, b: &[Bar], i: usize) -> i8 {
        let Self(ma, a, k) = self;
        if ma {
            let mean = |n| pair_sum(&b[i - n..i]) / n as f64;
            let diff = mean(a) - mean(k);
            (diff > 0.) as i8 - (diff < 0.) as i8
        } else {
            let range = &b[i - 1 - a..i - 1];
            let high = range.iter().map(|r| r.h).fold(f64::NEG_INFINITY, f64::max);
            let low = range.iter().map(|r| r.l).fold(f64::INFINITY, f64::min);
            let buffer = k as f64 / 10000.;
            if b[i - 1].c > high * (1. + buffer) {
                1
            } else if b[i - 1].c < low * (1. - buffer) {
                -1
            } else {
                0
            }
        }
    }
}
// Match NumPy's contiguous eight-lane reduction for the 2..50 bar windows.
fn pair_sum(b: &[Bar]) -> f64 {
    if b.len() < 8 {
        return b.iter().map(|r| r.c).sum();
    }
    let mut v = [0.; 8];
    let (blocks, tail) = b.as_chunks::<8>();
    for block in blocks {
        for j in 0..8 {
            v[j] += block[j].c
        }
    }
    let sum = ((v[0] + v[1]) + (v[2] + v[3])) + ((v[4] + v[5]) + (v[6] + v[7]));
    tail.iter().fold(sum, |s, r| s + r.c)
}

#[derive(Default, Clone, Copy)]
pub struct Stats {
    pub n: usize,
    pub trades: usize,
    pub pnl: f64,
    pub fee: f64,
    pub slip: f64,
    pub win: f64,
    pub loss: f64,
    pub best: f64,
    pub risk: f64,
    peak: f64,
    mean: f64,
    m2: f64,
}
impl Stats {
    pub fn push(&mut self, f: Fill) {
        let r = f.net / (CAP + self.pnl);
        self.n += 1;
        let delta = r - self.mean;
        self.mean += delta / self.n as f64;
        self.m2 += delta * (r - self.mean);
        self.trades += (f.side != 0) as usize;
        self.pnl += f.net;
        assert!(self.pnl > -CAP, "fixed notional exhausted");
        self.fee += f.fee;
        self.slip += f.slip;
        self.win += f.net.max(0.);
        self.loss += (-f.net).max(0.);
        self.best = self.best.max(f.net);
        self.peak = self.peak.max(self.pnl);
        self.risk = self.risk.max(1. - (CAP + self.pnl) / (CAP + self.peak));
    }
    pub fn sr(self) -> f64 {
        if self.m2 > 0. && self.n > 1 {
            self.mean / (self.m2 / (self.n - 1) as f64).sqrt()
        } else {
            f64::NAN
        }
    }
    pub fn pf(self) -> f64 {
        if self.loss > 0. {
            self.win / self.loss
        } else {
            f64::NAN
        }
    }
    pub fn share(self) -> f64 {
        if self.win > 0. {
            self.win / (self.win + self.loss)
        } else {
            0.
        }
    }
    pub fn eligible(self) -> bool {
        self.trades >= 20 && self.n >= 100 && self.sr().is_finite()
    }
    pub fn score(self, stable: f64) -> f64 {
        let c = if self.win > 0. {
            self.best / self.win
        } else {
            1.
        };
        let sr = if self.sr().is_finite() { self.sr() } else { 0. };
        (10. * sr).tanh() + 2. * self.share() - 1. + (self.trades as f64 / 100.).min(1.) * 0.25
            - 4. * self.risk
            - c
            - 0.5 * (1. - stable)
    }
    pub fn passes(self, score: f64) -> bool {
        self.eligible() && self.pnl > self.best + 1e-10 && self.share() > 0.5 && score > 0.
    }
}
pub fn signals(m: &Market) -> Vec<Vec<i8>> {
    (0..N)
        .map(|id| {
            (0..m.bars.len())
                .map(|i| {
                    if i < WARM {
                        0
                    } else {
                        Rule::at(id).signal(&m.bars, i)
                    }
                })
                .collect()
        })
        .collect()
}
pub fn grid(m: &Market, sig: &[Vec<i8>], start: usize, cut: usize, side: i8) -> Vec<(Stats, f64)> {
    let raw: Vec<_> = sig
        .iter()
        .map(|s| {
            let mut st = Stats::default();
            for (i, &v) in s.iter().enumerate().take(cut).skip(start) {
                st.push(m.fill(i, if v == side { side } else { 0 }));
            }
            st
        })
        .collect();
    raw.iter()
        .enumerate()
        .map(|(id, &r)| {
            let ok = Rule::nearby(id)
                .filter(|&j| raw[j].eligible() && raw[j].pnl > 0.)
                .count();
            (r, r.score(ok as f64 / Rule::nearby(id).count() as f64))
        })
        .collect()
}
