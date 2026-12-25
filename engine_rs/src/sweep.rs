//! Separate throughput experiment. Never read forward P&L or feed picks to V3.
use crate::{SYMBOLS, market::*};
use std::{
    fs::File,
    io::{BufWriter, Write},
    path::Path,
    time::Instant,
};

fn worker(input: &Path, out: &Path, symbol: &str, screen: bool) {
    let mut export = screen.then(||{
        let mut f=BufWriter::new(File::create_new(out.join(format!("{symbol}_eligible.csv"))).unwrap());
        writeln!(f,"month,side,ma,breakout,trades,net,fees,slippage,drawdown,sharpe,pf,without_best,double_fee_net").unwrap();
        f
    });
    let m = Market::read(input, symbol);
    let mut report =
        BufWriter::new(File::create_new(out.join(format!("{symbol}_sweep.csv"))).unwrap());
    let mut sample =
        BufWriter::new(File::create_new(out.join(format!("{symbol}_samples.csv"))).unwrap());
    writeln!(
        report,
        "month,side,first_ma_id,evaluations,eligible,total_trades,sum_pnl,sum_drawdown"
    )
    .unwrap();
    writeln!(
        sample,
        "month,side,ma_id,breakout_id,trades,pnl,fees,slippage,drawdown,sharpe,pf"
    )
    .unwrap();
    let signals = signals(&m);
    let start_time = Instant::now();
    let mut count = 0usize;
    for month in 8..13 {
        let (start, cut, _) = m.fold(month);
        for side in [-1, 1] {
            let fills: Vec<_> = (start..cut).map(|i| m.fill(i, side)).collect();
            for (a, ma) in signals[..396].iter().enumerate() {
                let mut eligible = 0;
                let mut trades = 0;
                let mut pnl = 0.;
                let mut risk = 0.;
                for (id, br) in signals.iter().enumerate().skip(396) {
                    let mut stats = Stats::default();
                    for (j, f) in fills.iter().enumerate() {
                        let i = start + j;
                        stats.push(if ma[i] == side && br[i] == side {
                            *f
                        } else {
                            Fill::default()
                        });
                    }
                    eligible += stats.eligible() as usize;
                    trades += stats.trades;
                    pnl += stats.pnl;
                    risk += stats.risk;
                    count += 1;
                    if let Some(f) = &mut export
                        && stats.eligible()
                    {
                        writeln!(
                            f,
                            "{},{side},{},{},{},{},{},{},{},{},{},{},{}",
                            month - 1,
                            Rule::at(a).name(),
                            Rule::at(id).name(),
                            stats.trades,
                            stats.pnl / CAP,
                            stats.fee,
                            stats.slip,
                            stats.risk,
                            stats.sr() * m.annual.sqrt(),
                            stats.pf(),
                            (stats.pnl - stats.best) / CAP,
                            (stats.pnl - stats.fee) / CAP
                        )
                        .unwrap();
                    }
                    if a % 97 == 0 && (id - 396) % 137 == 0 {
                        writeln!(
                            sample,
                            "{},{side},{a},{id},{},{},{},{},{},{},{}",
                            month - 1,
                            stats.trades,
                            stats.pnl,
                            stats.fee,
                            stats.slip,
                            stats.risk,
                            stats.sr() * m.annual.sqrt(),
                            stats.pf()
                        )
                        .unwrap();
                    }
                }
                writeln!(
                    report,
                    "{},{side},{a},418,{eligible},{trades},{pnl},{risk}",
                    month - 1
                )
                .unwrap();
            }
        }
    }
    report.flush().unwrap();
    sample.flush().unwrap();
    if let Some(mut f) = export {
        f.flush().unwrap();
    }
    println!(
        "{symbol}: {count} training evaluations in {:.3}s after signal setup",
        start_time.elapsed().as_secs_f64()
    );
}

pub fn run(input: &Path, out: &Path, screen: bool) {
    std::thread::scope(|scope| {
        for symbol in SYMBOLS {
            scope.spawn(move || worker(input, out, symbol, screen));
        }
    });
}
