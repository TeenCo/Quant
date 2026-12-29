// Exact integer screen of all 250 x 250 x 250 x 100 regime combinations.
use std::{
    env, fs,
    io::{BufWriter, Write},
};
const R: usize = 25000;
const W: usize = R.div_ceil(64);
type Bits = [u64; W];
type Row = [i64; 7]; // trades, three blocks, total, largest win, canonical
fn pair(a: Row, b: Row) -> Row {
    [
        a[0] + b[0],
        a[1] + b[1],
        a[2] + b[2],
        a[3] + b[3],
        a[4] + b[4],
        a[5].max(b[5]),
        a[6] * b[6],
    ]
}
struct Index {
    sorted: Vec<(i64, usize)>,
    snapshots: Vec<Bits>,
}
impl Index {
    fn build(rows: &[Row], f: impl Fn(Row) -> i64) -> Self {
        let mut sorted: Vec<_> = rows.iter().enumerate().map(|(i, r)| (f(*r), i)).collect();
        sorted.sort_unstable();
        let mut snapshots = Vec::new();
        let mut bits = [0; W];
        for (k, &(_, i)) in sorted.iter().rev().enumerate() {
            if k % 32 == 0 {
                snapshots.push(bits);
            }
            bits[i / 64] |= 1 << (i % 64);
        }
        if sorted.len() % 32 == 0 {
            snapshots.push(bits);
        }
        Self { sorted, snapshots }
    }
    fn above(&self, x: i64, b: &mut Bits) {
        let k = self.sorted.partition_point(|p| p.0 <= x);
        let n = self.sorted.len() - k;
        *b = self.snapshots[n / 32];
        for &(_, i) in &self.sorted[k..k + n % 32] {
            b[i / 64] |= 1 << (i % 64);
        }
    }
}
fn main() {
    let args: Vec<_> = env::args().collect();
    let raw = fs::read(&args[1]).unwrap();
    assert_eq!(raw.len(), 850 * 7 * 8);
    let d: Vec<Row> = raw
        .as_chunks::<56>()
        .0
        .iter()
        .map(|r| {
            std::array::from_fn(|i| i64::from_le_bytes(r[i * 8..i * 8 + 8].try_into().unwrap()))
        })
        .collect();
    let right: Vec<_> = (0..R)
        .map(|k| {
            let i = (k * 7919 + 5) % R;
            pair(d[500 + i / 100], d[750 + i % 100])
        })
        .collect();
    let mut canonical = [0u64; W];
    for (k, r) in right.iter().enumerate() {
        canonical[k / 64] |= (r[6] as u64) << (k % 64);
    }
    let net = Index::build(&right, |r| r[4]);
    let ex = Index::build(&right, |r| r[4] - r[5]);
    let trades = Index::build(&right, |r| r[0]);
    let blocks: Vec<_> = (1..4).map(|i| Index::build(&right, |r| r[i])).collect();
    let mut out = BufWriter::new(fs::File::create_new(&args[2]).unwrap());
    let mut buf = [[0u64; W]; 6];
    for j in 0..62500 {
        let a = pair(d[j / 250], d[250 + j % 250]);
        let positive = R - net.sorted.partition_point(|p| p.0 <= -a[4]);
        let (mut passes, mut distinct, mut sample) = (0u32, 0u32, u32::MAX);
        if positive > 0 && a[4] + net.sorted.last().unwrap().0 > a[5] {
            net.above(a[5] - a[4], &mut buf[0]);
            ex.above(-a[4], &mut buf[1]);
            trades.above(29 - a[0], &mut buf[2]);
            for i in 0..3 {
                blocks[i].above(-a[i + 1], &mut buf[i + 3]);
            }
            let offset = (j * 173 + 5) % W;
            for i in 0..W {
                let k = (offset + i) % W;
                let good = (buf[3][k] & buf[4][k]) | ((buf[3][k] | buf[4][k]) & buf[5][k]);
                let pass = buf[0][k] & buf[1][k] & buf[2][k] & good;
                passes += pass.count_ones();
                let unique = pass & canonical[k];
                if a[6] != 0 && unique != 0 {
                    distinct += unique.count_ones();
                    if sample == u32::MAX {
                        sample =
                            (((k * 64 + unique.trailing_zeros() as usize) * 7919 + 5) % R) as u32;
                    }
                }
            }
        }
        for x in [positive as u32, passes, distinct, sample] {
            out.write_all(&x.to_le_bytes()).unwrap();
        }
    }
    out.flush().unwrap();
}
