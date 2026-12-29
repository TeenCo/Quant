// Seed 4. Each paired record covers both directions on the same calendar.
use std::{
    env, fs,
    hash::{DefaultHasher, Hash, Hasher},
    io::{BufWriter, Write},
};
type Mask = [u64; 6];
const COUNT: usize = 12_500_000;
fn mask(id: usize, v: &[Mask; 126]) -> (Mask, usize) {
    let mut code = id;
    let mut family = 0;
    let mut a = [0; 7];
    for (k, i) in a.iter_mut().enumerate() {
        let d = code % 18;
        code /= 18;
        *i = 18 * k + d;
        family |= (d / 9) << k;
    }
    let mut m = [0; 6];
    for w in 0..6 {
        let [a, b, c, d, e, f, g] = a.map(|i| v[i][w]);
        // Carry-save adder: the high bit of the seven-vote sum is majority.
        let x = a ^ b ^ c;
        let y = d ^ e ^ f;
        let u = (a & b) | (c & (a ^ b));
        let t = (d & e) | (f & (d ^ e));
        let z = (x & y) | (g & (x ^ y));
        m[w] = (u & t) | (z & (u ^ t));
    }
    (m, family)
}
// Open addressing stores only the ID. Recompute the full mask for exact equality.
fn insert(table: &mut [u32], id: usize, m: Mask, v: &[Mask; 126]) -> bool {
    let mut h = DefaultHasher::new();
    m.hash(&mut h);
    let mut slot = h.finish() as usize & (table.len() - 1);
    loop {
        let old = table[slot];
        if old == 0 {
            table[slot] = (id + 1) as u32;
            return true;
        }
        if mask(old as usize - 1, v).0 == m {
            return false;
        }
        slot = (slot + 1) & (table.len() - 1);
    }
}

struct Review {
    counts: [u8; 128],
    kept: Vec<Mask>,
    passed: usize,
}
fn main() {
    let args: Vec<_> = env::args().collect();
    let raw = fs::read(&args[1]).unwrap();
    let data: Vec<_> = raw
        .as_chunks::<8>()
        .0
        .iter()
        .map(|b| f64::from_le_bytes(*b))
        .collect();
    let rows = data.as_chunks::<142>().0;
    let n = rows.len();
    assert!(n <= 384 && n > 100 && n * 142 * 8 == raw.len());
    let year: f64 = args[3].parse().unwrap();
    let mut v = [[0u64; 6]; 126];
    for (i, r) in rows.iter().enumerate() {
        if r[126] > 0. {
            for k in 0..126 {
                v[k][i / 64] |= (r[k] as u64) << (i % 64);
            }
        }
    }
    let mut table = vec![0u32; 1 << 24];
    let mut unique = 0;
    let mut review = [0, 1].map(|_| Review {
        counts: [0; 128],
        kept: vec![],
        passed: 0,
    });
    let mut out = BufWriter::with_capacity(1 << 20, fs::File::create_new(&args[2]).unwrap());
    for j in 0..COUNT {
        let id = (j * 2654435761 + 4) % 18usize.pow(7);
        let (m, family) = mask(id, &v);
        let first = insert(&mut table, id, m, &v);
        unique += first as usize;
        let mut eq = [10000.; 2];
        let mut peak = [10000f64; 2];
        let mut dd = [0f64; 2];
        let mut sum = [0.; 2];
        let mut sq = [0.; 2];
        let mut win = [0.; 2];
        let mut loss = [0.; 2];
        let mut best = [0f64; 2];
        let mut blocks = [[0.; 3]; 2];
        let mut forecast = [0.; 12];
        let mut trades = 0.;
        let mut scored = 0.;
        for (w, &bits) in m.iter().enumerate() {
            let mut b = bits;
            while b != 0 {
                let i = w * 64 + b.trailing_zeros() as usize;
                b &= b - 1;
                let r = &rows[i];
                trades += 1.;
                for s in 0..2 {
                    let p = r[127 + s];
                    let ret = p / eq[s];
                    eq[s] += p;
                    peak[s] = peak[s].max(eq[s]);
                    dd[s] = dd[s].max(1. - eq[s] / peak[s]);
                    sum[s] += ret;
                    sq[s] += ret * ret;
                    win[s] += p.max(0.);
                    loss[s] += (-p).max(0.);
                    best[s] = best[s].max(p);
                    blocks[s][i * 3 / n] += p;
                }
                scored += r[129];
                for k in 0..12 {
                    forecast[k] += r[130 + k];
                }
            }
        }
        let mut record = [0u8; 132];
        record[..4].copy_from_slice(&(id as u32).to_le_bytes());
        for s in 0..2 {
            let rev = &mut review[s];
            let ex = win[s] - loss[s] - best[s];
            let good = blocks[s].iter().filter(|x| **x > 0.).count();
            let pass = trades >= 30. && ex > 0. && good >= 2;
            rev.passed += (pass && first) as usize;
            let keep = first
                && pass
                && rev.counts[family] < 4
                && rev.kept.iter().all(|other| {
                    (0..6)
                        .map(|k| (m[k] ^ other[k]).count_ones() as usize)
                        .sum::<usize>()
                        * 100
                        >= 12 * n
                });
            if keep {
                rev.counts[family] += 1;
                rev.kept.push(m);
            }
            let nf = n as f64;
            let sd = ((sq[s] - sum[s] * sum[s] / nf) / (nf - 1.)).sqrt();
            let sr = if sd > 0. {
                sum[s] / nf * year.sqrt() / sd
            } else {
                f64::NAN
            };
            let pf = if loss[s] > 0. {
                win[s] / loss[s]
            } else {
                f64::NAN
            };
            let flags = first as usize + 2 * pass as usize + 4 * keep as usize;
            let mut values = [0.; 16];
            values[..10].copy_from_slice(&[
                (eq[s] - 10000.) / 10000.,
                sr,
                dd[s],
                trades,
                pf,
                ex / 10000.,
                good as f64,
                flags as f64,
                scored,
                family as f64,
            ]);
            for k in 0..6 {
                values[10 + k] = forecast[6 * s + k] / scored;
            }
            for (k, a) in values.iter().enumerate() {
                let offset = 4 + 64 * s + 4 * k;
                record[offset..offset + 4].copy_from_slice(&(*a as f32).to_le_bytes());
            }
        }
        out.write_all(&record).unwrap();
        if (j + 1) % 2500000 == 0 {
            println!("{} paired rules, {} distinct", j + 1, unique);
        }
    }
    out.flush().unwrap();
    for r in review {
        println!("{} flagged, {} retained", r.passed, r.kept.len());
    }
}
