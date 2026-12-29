use crate::market::{N, Rule, Stats};
use std::{fs, path::Path};

#[derive(Clone)]
struct Layer {
    width: usize,
    weights: Vec<f64>,
    bias: Vec<f64>,
}
impl Layer {
    fn forward(&self, x: &[f64], out: &mut [f64], hidden: bool) {
        out.copy_from_slice(&self.bias);
        for (&a, row) in x.iter().zip(self.weights.chunks_exact(self.width)) {
            for (y, w) in out.iter_mut().zip(row) {
                *y += a * w;
            }
        }
        if hidden {
            for v in out {
                *v = v.tanh()
            }
        }
    }
    fn back(&self, gradient: &[f64], input: &[f64], out: &mut [f64]) {
        for ((v, &x), row) in out
            .iter_mut()
            .zip(input)
            .zip(self.weights.chunks_exact(self.width))
        {
            // Split the reduction into independent lanes to avoid a serial dependency.
            let mut sums = [0.; 4];
            for (a, b) in row
                .as_chunks::<4>()
                .0
                .iter()
                .zip(gradient.as_chunks::<4>().0)
            {
                for i in 0..4 {
                    sums[i] += a[i] * b[i]
                }
            }
            *v = sums.iter().sum::<f64>() * (1. - x * x);
        }
    }
    fn accumulate(&mut self, input: &[f64], gradient: &[f64]) {
        for (b, g) in self.bias.iter_mut().zip(gradient) {
            *b += g
        }
        for (row, x) in self.weights.chunks_exact_mut(self.width).zip(input) {
            for (w, g) in row.iter_mut().zip(gradient) {
                *w += x * g
            }
        }
    }
}
#[derive(Clone)]
pub struct Network {
    layers: [Layer; 3],
    pub permutations: Vec<Vec<usize>>,
}
impl Network {
    pub fn from_flat(values: &[f64]) -> Self {
        let mut i = 0;
        let mut read = |n: usize| {
            i += n;
            values[i - n..i].to_vec()
        };
        let layers = [(96, 96), (96, 96), (96, 4)].map(|(n, width)| Layer {
            width,
            weights: read(n * width),
            bias: read(width),
        });
        Self {
            layers,
            permutations: vec![],
        }
    }
    pub fn fit_vectors(&mut self, data: &[f64], epochs: usize, weights: &mut [f64]) {
        let mut samples: Vec<([f64; 96], [f64; 4])> = data
            .as_chunks::<100>()
            .0
            .iter()
            .map(|row| (row[..96].try_into().unwrap(), row[96..].try_into().unwrap()))
            .collect();
        self.train(&mut samples, epochs);
        for (target, value) in weights.iter_mut().zip(
            self.layers
                .iter()
                .flat_map(|l| l.weights.iter().chain(&l.bias)),
        ) {
            *target = *value
        }
    }
    pub fn infer(&self, data: &[f64], out: &mut [f64]) {
        for (x, y) in data
            .as_chunks::<96>()
            .0
            .iter()
            .zip(out.as_chunks_mut::<4>().0.iter_mut())
        {
            y.copy_from_slice(&self.predict(x, &mut [0.; 96], &mut [0.; 96]));
        }
    }
    pub fn read(root: &Path, seed: usize) -> Self {
        let data = fs::read_to_string(root.join(format!("{seed}.txt"))).unwrap();
        let mut lines = data.lines();
        let mut read = |len: usize| {
            let v: Vec<f64> = lines
                .next()
                .unwrap()
                .split_whitespace()
                .map(|s| s.parse().unwrap())
                .collect();
            assert_eq!(v.len(), len);
            v
        };
        let layers = [(4, 96), (96, 96), (96, 4)].map(|(i, width)| Layer {
            width,
            weights: read(i * width),
            bias: read(width),
        });
        let permutations: Vec<Vec<usize>> = lines
            .enumerate()
            .map(|(i, l)| {
                let p: Vec<_> = l
                    .split_whitespace()
                    .map(|s| s.parse::<usize>().unwrap())
                    .collect();
                let mut sorted = p.clone();
                sorted.sort_unstable();
                assert!(sorted.into_iter().eq(0..N - 10 * (i / 2)));
                p
            })
            .collect();
        assert_eq!(permutations.len(), 20);
        Self {
            layers,
            permutations,
        }
    }
    fn predict(&self, x: &[f64], h: &mut [f64], k: &mut [f64]) -> [f64; 4] {
        let mut y = [0.; 4];
        self.layers[0].forward(x, h, true);
        self.layers[1].forward(h, k, true);
        self.layers[2].forward(k, &mut y, false);
        y
    }
    pub fn fit(&mut self, ids: &[usize], grid: &[(Stats, f64)]) {
        let mut samples: Vec<_> = ids
            .iter()
            .filter_map(|&id| {
                let (s, score) = grid[id];
                s.eligible()
                    .then(|| (Rule::at(id).features(), [score, -s.risk, s.sr(), s.share()]))
            })
            .collect();
        self.train(&mut samples, 50);
    }
    fn train<const D: usize>(&mut self, samples: &mut [([f64; D], [f64; 4])], epochs: usize) {
        if samples.len() < 2 {
            return;
        }
        let n = samples.len() as f64;
        for j in 0..4 {
            let mean = samples.iter().map(|(_, y)| y[j]).sum::<f64>() / n;
            let sd = (samples
                .iter()
                .map(|(_, y)| (y[j] - mean).powi(2))
                .sum::<f64>()
                / n)
                .sqrt()
                .max(1e-8);
            for (_, y) in samples.iter_mut() {
                y[j] = (y[j] - mean) / sd
            }
        }
        let mut grad = self.layers.clone();
        for _ in 0..epochs {
            for layer in &mut grad {
                layer.weights.fill(0.);
                layer.bias.fill(0.)
            }
            for (x, y) in samples.iter() {
                let (mut h, mut k, mut dh, mut dk) = ([0.; 96], [0.; 96], [0.; 96], [0.; 96]);
                let mut err = self.predict(x, &mut h, &mut k);
                for j in 0..4 {
                    err[j] = (err[j] - y[j]) / n
                }
                self.layers[2].back(&err, &k, &mut dk);
                self.layers[1].back(&dk, &h, &mut dh);
                grad[0].accumulate(x, &dh);
                grad[1].accumulate(&h, &dk);
                grad[2].accumulate(&k, &err);
            }
            for (layer, g) in self.layers.iter_mut().zip(&grad) {
                for (w, d) in layer.weights.iter_mut().zip(&g.weights) {
                    *w -= 0.04 * d
                }
                for (b, d) in layer.bias.iter_mut().zip(&g.bias) {
                    *b -= 0.04 * d
                }
            }
        }
    }
    pub fn choose(&self, ids: &[usize], arm: usize, grid: &[(Stats, f64)]) -> Vec<usize> {
        let mut seen = [false; N];
        for &id in ids {
            seen[id] = true
        }
        let pool: Vec<_> = (0..N).filter(|&i| !seen[i]).collect();
        let order = &self.permutations[ids.len() / 10 * 2 + arm];
        let mut picks = Vec::new();
        if arm == 0 && ids.iter().filter(|&&id| grid[id].0.eligible()).count() >= 2 {
            let predictions: Vec<_> = pool
                .iter()
                .map(|&id| self.predict(&Rule::at(id).features(), &mut [0.; 96], &mut [0.; 96]))
                .collect();
            for j in [0, 1, 2, 3] {
                for _ in 0..2 {
                    let mut best = f64::NEG_INFINITY;
                    let mut pick = N;
                    for &i in order {
                        if !seen[pool[i]] && predictions[i][j] > best {
                            best = predictions[i][j];
                            pick = pool[i]
                        }
                    }
                    seen[pick] = true;
                    picks.push(pick);
                }
            }
        }
        for &i in order {
            if !seen[pool[i]] {
                picks.push(pool[i]);
                if picks.len() == 10 {
                    break;
                }
            }
        }
        picks
    }
}
