"""Recheck immutable Round 01 forward ledgers and exercise the full synthetic workflow."""
import csv
from collections import defaultdict
import json
from pathlib import Path
from time import perf_counter
from unittest.mock import patch
from tempfile import TemporaryDirectory
import numpy as np
from parameter_engine import Strategy,Condition,Panel,seconds
from parameter_search import walk_forward
from selection_tests import validate
from test_parameters import fixture

OUT=Path("market_data/pre_seed_02")


def replay():
    groups=defaultdict(lambda:defaultdict(dict))
    with Path("market_data/seed_round_01/equity.csv").open(newline="") as file:
        for r in csv.DictReader(file):
            seconds(r["timestamp"])
            path=groups[r["symbol"]][r["direction"]+"-"+r["arm"]+"-"+r["seed"]]
            if r["timestamp"] in path:
                raise ValueError("Duplicate session")
            path[r["timestamp"]]=float(r["continuous_equity"])
    result={}
    for symbol,paths in groups.items():
        dates=sorted(next(iter(paths.values())))
        if len(paths)!=20 or any(sorted(v)!=dates for v in paths.values()):
            raise ValueError("Missing or unsynchronized path")
        eq=np.array([[10000.]+[p[t] for t in dates] for p in paths.values()]).T
        x=np.diff(eq,axis=0)/eq[:-1]
        result[symbol]=dict(path_labels=list(paths),**validate(x,reps=1999,block=5))
    return result


def synthetic():
    bars=fixture("BTCUSDT",395)
    spy=[(r["timestamp"],100.,101.) for r in bars[242:]]
    panel=Panel({"BTCUSDT":bars})
    specs=[Strategy("BTCUSDT","long",(Condition("momentum",">",0,w),),holding=2,stop=120,target=230)
           for w in range(3,43)]
    with TemporaryDirectory() as tmp,patch("benchmark_gate.spy_sessions",return_value=spy):
        t=perf_counter()
        run=walk_forward(panel,specs,tmp,20,range(5),adaptive=True,reps=199)
        elapsed=perf_counter()-t
        logs=[json.loads(path.read_text())["diagnostics"] for path in Path(tmp).glob("*selection.json")]
        assert len(logs)==25 and len(run["paths"])==10
        return dict(seconds=elapsed,synthetic=True,folds=5,seeds=5,arms=2,
                    proposals=sum(r["proposed"] for r in logs),
                    unique_within_fold_seed=sum(r["unique_evaluations"] for r in logs),
                    paths=len(run["paths"]),distinct_specifications=len(run["parameters"]))


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    r=replay()
    (OUT/"round01_inference.json").write_text(json.dumps(r,allow_nan=False,indent=2))
    print({k:(v["global_white_p"],v["global_spa_p"],v["pbo"],min(v["by_q"])) for k,v in r.items()},flush=True)
    result=synthetic()
    (OUT/"full_pipeline.json").write_text(json.dumps(result,indent=2))
    print(result)
