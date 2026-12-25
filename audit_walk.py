"""Verify V3 decisions and reconstruct continuous, fixed-notional equity."""
import json
import sqlite3
import numpy as np
import pandas as pd

from walk_forward import ROOT
from benchmark_gate import benchmarks, verify
from research_engine import FEE_RATES,TICKS


def audit(root=ROOT, budget=40):
    f = pd.read_csv(root/"folds.csv")
    d = pd.read_csv(root/"daily.csv")
    keys = ["symbol","direction","arm","seed"]
    assert len(f)==400 and not f.duplicated(keys+["fold"]).any()
    assert (f.train_end<=f["first"]).all() and (f["last"]<="2021-12-01T00:00:00+00:00").all()
    assert (f.train_start>="2020-11-01").all()
    assert ((f.rule=="cash")==(f.candidate_count==0)).all()
    for (symbol,cut,direction,seed), choices in f.groupby(["symbol","fold","direction","seed"]):
        path = root/f"{symbol}-{cut}-{direction}-{seed}.sqlite"
        with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
            config = json.loads(db.execute("SELECT payload FROM state").fetchone()[0])["config"]
            assert (config["direction"],config["fee"],config["tick"],config["ticks_per_fill"]) == (
                direction,FEE_RATES[symbol],TICKS[symbol],1)
            for row in choices.itertuples():
                trials = [json.loads(t[0]) for t in db.execute(
                    "SELECT result FROM trials WHERE arm=? ORDER BY id",(row.arm,))]
                assert len(trials)==budget
                valid = [t for t in trials if not t["rejected"]]
                assert len(valid)==row.candidate_count
                if valid:
                    best = max(valid,key=lambda t:t["score"])
                    assert row.rule==" ".join(map(str,best["rule"]))
                    assert best["profit"]*10000>best["best_trade"]
        db.close()
    assert not d.duplicated(keys+["timestamp"]).any()
    assert (d.timestamp.str[:7]==d.fold.str[:7]).all()
    assert (d.loc[d.cash,"side"]==0).all()
    assert (d.side==0).where(d.side==0,d.side==np.where(d.direction=="long",1,-1)).all()
    np.testing.assert_allclose(d.fees,d.units.abs()*(d.entry+d.exit).fillna(0)*d.symbol.map(FEE_RATES))
    np.testing.assert_allclose(d.slippage,2*d.units.abs()*d.symbol.map(TICKS))
    np.testing.assert_allclose(d.net,d.gross-d.fees-d.slippage,atol=1e-9)
    byfold = d.groupby(keys+["fold"])
    expected = f.set_index(keys+["fold"]).sort_index()
    np.testing.assert_allclose(byfold.net.sum()/10000,expected.profit,atol=1e-12)
    np.testing.assert_array_equal(byfold.side.apply(lambda x:x.abs().sum()),expected.trades)
    passive = benchmarks(d)
    rows = []
    for key, days in d.groupby(keys):
        assert days.timestamp.is_monotonic_increasing and days.fold.nunique()==5
        x = days.net.to_numpy()
        eq = np.r_[10000,10000+x.cumsum()]
        ret = x/eq[:-1]
        annual = 365 if key[0].endswith("USDT") else 252
        losses = -x[x<0].sum()
        d.loc[days.index,"continuous_equity"] = eq[1:]
        asset, market = passive[key[:2]]
        gate = verify(x.sum()/10000, days.side.abs().sum(), asset,
                      passive[key[0], "long"][1], market, key[1])
        rows.append(dict(zip(keys,key), **gate, net=x.sum()/10000,
            sharpe=ret.mean()/ret.std(ddof=1)*annual**.5 if ret.std(ddof=1) else None,
            drawdown=max(1-eq/np.maximum.accumulate(eq)),trades=days.side.abs().sum(),
            profit_factor=x[x>0].sum()/losses if losses else None,
            cash_months=days.groupby("fold").cash.first().sum(),
            fees=days.fees.sum(),slippage=days.slippage.sum(),
            double_fee_net=(x.sum()-days.fees.sum())/10000,
            without_best=(x.sum()-max(0,x.max()))/10000))
    runs = pd.DataFrame(rows)
    assert len(runs)==80
    runs.to_csv(root/"runs.csv",index=False)
    d.to_csv(root/"equity.csv",index=False)
    group = runs.groupby(keys[:3])
    summary = group.median(numeric_only=True).drop(columns="seed")
    summary["cash_decisions"] = group.cash_months.sum()
    summary["positive_seeds"] = group.net.apply(lambda x:(x>0).sum())
    summary["passing_seeds"] = group.benchmark_pass.sum()
    summary["benchmark_pass"] = summary["passing_seeds"] > group.size()/2
    summary["sharpe_count"] = group.sharpe.count()
    summary["pf_count"] = group.profit_factor.count()
    summary.to_csv(root/"summary.csv")
    print(summary.round(4).to_string())
    print("Neighbor probes", f.probes.sum(),"Cash decisions",(f.rule=="cash").sum())


if __name__=="__main__":
    audit()
