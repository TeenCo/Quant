"""Synthetic throughput benchmark plus fixed-rule data sensitivity. No seed search."""
from pathlib import Path
from dataclasses import replace
from time import perf_counter, process_time
import json
import numpy as np
from parameter_engine import Strategy, Condition, Panel, load, quotes
from screen_v5 import batches
from test_parameters import fixture

OUT=Path("market_data/pre_seed_02")


def throughput():
    start=perf_counter()
    panel=Panel({k:fixture(k,250) for k in ("ETHUSDT","BTCUSDT")})
    axes=dict(holding=list(range(1,21)),trailing=[False,True],
              stop=list(range(10,510,10)),target=list(range(10,510,10)))
    n=0
    sums=np.zeros(4)
    for window in range(5,15):
        spec=Strategy("ETHUSDT","long",(Condition("momentum",">",0,window),
                      Condition("lead_lag",">",-.05,5)),leaders=("BTCUSDT",),noise="ema")
        for terms in batches(axes,spec):
            result=panel.screen(spec,terms)
            sums+=result[:,[0,2,3,5]].sum(0)
            n+=len(result)
    assert n==1_000_000
    return dict(seconds=perf_counter()-start,count=n,checksum=sums.tolist())


def audit():
    # One fixed rule per instrument, never ranked. Exclude only the preceding incomplete signal bar.
    report={}
    for symbol in ("AAPL","ETHUSDT","BTCUSDT","EURUSD"):
        from timeframes import load_bars
        rows=load_bars(Path("market_data/history")/symbol/"in_sample/1d.parquet",
                       start="2020-11-01",until="2021-12-01")
        spec=Strategy(symbol,"long",(Condition("ma",">",0,15,fast=2),))
        variants=dict(baseline=rows,
            prior_complete=[dict(b,open_available=b["open_available"] and (i==0 or rows[i-1]["complete"]))
                            for i,b in enumerate(rows)])
        if symbol=="EURUSD":
            variants["ask_and_bid"]=quotes(rows)
        report[symbol]={}
        for name,data in variants.items():
            r,_=Panel({symbol:data}).execute(spec)
            report[symbol][name]={k:r[k] for k in ("profit","sharpe","risk","trades","profit_factor","fees","slippage")}
        hourly=load_bars(Path("market_data/history")/symbol/"in_sample/1h.parquet",
                         start="2020-11-01",until="2021-12-01")
        candidate=replace(spec,frame="1h",holding=5,stop=1.5,target=2.5,unit="atr")
        p=Panel({symbol:hourly})
        stats,ledger=p.execute(candidate)
        compact=p.screen(candidate,[[5,False,1.5,2.5]])[0]
        np.testing.assert_allclose(compact[:5],[stats[k] for k in ("profit","sharpe_per_bar","risk","trades","profit_factor")],atol=1e-10)
        report[symbol]["hourly_execution_check"]={k:stats[k] for k in ("profit","sharpe_per_bar","risk","trades","profit_factor","fees","slippage")}
    return report


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    import sys
    if "--audit" in sys.argv:
        result=audit()
        (OUT/"sensitivity.json").write_text(json.dumps(result,indent=2))
    else:
        cpu=process_time()
        runs=[throughput() for _ in range(3)]
        assert all(r["checksum"]==runs[0]["checksum"] for r in runs)
        result=dict(runs=runs,cpu_seconds=process_time()-cpu,median=float(np.median([r["seconds"] for r in runs])))
        (OUT/"throughput.json").write_text(json.dumps(result,indent=2))
    print(result)
