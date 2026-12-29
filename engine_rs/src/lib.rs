//! Zero-copy host interface. The command-line binary uses the same Rust engine.
pub mod filters;
pub mod market;
pub mod parameters;
pub mod screen_v5;
pub mod search;
use std::slice::{from_raw_parts as read, from_raw_parts_mut as write};

/// # Safety
/// Caller owns contiguous nonoverlapping f64 buffers for the entire synchronous call.
/// bars is n*7, decisions is n*4, terms is k*8 and output is k*n*7.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn quant_batch_v5(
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
                read(bars, n * 7),
                read(decisions, n * 4),
                read(terms, k * 8),
                write(output, k * n * 7),
            )
        };
        let batch = k.div_ceil(workers.clamp(1, 4));
        let work = |args: &[f64], dest: &mut [f64]| {
            for (p, r) in args
                .as_chunks::<8>()
                .0
                .iter()
                .zip(dest.chunks_exact_mut(n * 7))
            {
                parameters::simulate(bars, decisions, p, r);
            }
        };
        if batch == k {
            work(terms, out)
        } else {
            std::thread::scope(|scope| {
                for (p, r) in terms.chunks(batch * 8).zip(out.chunks_mut(batch * n * 7)) {
                    scope.spawn(move || work(p, r));
                }
            });
        }
    })
    .map_or(-1, |_| 0)
}

/// # Safety
/// n doubles in x and n writable doubles in out, disjoint, aligned and initialized.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn quant_roll(
    n: usize,
    width: usize,
    mode: usize,
    x: *const f64,
    out: *mut f64,
) -> i32 {
    if width == 0 || mode > 5 {
        return -1;
    }
    let (x, out) = unsafe { (read(x, n), write(out, n)) };
    out.fill(f64::NAN);
    for (i, w) in x.windows(width).enumerate() {
        if w.iter().any(|a| !a.is_finite()) {
            continue;
        }
        let m = width as f64;
        out[i + width - 1] = match mode {
            0 => w.iter().sum::<f64>() / m,
            1 => {
                let mean = w.iter().sum::<f64>() / m;
                (w.iter().map(|a| (a - mean).powi(2)).sum::<f64>() / m).sqrt()
            }
            2 => w.iter().copied().fold(f64::NEG_INFINITY, f64::max),
            3 => w.iter().copied().fold(f64::INFINITY, f64::min),
            4 => w.iter().sum(),
            _ => 100. * w.iter().filter(|&&a| a <= w[width - 1]).count() as f64 / m,
        };
    }
    0
}

/// # Safety
/// weights contains 19012 doubles, data is n by 100 for training, n by 96 for inference.
/// out is n by 4 and may not alias either input.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn quant_net(
    n: usize,
    epochs: usize,
    weights: *mut f64,
    data: *const f64,
    out: *mut f64,
) -> i32 {
    std::panic::catch_unwind(|| {
        assert!(n <= 1_000_000 && epochs <= 1000);
        let weights = unsafe { write(weights, 19012) };
        let mut model = search::Network::from_flat(weights);
        if epochs == 0 {
            unsafe { model.infer(read(data, n * 96), write(out, n * 4)) };
        } else {
            model.fit_vectors(unsafe { read(data, n * 100) }, epochs, weights);
        }
    })
    .map_or(-1, |_| 0)
}
