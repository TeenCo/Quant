use quant_native::{market, parameters, search};
mod sweep;
use market::*;
use search::Network;
use std::{
    fs,
    io::{BufWriter, Write},
    path::Path,
    time::Instant,
};

const SYMBOLS: [&str; 4] = ["BTCUSDT", "ETHUSDT", "EURUSD", "AAPL"];
fn run(input: &Path, out: &Path, symbol: &str) {
    let m = Market::read(input, symbol);
    let sig = signals(&m);
    let file = |tag: &str| {
        BufWriter::new(fs::File::create_new(out.join(format!("{symbol}_{tag}.csv"))).unwrap())
    };
    let mut trials = file("trials");
    let mut folds = file("folds");
    let mut daily = file("daily");
    let mut runs = file("runs");
    writeln!(
        trials,
        "direction,seed,arm,fold,id,rule,profit,trades,score,eligible,admissible"
    )
    .unwrap();
    writeln!(
        folds,
        "direction,seed,arm,fold,rule,profit,trades,fees,slippage"
    )
    .unwrap();
    writeln!(daily,"direction,seed,arm,fold,minute,side,entry,exit,units,gross,fees,slippage,net,continuous_equity").unwrap();
    writeln!(runs,"direction,seed,arm,net,sharpe,drawdown,trades,profit_factor,fees,slippage,cash_months,double_fee_net,without_best").unwrap();
    let initial: Vec<_> = (47..52).map(|s| Network::read(input, s)).collect();
    for (direction, side) in [("long", 1), ("short", -1)] {
        let mut total = [[Stats::default(); 2]; 5];
        let mut cash = [[0; 2]; 5];
        for month in 8..13 {
            let (start, cut, end) = m.fold(month);
            let fold = format!("2021-{:02}-01", month - 1);
            let table = grid(&m, &sig, start, cut, side);
            for (k, init) in initial.iter().enumerate() {
                let seed = k + 47;
                let mut net = init.clone();
                let mut ids = [Vec::new(), Vec::new()];
                for _ in 0..10 {
                    for (a, path) in ids.iter_mut().enumerate() {
                        let batch = net.choose(path, a, &table);
                        path.extend(batch);
                    }
                    net.fit(&ids[0], &table);
                }
                for (a, arm) in ["guided", "random"].iter().enumerate() {
                    let key = format!("{direction},{seed},{arm}");
                    let mut best = None;
                    let mut top = f64::NEG_INFINITY;
                    for (i, &id) in ids[a].iter().enumerate() {
                        let (s, score) = table[id];
                        writeln!(
                            trials,
                            "{key},{fold},{},{},{},{},{score},{},{}",
                            i + 1,
                            Rule::at(id).name(),
                            s.pnl / CAP,
                            s.trades,
                            s.eligible(),
                            s.passes(score)
                        )
                        .unwrap();
                        if s.passes(score) && score > top {
                            top = score;
                            best = Some(id)
                        }
                    }
                    let mut block = Stats::default();
                    let all = &mut total[k][a];
                    cash[k][a] += best.is_none() as usize;
                    for i in cut..end {
                        let active = best.is_some_and(|id| sig[id][i] == side);
                        let f = m.fill(i, if active { side } else { 0 });
                        block.push(f);
                        all.push(f);
                        writeln!(
                            daily,
                            "{key},{fold},{},{},{},{},{},{},{},{},{},{}",
                            m.bars[i].t,
                            f.side,
                            f.entry,
                            f.exit,
                            f.q,
                            f.gross,
                            f.fee,
                            f.slip,
                            f.net,
                            CAP + all.pnl
                        )
                        .unwrap();
                    }
                    let rule = best.map_or_else(|| "cash".into(), |id| Rule::at(id).name());
                    writeln!(
                        folds,
                        "{key},{fold},{rule},{},{},{},{}",
                        block.pnl / CAP,
                        block.trades,
                        block.fee,
                        block.slip
                    )
                    .unwrap();
                    if month == 12 {
                        writeln!(
                            runs,
                            "{key},{},{},{},{},{},{},{},{},{},{}",
                            all.pnl / CAP,
                            all.sr() * m.annual.sqrt(),
                            all.risk,
                            all.trades,
                            all.pf(),
                            all.fee,
                            all.slip,
                            cash[k][a],
                            (all.pnl - all.fee) / CAP,
                            (all.pnl - all.best) / CAP
                        )
                        .unwrap();
                    }
                }
            }
        }
    }
    for mut f in [trials, folds, daily, runs] {
        f.flush().unwrap()
    }
    println!("{symbol} complete");
}

fn main() {
    let args: Vec<_> = std::env::args().collect();
    if args.len() == 2 && args[1] == "parameters" {
        parameters::run();
        return;
    }
    assert!(
        args.len() == 4,
        "expected replay|sweep|screen INPUT_DIRECTORY NEW_OUTPUT_DIRECTORY"
    );
    let input = Path::new(&args[2]);
    let out = Path::new(&args[3]);
    fs::create_dir(out).expect("use a fresh output directory");
    let now = Instant::now();
    match args[1].as_str() {
        "replay" => std::thread::scope(|scope| {
            for symbol in SYMBOLS {
                scope.spawn(move || run(input, out, symbol));
            }
        }),
        "sweep" | "screen" => sweep::run(input, out, args[1] == "screen"),
        _ => panic!("expected replay, sweep or screen"),
    }
    println!(
        "{} wall seconds {:.3}",
        args[1],
        now.elapsed().as_secs_f64()
    );
}
