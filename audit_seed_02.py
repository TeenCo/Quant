"""Reconcile Round 02 screens, monthly decisions and continuous accounts."""
from collections import Counter
import csv
import json
import sqlite3

import numpy as np
from parameter_engine import Strategy,Panel,load,summarize
from seed_round_02 import OUT,SYMBOLS,SIDES,BUDGET,SEEDS,folds,templates,instantiate,ordering,register
from selection_tests import validate


def read(p):
    return json.loads(p.read_text())


def export(name,rows):
    with (OUT/name).open("w",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def audit():
    register()
    data={s:load(s,"1d") for s in SYMBOLS}
    summary,paths,windows,counts=[],[],[],[]
    all_returns=[]
    reasons=Counter()
    for symbol in SYMBOLS:
        blocks=list(folds(data[symbol]))
        for side in SIDES:
            label=f"{symbol}-{side}"
            base=list(templates(symbol,side))
            report=read(OUT/f"{label}-report.json")
            assert len(report["paths"])==10
            all_days={}
            pools={}
            for cut,train,future in blocks:
                start=train[0]["timestamp"]
                stop=future[-1]["end_exclusive"]
                assert train[-1]["end_exclusive"]<=future[0]["timestamp"]
                window=Panel({k:[b for b in rows if b["timestamp"]>=start and b["end_exclusive"]<=stop] for k,rows in data.items()})
                all_days[cut]=window
                arr=np.load(OUT/f"{label}-{cut}.npy",mmap_mode="r")
                pool=read(OUT/f"{label}-{cut}-pool.json")
                assert len(pool)==256 and arr.shape==(256,1000,10)
                assert np.isfinite(arr[:,:,[0,2,3,5,6,7,8,9]]).all()
                for i,(r,table) in enumerate(zip(pool,arr,strict=True)):
                    order,ok,strong=ordering(table)
                    assert r["variant"]==order[0] and r["template"]==i
                    assert r["eligible"]==ok.sum() and r["robust"]==strong.sum()
                    assert instantiate(base[i],r["variant"]).uid()==r["uid"]
                    if i%16==0:
                        sample=instantiate(base[i],r["variant"])
                        m,_=window.execute(sample,50,len(train))
                        ref=[m[k] for k in ("profit","sharpe","risk","trades","profit_factor","fees","slippage","without_best","double_fee_net","consistency")]
                        np.testing.assert_allclose(table[r["variant"]],np.asarray(ref,float),atol=1e-9,rtol=1e-9)
                pools[cut]={r["uid"] for r in pool}
                counts.append(dict(symbol=symbol,side=side,month=cut,screened=256000,
                                   eligible=sum(r["eligible"] for r in pool),robust=sum(r["robust"] for r in pool)))
            for path in report["paths"]:
                seed,arm=path["seed"],path["arm"]
                assert seed in SEEDS and len(path["choices"])==5
                ledger=read(OUT/f"{label}-{seed}-{arm}.json")
                eq=np.array([10000.]+[d["equity"] for d in ledger])
                calls=sum(d["entry"]!=0 for d in ledger)
                m=summarize(ledger,base[0],calls,path["correct"])
                for key in ("profit","risk","sharpe","profit_factor","fees","slippage","trades","without_best","double_fee_net"):
                    if m[key] is None: assert path[key] is None
                    else: assert abs(m[key]-path[key])<1e-9
                all_returns.append(np.diff(eq)/eq[:-1])
                cursor=cash=0
                offset=0.
                for (cut,train,future),choice in zip(blocks,path["choices"],strict=True):
                    assert cut==choice["month"]
                    uid=choice["uid"]
                    db=OUT/f"{label}-{cut}-{seed}.sqlite"
                    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as conn:
                        trials=[json.loads(r[0]) for r in conn.execute(
                            "SELECT result FROM proposals WHERE arm=? ORDER BY id",(arm,))]
                    conn.close()
                    assert len(trials)==len({t["uid"] for t in trials})==BUDGET
                    for t in trials:
                        reasons[t["reason"]]+=1
                        if t["reason"] not in ("symbolic","genetic","program"):
                            assert t["uid"] in pools[cut]
                    best=max((r for r in trials if r["admissible"]),key=lambda x:x["score"],default=None)
                    assert (best["uid"] if best else None)==uid
                    days=ledger[cursor:cursor+len(future)]
                    assert [d["timestamp"] for d in days]==[r["timestamp"] for r in future]
                    if uid:
                        s=Strategy.parse(report["parameters"][uid])
                        assert s.uid()==uid
                        _,reference=all_days[cut].execute(s,len(train))
                        for d,r in zip(days,reference,strict=True):
                            assert d["reason"]==r["reason"]
                            for k in ("entry","exit","pnl","fees","slippage","equity"):
                                assert abs(d[k]-r[k]-(offset if k=="equity" else 0))<1e-8
                    else:
                        cash+=1
                        assert all(d["reason"]=="cash" and d["equity"]==offset+10000. for d in days)
                    offset=days[-1]["equity"]-10000.
                    cursor+=len(days)
                    windows.append(dict(symbol=symbol,side=side,arm=arm,seed=seed,month=cut,
                                        rule=uid or "cash",reason=best["reason"] if best else "cash",
                                        trades=sum(bool(d["exit"]) for d in days),net=sum(d["pnl"] for d in days)/10000))
                assert cursor==len(ledger)==153
                paths.append(dict(symbol=symbol,side=side,arm=arm,seed=seed,cash=cash,
                      **{k:path[k] for k in ("profit","risk","trades","sharpe","profit_factor","fees","slippage",
                           "double_fee_net","without_best","hold_net","spy_long_net","required_net","benchmark_pass")}))
            for arm in ("guided","random"):
                g=[p for p in paths if (p["symbol"],p["side"],p["arm"])==(symbol,side,arm)]
                assert len(g)==5
                def med(key):
                    vals=[p[key] for p in g if p[key] is not None]
                    return float(np.median(vals)) if vals else None
                summary.append(dict(symbol=symbol,side=side,arm=arm,
                    **{k:med(k) for k in ("profit","risk","trades","sharpe","profit_factor","fees","slippage",
                                         "double_fee_net","without_best","hold_net","spy_long_net","required_net")},
                    cash=sum(p["cash"] for p in g),positive=sum(p["profit"]>0 for p in g),
                    beat=sum(p["benchmark_pass"] for p in g),ratios=sum(p["profit_factor"] is not None for p in g)))
            print(label,"verified",flush=True)
    stats=validate(np.column_stack(all_returns),reps=4999,seed=52)
    for i,p in enumerate(paths):
        p.update(by_q=stats["by_q"][i],dsr=stats["dsr"][i])
    assert len(paths)==40 and len(windows)==200 and sum(reasons.values())==6000
    export("runs.csv",paths)
    export("decisions.csv",windows)
    export("screen_counts.csv",counts)
    export("summary.csv",summary)
    stats.update(proposals=reasons,screen_scored=sum(r["screened"] for r in counts),
                 screened_unique=1024000,eligible=sum(r["eligible"] for r in counts),
                 robust=sum(r["robust"] for r in counts))
    (OUT/"audit.json").write_text(json.dumps(stats,allow_nan=False,indent=2))
    print({k:stats[k] for k in ("proposals","screen_scored","eligible","robust","global_white_p","global_spa_p","pbo")})
    print((OUT/"summary.csv").read_text())


if __name__=="__main__":
    audit()
