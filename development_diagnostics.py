"""Reconcile the validation ledger and compare paired daily outcomes."""
from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd


def main():
    root = Path("market_data/development_202011_202111")
    runs = pd.read_csv(root / "validation.csv")
    days = pd.read_csv(root / "daily.csv")
    keys = ["symbol", "arm", "seed"]
    assert len(runs) == 40 and not runs.duplicated(keys).any()
    rng = np.random.default_rng(202011)
    stats, contrasts = [], []
    for (symbol, arm, seed), d in days.groupby(keys):
        r = runs.set_index(keys).loc[symbol, arm, seed]
        assert d.timestamp.is_monotonic_increasing and d.timestamp.is_unique
        assert d.timestamp.min() >= "2021-07-01" and d.timestamp.max() < "2021-12-01"
        assert d.side.abs().sum() == r.trades
        pnl = d.net.to_numpy()
        eq = np.r_[10000, 10000+pnl.cumsum()]
        ret = pnl / eq[:-1]
        scale = 365 if symbol.endswith("USDT") else 252
        np.testing.assert_allclose([r.net,r.drawdown,r.sharpe,r.profit_factor],
            [pnl.sum()/10000, max(1-eq/np.maximum.accumulate(eq)),
             ret.mean()/ret.std(ddof=1)*scale**.5, pnl[pnl>0].sum()/-pnl[pnl<0].sum()])
        stats.append(dict(symbol=symbol,arm=arm,seed=seed,
            without_best=(pnl.sum()-max(pnl))/10000,
            long_pnl=d.net[d.side==1].sum(),short_pnl=d.net[d.side==-1].sum(),
            mean_trade=pnl.sum()/r.trades))
    runs = runs.merge(pd.DataFrame(stats), on=keys)
    for symbol, d in days.groupby("symbol"):
        # Keep the two arms and all seeds paired on the same market dates.
        pair = d.pivot(index="timestamp",columns=["arm","seed"],values="net")
        diff = (pair.guided-pair.random).to_numpy()
        n = len(diff)
        row = dict(symbol=symbol, wins=int((diff.sum(axis=0)>0).sum()),
                   mean_gap_pp=diff.sum(axis=0).mean()/100)
        for width in (5,10):
            starts = rng.integers(n,size=(5000,(n+width-1)//width))
            idx = ((starts[:,:,None]+np.arange(width))%n).reshape(5000,-1)[:,:n]
            gaps = diff.mean(axis=1)[idx].sum(axis=1)/100
            row[f"low{width}"],row[f"high{width}"] = np.percentile(gaps,[2.5,97.5])
        contrasts.append(row)
    counts = set()
    for path in root.glob("*.sqlite"):
        with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
            rules = db.execute("SELECT json_extract(result,'$.rule') FROM trials").fetchall()
            assert len(rules)==80
            counts.update((path.stem.split("-")[0],rule) for rule, in rules)
        db.close()
    print("Distinct market/rule pairs", len(counts))
    group = runs.groupby(["symbol","arm"])
    summary = group.median(numeric_only=True).drop(columns="seed")
    summary["unique_rules"] = group.rule.nunique()
    summary["eligible_runs"] = group.eligible.sum()
    summary["positive_runs"] = group.net.apply(lambda x:(x>0).sum())
    summary["worst_dd"] = group.drawdown.max()
    summary["trades_min"] = group.trades.min()
    summary["trades_max"] = group.trades.max()
    summary.to_csv(root/"summary.csv")
    runs.to_csv(root/"diagnostics.csv",index=False)
    paired = pd.DataFrame(contrasts)
    paired.to_csv(root/"paired.csv",index=False)
    print(summary.round(5).to_string(),paired.round(3).to_string(),sep="\n")


if __name__ == "__main__":
    main()
