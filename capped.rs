//! Exact specialization for long-only venues with a binding absolute cap.
//! Both single-instrument budgets are monotone in equity. Prove saturation
//! at half capital and check that bound again at every entry.
use super::*;

#[repr(C, align(64))]
#[derive(Default, Clone)]
struct Fill {
    marks: [f64; 4],
    highs: [f64; 4],
    gross: f64,
    risk: f64,
    // P&L, win/loss counts, fees, tick cost, trade flags, scores and occupancy.
    stats: [f64; 20],
    len: u8,
    status: u8,
    day: u16,
    crosses: bool,
}
struct Word {
    eligible: u32,
    short: u32,
    limit: u32,
    minimum: u32,
    sell_limit: u32,
    sell_minimum: u32,
}
pub(super) struct Cache {
    fills: Vec<Fill>,
    words: Vec<Word>,
    floor: f64,
    flat: bool,
}

#[inline]
fn masks(x: &[i8], y: &[i8], threshold: i8) -> (u32, u32) {
    assert_eq!(x.len(), y.len());
    #[cfg(all(target_arch = "x86_64", target_feature = "avx2"))]
    if x.len() == 32 {
        use std::arch::x86_64::*;
        // SAFETY: unaligned load of exactly 32 valid bytes. Target has AVX2.
        unsafe {
            let v = _mm256_add_epi8(
                _mm256_loadu_si256(x.as_ptr().cast()),
                _mm256_loadu_si256(y.as_ptr().cast()),
            );
            let up = _mm256_cmpgt_epi8(v, _mm256_set1_epi8(threshold));
            let down = _mm256_cmpgt_epi8(_mm256_set1_epi8(-threshold), v);
            return (
                _mm256_movemask_epi8(up) as u32,
                _mm256_movemask_epi8(down) as u32,
            );
        }
    }
    let (mut a, mut b) = (0, 0);
    for (i, (&v, &w)) in x.iter().zip(y).enumerate() {
        let s = v + w;
        a |= ((s > threshold) as u32) << i;
        b |= ((s < -threshold) as u32) << i;
    }
    (a, b)
}

impl Cache {
    pub(super) fn build(p: &Pack, paths: &[[Route; 2]], flat: bool) -> Option<Self> {
        let r = &p.terms[0];
        let l = p.limits;
        let floor = l[0] * 0.5;
        if !flat && (r[9] == 0. || floor <= 0. || l[1] * floor < r[10]) {
            return None;
        }
        let mut fills = Vec::new();
        let mut words = Vec::new();
        for (j, pair) in paths.iter().enumerate() {
            if j % 32 == 0 {
                words.push(Word {
                    eligible: 0,
                    short: 0,
                    limit: 0,
                    minimum: 0,
                    sell_limit: 0,
                    sell_minimum: 0,
                })
            }
            let w = words.last_mut().unwrap();
            let bit = 1 << (j % 32);
            let t = &pair[1];
            if pair[0].status == 5 {
                w.short |= bit
            }
            if flat {
                match pair[0].size(p, l[0]) {
                    Err(6) => w.sell_limit |= bit,
                    Err(7) => w.sell_minimum |= bit,
                    _ => {}
                }
            }
            if !flat && t.status == 0 && l[4] * floor / t.risk < r[10] / t.entry {
                return None;
            }
            let mut f = Fill::default();
            match t.size(p, if flat { l[0] } else { floor }) {
                Err(status) => {
                    f.status = status as u8;
                    match status {
                        6 => w.limit |= bit,
                        7 => w.minimum |= bit,
                        _ => {}
                    }
                }
                Ok(q) => {
                    if t.fill <= 0. {
                        return None;
                    }
                    f.len = (t.end - j) as u8;
                    f.marks = t.mark.map(|m| m * q);
                    let len = t.end - j;
                    let last = f.marks[len];
                    f.marks[len + 1..].fill(last);
                    let mut high = f.marks[0];
                    for (dst, m) in f.highs.iter_mut().zip(f.marks) {
                        high = high.max(m);
                        *dst = high;
                    }
                    f.day = (p.events[2 * t.end + 1][3] as usize - p.events[1][3] as usize + 1)
                        .try_into()
                        .unwrap();
                    f.crosses = p.events[2 * j + 1][3] != p.events[2 * t.end + 1][3];
                    f.gross = t.entry * q;
                    f.risk = t.risk * q;
                    f.stats[0] = last.max(0.);
                    f.stats[1] = (-last).max(0.);
                    f.stats[2] = (last > 0.) as u8 as f64;
                    f.stats[3] = (last < 0.) as u8 as f64;
                    f.stats[4] = q * r[1] * (t.entry + t.fill);
                    f.stats[5] = 2. * r[0] * q;
                    f.stats[19] = len as f64;
                    let ok = allowed(q, t.fill, r) && grid(q, t.exit_lot) == q;
                    f.stats[6] = (t.flags & 1) as f64;
                    f.stats[7] = (!ok) as u8 as f64;
                    if ok && t.scored {
                        let mut out = [0.; 34];
                        let pos = Pos {
                            key: j,
                            s: 1.,
                            entry: t.entry,
                            adverse: t.flags & 2 != 0,
                            ..Default::default()
                        };
                        score(&mut out, p, &pos, f.marks[t.end - j], q);
                        f.stats[8..19].copy_from_slice(&out[18..29]);
                    }
                    w.eligible |= bit;
                }
            }
            if !flat {
                fills.push(f)
            }
        }
        Some(Self {
            fills,
            words,
            floor,
            flat,
        })
    }
    pub(super) fn run(
        &self,
        p: &Pack,
        plan: &Plan,
        prefix: &[i8],
        row: &[i8],
        threshold: i8,
    ) -> Output {
        let fallback = || {
            let mut s = vec![0; row.len()];
            bank::combine(&mut s, prefix, row, threshold);
            replay(p, &s, &mut [])
        };
        let blocks = self.words.iter().zip(prefix.chunks(32).zip(row.chunks(32)));
        if self.flat {
            let mut out = plan.flat.unwrap();
            let (mut short, mut risk, mut minimum) = (0u32, 0u32, 0u32);
            for (w, (x, y)) in blocks {
                let (a, b) = masks(x, y, threshold);
                short += (b & w.short).count_ones();
                risk += ((a & w.limit) | (b & w.sell_limit)).count_ones();
                minimum += ((a & w.minimum) | (b & w.sell_minimum)).count_ones();
            }
            out[11] = short as f64;
            out[12] = risk as f64;
            out[13] = minimum as f64;
            return out;
        }
        let l = p.limits;
        let mut out = [0f64; 34];
        let mut days = [f64::NAN; 396];
        let (mut balance, mut peak) = (l[0], l[0]);
        let mut totals = [0.; 20];
        let mut occupied = 0u32;
        let mut short = 0;
        #[cfg(all(target_arch = "x86_64", target_feature = "avx2"))]
        let mut simd = simd::Accumulator::new();
        for (block, (w, (x, y))) in blocks.enumerate() {
            let (up, down) = masks(x, y, threshold);
            let mut pending = up & (w.eligible | w.limit | w.minimum) & !occupied;
            let mut busy = occupied as u64;
            while pending != 0 {
                let b = pending.trailing_zeros();
                let j = block * 32 + b as usize;
                let f = &self.fills[j];
                if f.status != 0 {
                    out[6 + f.status as usize] += 1.;
                    pending &= pending - 1;
                    continue;
                }
                if balance < self.floor {
                    return fallback();
                }
                let len = f.len as usize;
                busy |= ((2u64 << len) - 1) << b;
                pending &= !(busy as u32);
                #[cfg(all(target_arch = "x86_64", target_feature = "avx2"))]
                {
                    if !simd.update(f, balance, &mut peak, 1. - l[8]) {
                        return fallback();
                    }
                }
                #[cfg(not(all(target_arch = "x86_64", target_feature = "avx2")))]
                {
                    out[14] = out[14].max(f.gross / balance);
                    out[15] = out[15].max(f.risk / balance);
                    for i in 0..=len {
                        let eq = balance + f.marks[i];
                        peak = peak.max(eq);
                        if eq <= peak * (1. - l[8]) {
                            return fallback();
                        }
                        out[2] = out[2].max(1. - eq / peak);
                    }
                }
                if f.crosses {
                    for i in 0..len {
                        days[plan.day[j + i]] = balance + f.marks[i];
                    }
                }
                let pnl = f.marks[3];
                balance += pnl;
                days[f.day as usize] = balance;
                out[3] += 1.;
                for (v, d) in totals.iter_mut().zip(&f.stats) {
                    *v += *d
                }
            }
            short += (down & w.short & !(busy as u32)).count_ones();
            occupied = (busy >> 32) as u32;
        }
        out[6..8].copy_from_slice(&totals[4..6]);
        out[16..29].copy_from_slice(&totals[6..19]);
        out[9] = totals[19];
        out[11] = short as f64;
        #[cfg(all(target_arch = "x86_64", target_feature = "avx2"))]
        simd.finish(&mut out);
        out[8] = row.len() as f64 - out[9] - out[3];
        finish(
            out, l, balance, days, plan.last, false, totals[0], totals[1], totals[2], totals[3],
        )
    }
}

// Each lane is a successive mark, padded with the exit mark. Addition
// preserves order, so a prefix high in cash flows is also a high in equity.
#[cfg(all(target_arch = "x86_64", target_feature = "avx2"))]
mod simd {
    use super::*;
    use std::arch::x86_64::*;
    pub(super) struct Accumulator {
        low: __m256d,
        exposure: __m128d,
    }
    impl Accumulator {
        pub(super) fn new() -> Self {
            unsafe {
                Self {
                    low: _mm256_set1_pd(1.),
                    exposure: _mm_setzero_pd(),
                }
            }
        }
        #[inline(always)]
        pub(super) fn update(&mut self, f: &Fill, balance: f64, peak: &mut f64, halt: f64) -> bool {
            // SAFETY: the target has AVX2, both arrays hold four doubles.
            unsafe {
                let base = _mm256_set1_pd(balance);
                let eq = _mm256_add_pd(base, _mm256_loadu_pd(f.marks.as_ptr()));
                let highs = _mm256_add_pd(base, _mm256_loadu_pd(f.highs.as_ptr()));
                let peaks = _mm256_max_pd(_mm256_set1_pd(*peak), highs);
                *peak = (*peak).max(balance + f.highs[3]);
                self.low = _mm256_min_pd(self.low, _mm256_div_pd(eq, peaks));
                let ratio = _mm_div_pd(_mm_set_pd(f.risk, f.gross), _mm_set1_pd(balance));
                self.exposure = _mm_max_pd(self.exposure, ratio);
                let levels = _mm256_mul_pd(peaks, _mm256_set1_pd(halt));
                _mm256_movemask_pd(_mm256_cmp_pd::<_CMP_GT_OQ>(eq, levels)) == 15
            }
        }
        pub(super) fn finish(self, out: &mut Output) {
            let mut minima = [0.; 4];
            unsafe {
                _mm256_storeu_pd(minima.as_mut_ptr(), self.low);
                _mm_storeu_pd(out[14..16].as_mut_ptr(), self.exposure);
            }
            out[2] = 1. - minima.into_iter().fold(1., f64::min);
        }
    }
}
