"""Round 02: predeclared compact screen followed by fold-specific V5 discovery."""
from pathlib import Path
from dataclasses import replace,asdict
from itertools import product
from time import perf_counter
import hashlib,json
import numpy as np
from parameter_engine import Strategy,Condition,Panel,load
from parameter_search import walk_forward
from walk_forward import folds
from screen_v5 import METRICS

OUT=Path("market_data/seed_round_02")
SYMBOLS=("BTCUSDT","ETHUSDT")
SIDES=("long","short")
SEEDS=list(range(52,57))
BUDGET=30
FAMILIES=("momentum","reversal","ma","acceleration","relative_value","stat_arb","rsi","confirmation")
VARIANTS=list(product((2,3,5,8,12),(False,True),range(50,501,50),range(100,1001,100)))
TERMS=np.array(VARIANTS,float)


def templates(symbol,direction):
    long=direction=="long"
    other=SYMBOLS[1-SYMBOLS.index(symbol)]
    op=">" if long else "<"
    for family,n,noise,strong in product(FAMILIES,(5,10,20,40),("raw","ema","median","kalman"),(False,True)):
        threshold=(1 if long else -1)*(.01 if strong else 0.)
        leaders=(other,) if family in ("relative_value","stat_arb","confirmation") else ()
        if family=="rsi":
            entry=(Condition("rsi","<" if long else ">",(35 if strong else 45) if long else (65 if strong else 55),n),)
        elif family=="confirmation":
            entry=(Condition("momentum",op,threshold,n),Condition("lead_lag",op,0.,n,delay=1))
        else:
            entry=(Condition(family,op,threshold*50 if family=="stat_arb" else threshold,n,fast=2),)
        yield Strategy(symbol,direction,entry,leaders=leaders,noise=noise,filter_window=7)


def instantiate(base,j):
    hold,trail,stop,target=VARIANTS[j]
    return replace(base,holding=hold,trailing=trail,stop=stop,target=target)


def ordering(m):
    # Rank training only. Prefer robust, positive high-Sharpe candidates.
    net,sr,dd,trades,pf,_,_,without,stress,consistency=m.T
    valid=(trades>=20)&np.isfinite(sr)
    strong=valid&(net>0)&(without>0)&(stress>0)
    rank=np.where(strong,2,np.where(valid,1,0))
    score=np.nan_to_num(sr,nan=-100.)-4*dd+.25*consistency
    return np.lexsort((np.arange(len(m)),-net,-score,-rank)),valid,strong


def register():
    OUT.mkdir(parents=True,exist_ok=True)
    spec={f"{sym}-{side}":[asdict(s) for s in templates(sym,side)] for sym,side in product(SYMBOLS,SIDES)}
    assert len({json.dumps(x,sort_keys=True) for g in spec.values() for x in g})==1024
    assert len(set(VARIANTS))==1000
    files=[Path(n) for n in ("seed_round_02.py","parameter_engine.py","parameter_search.py",
            "adaptive_discovery.py","selection_tests.py","strategy_methods.py","native_v4.py","benchmark_gate.py",
            "market_data/spy_jul_nov_2021.json","market_data/rust_v3/input/sha256")]
    manifest=dict(templates=spec,variants=VARIANTS,metrics=METRICS,seeds=SEEDS,budget=BUDGET,
        start="2020-11-01",until="2021-12-01",fee_rate=.001,tick=.01,adverse_ticks_per_fill=1,
        folds="Eight months rolling, next month July-November 2021, first 50 training bars warm up",
        selection="One training leader per template. Prefer positive ex-best and double-fee net with >=20 trades and defined Sharpe, then eligible, then others. Rank by Sharpe - 4*DD + .25*consistency, net, lowest index. V5 adaptive vs random, existing cash gates. 1999 resamples. Conditional statistics only.",
        hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    f=OUT/"registration.json"
    if not f.exists():
        f.write_text(json.dumps(manifest,indent=2))
    if json.loads(f.read_text())!=json.loads(json.dumps(manifest)):
        raise ValueError("Registered protocol changed")


def main():
    register()
    data={s:load(s,"1d") for s in SYMBOLS}
    full=Panel(data)
    for symbol,direction in product(SYMBOLS,SIDES):
        label=f"{symbol}-{direction}"
        base=list(templates(symbol,direction))
        pools={}
        specs={}
        for cut,train,future in folds(data[symbol]):
            start=train[0]["timestamp"]
            end=future[0]["timestamp"]
            panel=Panel({k:[b for b in rows if b["timestamp"]>=start and b["end_exclusive"]<=end] for k,rows in data.items()})
            assert panel.markets[symbol]==train
            path=OUT/f"{label}-{cut}.npy"
            now=perf_counter()
            if not path.exists():
                cube=np.stack([panel.screen(s,TERMS) for s in base])
                with path.with_suffix(".partial").open("wb") as file:
                    np.save(file,cube)
                path.with_suffix(".partial").replace(path)
            cube=np.load(path,mmap_mode="r")
            assert cube.shape==(256,1000,10)
            selected=[]
            for i,table in enumerate(cube):
                order,valid,strong=ordering(table)
                j=int(order[0])
                s=instantiate(base[i],j)
                uid=s.uid()
                specs[uid]=s
                selected.append(dict(template=i,variant=j,uid=uid,eligible=int(valid.sum()),robust=int(strong.sum())))
            pools[cut]=[r["uid"] for r in selected]
            assert len(set(pools[cut]))==256
            (OUT/f"{label}-{cut}-pool.json").write_text(json.dumps(selected))
            print(label,cut,"256,000 scored",round(perf_counter()-now,2),flush=True)
        walk_forward(full,specs.values(),OUT,BUDGET,SEEDS,adaptive=True,reps=1999,fold_pools=pools)
        print(label,"forward complete",flush=True)


if __name__=="__main__":
    main()
