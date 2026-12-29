//! Bound the maximum for each shared draw without forming a dense score matrix.
//! Inputs are transposed blocks for at most 64 contrasts. No score is published here.
use std::slice::{from_raw_parts as read, from_raw_parts_mut as write};

type Row = [f64; 64];

#[inline(always)]
fn add(sum: &mut Row, src: &Row) {
    for j in 0..64 {
        sum[j] += src[j];
    }
}

/// # Safety
/// Caller provides 395 full and remainder rows and disjoint, aligned output arrays.
/// Each draw contains q block indices followed by one remainder index.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn bounds(
    full: *const Row,
    rem: *const Row,
    starts: *const i32,
    q: usize,
    n: usize,
    batch: usize,
    offset: usize,
    best: *mut f64,
    second: *mut f64,
    winner: *mut i32,
) -> i32 {
    if batch == 0 || batch > 64 || n > 9999 || q > 57 || offset > 768 {
        return -1;
    }
    let (a, b, indices, first, next, id) = unsafe {
        (
            read(full, 395),
            read(rem, 395),
            read(starts, n * (q + 1)),
            write(best, n),
            write(second, n),
            write(winner, n),
        )
    };
    for (i, draw) in indices.chunks_exact(q + 1).enumerate() {
        if draw.iter().any(|&v| !(0..395).contains(&v)) {
            return -1;
        }
        let mut sum = b[draw[q] as usize];
        for &idx in &draw[..q] {
            add(&mut sum, &a[idx as usize]);
        }
        let (mut hi, mut lo, mut k) = (first[i], next[i], id[i]);
        for (j, &v) in sum[..batch].iter().enumerate() {
            if v > hi {
                lo = hi;
                hi = v;
                k = (offset + j) as i32;
            } else if v > lo {
                lo = v;
            }
        }
        first[i] = hi;
        next[i] = lo;
        id[i] = k;
    }
    0
}
