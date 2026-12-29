// Aggregate daily diagnostics over exact Round 3 decision masks.
// Index output directly by rule ID. Both directions share the same mask.
use std::{
    env, fs,
    io::{BufWriter, Write},
};
fn main() {
    let args: Vec<_> = env::args().collect();
    let raw = fs::read(&args[1]).unwrap();
    let data: Vec<_> = raw
        .as_chunks::<8>()
        .0
        .iter()
        .map(|b| f64::from_le_bytes(*b))
        .collect();
    let rows = data.as_chunks::<102>().0;
    assert!(!rows.is_empty() && rows.len() * 102 * 8 == raw.len());
    let mut out = BufWriter::new(fs::File::create_new(&args[2]).unwrap());
    for id in 0..18usize.pow(5) {
        let mut code = id;
        let mut ix = [0; 5];
        for (k, v) in ix.iter_mut().enumerate() {
            *v = 18 * k + code % 18;
            code /= 18;
        }
        let mut sums = [0.; 12];
        let mut n = 0.;
        for r in rows {
            if r[ix[0]] + r[ix[1]] + r[ix[2]] + r[ix[3]] + r[ix[4]] >= 3. {
                n += 1.;
                for k in 0..12 {
                    sums[k] += r[90 + k];
                }
            }
        }
        out.write_all(&(n as f32).to_le_bytes()).unwrap();
        for s in sums {
            out.write_all(&((s / n) as f32).to_le_bytes()).unwrap();
        }
    }
    out.flush().unwrap();
}
