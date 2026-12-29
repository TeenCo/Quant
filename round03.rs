use std::{
    collections::HashSet,
    fs,
    io::{BufWriter, Write},
};
fn main() {
    let args: Vec<_> = std::env::args().collect();
    let raw = fs::read(&args[1]).unwrap();
    let data: Vec<_> = raw
        .as_chunks::<8>()
        .0
        .iter()
        .map(|b| f64::from_le_bytes(*b))
        .collect();
    let rows = data.as_chunks::<92>().0;
    let n = rows.len();
    assert!(n <= 384 && n > 100 && n * 92 == data.len());
    let mut seen = HashSet::with_capacity(18usize.pow(5));
    let mut out = BufWriter::new(fs::File::create_new(&args[2]).unwrap());
    let mut kept: Vec<[u64; 6]> = vec![];
    let mut counts = [0; 32];
    let year: f64 = args[3].parse().unwrap();
    for j in 0..18usize.pow(5) {
        // Coprime stride through the fixed Cartesian grid
        let id = (j * 774911 + 307) % 18usize.pow(5);
        let mut code = id;
        let mut ix = [0; 5];
        let mut family = 0;
        for k in 0..5 {
            let digit = code % 18;
            code /= 18;
            ix[k] = 2 + 18 * k + digit;
            family |= (digit / 9) << k;
        }
        let mut mask = [0u64; 6];
        let (mut eq, mut peak, mut dd, mut sum, mut sq, mut win, mut loss, mut best, mut trades) =
            (10000., 10000f64, 0f64, 0., 0., 0., 0., 0f64, 0.);
        let mut blocks = [0.; 3];
        for (i, r) in rows.iter().enumerate() {
            if r[0] == 0. || r[ix[0]] + r[ix[1]] + r[ix[2]] + r[ix[3]] + r[ix[4]] < 3. {
                continue;
            }
            mask[i / 64] |= 1 << (i % 64);
            let p = r[1];
            let ret = p / eq;
            eq += p;
            peak = peak.max(eq);
            dd = dd.max(1. - eq / peak);
            sum += ret;
            sq += ret * ret;
            trades += 1.;
            win += p.max(0.);
            loss += (-p).max(0.);
            best = best.max(p);
            blocks[i * 3 / n] += p;
        }
        let distinct = seen.insert(mask);
        let pass =
            trades >= 30. && win - loss > best && blocks.iter().filter(|x| **x > 0.).count() >= 2;
        let keep = distinct
            && pass
            && counts[family] < 4
            && kept.iter().all(|other| {
                (0..6)
                    .map(|i| (mask[i] ^ other[i]).count_ones() as usize)
                    .sum::<usize>()
                    * 100
                    >= 12 * n
            });
        if keep {
            counts[family] += 1;
            kept.push(mask);
        }
        let m = n as f64;
        let sd = ((sq - sum * sum / m) / (m - 1.)).sqrt();
        let sr = if sd > 0. {
            sum / m * year.sqrt() / sd
        } else {
            f64::NAN
        };
        let pf = if loss > 0. { win / loss } else { f64::NAN };
        for v in [
            id as f64,
            family as f64,
            (eq - 10000.) / 10000.,
            sr,
            dd,
            trades,
            pf,
            (win - loss - best) / 10000.,
            blocks[0],
            blocks[1],
            blocks[2],
            distinct as u8 as f64,
            pass as u8 as f64,
            keep as u8 as f64,
        ] {
            out.write_all(&v.to_le_bytes()).unwrap();
        }
    }
    out.flush().unwrap();
    println!("{} distinct, {} retained", seen.len(), kept.len());
}
