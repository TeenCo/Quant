//! Enumerate fixed, lexicographically indexed signed quorum schedules in bounded chunks.
//! No market data or score input. Returns an error before a requested range wraps.
/// # Safety
/// Caller supplies row-major width*n conditions, k initial indices and count*n output bytes.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn votes(
    n: usize,
    width: usize,
    k: usize,
    count: usize,
    rows: *const i8,
    first: *const usize,
    output: *mut i8,
) -> i32 {
    std::panic::catch_unwind(|| {
        assert!(n > 0 && k > 0 && k <= 63 && k <= width && k % 2 == 1);
        let x = unsafe { std::slice::from_raw_parts(rows, width.checked_mul(n).unwrap()) };
        let ix = unsafe { std::slice::from_raw_parts(first, k) };
        let out = unsafe { std::slice::from_raw_parts_mut(output, count.checked_mul(n).unwrap()) };
        enumerate(x, n, ix, count, |i, row| {
            out[i * n..(i + 1) * n].copy_from_slice(row)
        });
    })
    .map_or(-1, |_| 0)
}

pub fn enumerate(
    x: &[i8],
    n: usize,
    first: &[usize],
    count: usize,
    mut emit: impl FnMut(usize, &[i8]),
) {
    let mut dest = vec![0i8; n];
    prefixes(x, n, first, count, |i, a, b, threshold| {
        combine(&mut dest, a, b, threshold);
        emit(i, &dest);
    });
}

pub fn combine(dest: &mut [i8], prefix: &[i8], row: &[i8], threshold: i8) {
    for ((d, a), b) in dest.iter_mut().zip(prefix).zip(row) {
        let s = *a + *b;
        *d = (s > threshold) as i8 - (s < -threshold) as i8;
    }
}

pub fn prefixes(
    x: &[i8],
    n: usize,
    first: &[usize],
    count: usize,
    mut emit: impl FnMut(usize, &[i8], &[i8], i8),
) {
    let k = first.len();
    let width = x.len() / n;
    assert!(k > 0 && k <= 63 && k <= width && k % 2 == 1);
    let mut ix = first.to_vec();
    assert!(ix.windows(2).all(|p| p[0] < p[1]) && ix[k - 1] < width);
    let mut prefix = vec![0i8; n];
    let mut refresh = true;
    let threshold = (k / 2) as i8;
    for i in 0..count {
        if refresh {
            prefix.fill(0);
            for &j in &ix[..k - 1] {
                for (t, v) in prefix.iter_mut().zip(&x[j * n..(j + 1) * n]) {
                    *t += *v;
                }
            }
            refresh = false;
        }
        let j = ix[k - 1];
        emit(i, &prefix, &x[j * n..(j + 1) * n], threshold);
        if i + 1 < count {
            let p = (0..k).rev().find(|&p| ix[p] < width - k + p).unwrap();
            ix[p] += 1;
            for u in p + 1..k {
                ix[u] = ix[u - 1] + 1;
            }
            refresh = p < k - 1;
        }
    }
}
