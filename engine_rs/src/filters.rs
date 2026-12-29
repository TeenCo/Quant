//! Trailing-only endpoints. The host supplies polynomial and spectral FIR weights.
fn median(x: &mut [f64]) -> f64 {
    let n = x.len();
    let (a, b, _) = x.select_nth_unstable_by(n / 2, f64::total_cmp);
    if n.is_multiple_of(2) {
        (*b + a.iter().copied().fold(f64::NEG_INFINITY, f64::max)) / 2.
    } else {
        *b
    }
}

/// # Safety
/// Caller owns n aligned doubles for x and out and width aligned doubles for weights.
/// Output must be writable and separate from both inputs.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn quant_smooth(
    n: usize,
    width: usize,
    mode: usize,
    x: *const f64,
    weights: *const f64,
    out: *mut f64,
) -> i32 {
    if n == 0 || width < 3 || mode > 4 {
        return -1;
    }
    let (x, w, y) = unsafe {
        (
            std::slice::from_raw_parts(x, n),
            std::slice::from_raw_parts(weights, width),
            std::slice::from_raw_parts_mut(out, n),
        )
    };
    y.fill(f64::NAN);
    if mode < 2 {
        let mut value = x[0];
        let mut variance = 1.;
        for (&v, dest) in x.iter().zip(y) {
            variance += 1. / (width as f64).powi(2);
            let gain = if mode == 0 {
                2. / (width as f64 + 1.)
            } else {
                variance / (variance + 1.)
            };
            value += gain * (v - value);
            variance *= 1. - gain;
            *dest = value;
        }
    } else {
        let mut buf = Vec::with_capacity(width);
        for (i, s) in x.windows(width).enumerate() {
            buf.clear();
            y[i + width - 1] = match mode {
                2 => {
                    buf.extend_from_slice(s);
                    median(&mut buf)
                }
                3 => {
                    for pair in s.rchunks_exact(2) {
                        buf.push((pair[0] - pair[1]).abs())
                    }
                    let limit = median(&mut buf) * (2. * (width as f64).ln()).sqrt() / 0.67449;
                    s[width - 1] + (s[width - 2] - s[width - 1]).clamp(-limit, limit) / 2.
                }
                _ => s.iter().zip(w).map(|(a, b)| a * b).sum(),
            };
        }
    }
    0
}
