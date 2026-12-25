"""V3 fixed-length rolling selection and monthly forward ledgers."""
import csv
import json
import sqlite3
from pathlib import Path

from research_engine import Market, TrainingBars, WARMUP, backtest, run_engine
from timeframes import load_bars

ROOT = Path("market_data/walk_forward_v3")
SYMBOLS = ("BTCUSDT","ETHUSDT","EURUSD","AAPL")


def folds(bars):
    for month in range(7,12):
        start = f"{2020+(month>=9)}-{(month-9)%12+1:02}-01"
        cut = f"2021-{month:02}-01"
        stop = f"2021-{month+1:02}-01"
        train = TrainingBars(b for b in bars if start <= b["timestamp"] < cut)
        future = [b for b in bars if cut <= b["timestamp"] < stop]
        if len(train)<150 or not future or train[-1]["end_exclusive"] > future[0]["timestamp"]:
            raise ValueError("Missing or overlapping fold")
        yield cut, train, future


def write_csv(name, rows, root=ROOT):
    with (root/name).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def run_symbol(symbol, root=ROOT, budget=40, seeds=range(42,47)):
    decisions, ledger = [], []
    path = Path("market_data/history") / symbol / "in_sample/1d.parquet"
    bars = load_bars(path, start="2020-11-01", until="2021-12-01")
    for cut, train, future in folds(bars):
        validation = Market(train[-WARMUP:] + future)
        for direction in ("long","short"):
            for seed in seeds:
                path = root/f"{symbol}-{cut}-{direction}-{seed}.sqlite"
                run = run_engine(budget, data=train, seed=seed, checkpoint_path=path,
                                 direction=direction)
                fee = run["config"]["fee"]
                with sqlite3.connect(path) as db:
                    trials = [json.loads(r[0]) for r in db.execute("SELECT result FROM trials")]
                db.close()
                for arm, pick in run["selected"].items():
                    pool = [r for r in trials if r["arm"]==arm]
                    assert len({tuple(r["rule"]) for r in pool}) == len(pool) == budget
                    key = dict(symbol=symbol, direction=direction, seed=seed, arm=arm, fold=cut)
                    rule = pick["rule"] if pick else None
                    days = []
                    perf = backtest(validation, rule, fee=fee, direction=direction, ledger=days)
                    for bar,day in zip(future,days,strict=True):
                        if day["side"]:
                            assert abs(day["units"]*(day["exit"]-day["entry"])-day["fees"]-day["net"])<1e-8
                        ledger.append(dict(**key,timestamp=bar["timestamp"],complete=bar["complete"],
                                           cash=not pick, **day))
                    decisions.append(dict(**key, train_start=train[0]["timestamp"],
                        train_end=train[-1]["end_exclusive"], first=future[0]["timestamp"],
                        last=future[-1]["end_exclusive"],fee=fee,tick=validation.tick,
                        candidate_count=sum(r["admissible"] for r in pool),
                        probes=sum(len(r["neighbors"]) for r in pool),
                        rule=" ".join(map(str,rule)) if pick else "cash",
                        **{"train_"+m:pick[m] if pick else None for m in
                           ("profit","trades","sharpe","profit_factor","risk","score",
                            "concentration","stable_fraction")},
                        **{m:perf[m] for m in ("profit","trades","sharpe","profit_factor","risk","fees","slippage")}))
        print(symbol,cut,"completed",flush=True)
    return decisions, ledger


def main():
    ROOT.mkdir(exist_ok=True)
    decisions, ledger = [], []
    for symbol in SYMBOLS:
        choices, days = run_symbol(symbol)
        decisions.extend(choices)
        ledger.extend(days)
    write_csv("folds.csv", decisions)
    write_csv("daily.csv", ledger)


if __name__=="__main__":
    main()
