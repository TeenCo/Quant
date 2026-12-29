//! Bounded parallel V4 execution with one reusable path buffer per worker.
use crate::{market::CAP, parameters::simulate};

fn summary(path: &[f64], out: &mut [f64]) {
    let (mut prev, mut peak, mut period) = (CAP, CAP, CAP);
    let (mut mean, mut m2, mut wins, mut loss, mut fees, mut slip) = (0., 0., 0., 0., 0., 0.);
    let (mut trades, mut good, mut best, mut dd) = (0., 0., 0_f64, 0_f64);
    for (i, p) in path.as_chunks::<7>().0.iter().enumerate() {
        let x = p[5] / prev - 1.;
        let delta = x - mean;
        mean += delta / ((i + 1) as f64);
        m2 += delta * (x - mean);
        prev = p[5];
        peak = peak.max(prev);
        dd = dd.max(1. - prev / peak);
        if p[1] != 0. {
            trades += 1.;
        }
        wins += p[2].max(0.);
        loss += (-p[2]).max(0.);
        best = best.max(p[2]);
        fees += p[3];
        slip += p[4];
        if (i + 1) % 20 == 0 {
            if prev > period {
                good += 1.;
            }
            period = prev;
        }
    }
    let n = path.len() / 7;
    let sr = if m2 > 0. && n > 1 {
        mean / (m2 / (n - 1) as f64).sqrt()
    } else {
        f64::NAN
    };
    let pf = if loss > 0. { wins / loss } else { f64::NAN };
    out.copy_from_slice(&[
        prev / CAP - 1.,
        sr,
        dd,
        trades,
        pf,
        fees,
        slip,
        (prev - CAP - best) / CAP,
        (prev - CAP - fees) / CAP,
        good / ((n / 20) as f64),
    ]);
}

/// # Safety
/// Caller provides n*7 bars, n*4 decisions, k*8 terms and k*10 disjoint output doubles.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn quant_screen(
    n: usize,
    k: usize,
    workers: usize,
    bars: *const f64,
    decisions: *const f64,
    terms: *const f64,
    output: *mut f64,
) -> i32 {
    std::panic::catch_unwind(|| {
        assert!((1..=1_000_000).contains(&n) && (1..=100_000).contains(&k));
        let (bars, decisions, terms, out) = unsafe {
            (
                std::slice::from_raw_parts(bars, n * 7),
                std::slice::from_raw_parts(decisions, n * 4),
                std::slice::from_raw_parts(terms, k * 8),
                std::slice::from_raw_parts_mut(output, k * 10),
            )
        };
        let batch = k.div_ceil(workers.clamp(1, 4));
        std::thread::scope(|scope| {
            for (p, r) in terms.chunks(batch * 8).zip(out.chunks_mut(batch * 10)) {
                scope.spawn(move || {
                    let mut path = vec![0.; n * 7];
                    for (params, record) in
                        p.as_chunks::<8>().0.iter().zip(r.as_chunks_mut::<10>().0)
                    {
                        simulate(bars, decisions, params, &mut path);
                        summary(&path, record);
                    }
                });
            }
        });
    })
    .map_or(-1, |_| 0)
}
