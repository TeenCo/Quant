"""Training-only search over V4 specifications. Explicitly invoked, never auto-starts."""
from dataclasses import asdict,replace
import hashlib
import json
import random
import sqlite3

import numpy as np
from native_v4 import NativeNetwork as NeuralNetwork
from parameter_engine import Panel,seconds
from research_engine import assess,select,TICKS,FEE_RATES

OBJECTIVES=("profit","risk","consistency","accuracy")


def vector(spec):
    """Stable signed feature hashing for categorical and numeric rule components."""
    x=np.zeros(96)
    def visit(path,value):
        if isinstance(value,dict):
            for k,v in value.items():
                visit(path+"."+k,v)
        elif isinstance(value,(tuple,list)):
            for i,v in enumerate(value):
                visit(path+str(i),v)
        else:
            amount=1.
            if isinstance(value,(int,float)) and not isinstance(value,bool):
                amount=np.sign(value)*np.log1p(abs(value))/5
            else:
                path+="="+str(value)
            h=int.from_bytes(hashlib.blake2b(path.encode(),digest_size=8).digest(),"little")
            x[h%len(x)]+=amount if h%2 else -amount
    visit("",asdict(spec))
    return x


def adjacent(s):
    for i,c in enumerate(s.entry):
        for delta in (-1,1):
            if c.lookback+delta<2 or (c.signal=="ma" and c.lookback+delta<=c.fast):
                continue
            yield replace(s,entry=s.entry[:i]+(replace(c,lookback=c.lookback+delta),)+s.entry[i+1:])
    for d in (-1,1):
        if s.holding+d>0:
            yield replace(s,holding=s.holding+d)


def boards(rows):
    valid=[r for r in rows if r["eligible"]]
    return {k:[r["uid"] for r in sorted(valid,key=lambda r:r[k],reverse=k!="risk")] for k in OBJECTIVES}


def training_search(panel,specs,cut,db_path,budget,seed=42,first=50,adaptive=False,reps=499):
    """Rebuild adaptive state deterministically from the cached training trials."""
    specs={s.uid():s for s in specs}
    if not 1<=budget<=len(specs):
        raise ValueError("Budget exceeds distinct candidates")
    if len({(s.symbol,s.frame,s.direction) for s in specs.values()})!=1:
        raise ValueError("Use separate searches per instrument, direction and timeframe")
    end=seconds(cut)
    train=Panel({k:[b for b in rows if seconds(b["end_exclusive"])<=end]
                 for k,rows in panel.markets.items()},
                {k:[r for r in v if r[0]<=end] for k,v in panel.external.items()})
    from adaptive_discovery import Discovery
    from selection_tests import validate
    initial=list(specs)
    vectors_initial=set(initial)
    discovery=Discovery(train,vector,seed) if adaptive else None
    digest=hashlib.sha256()
    for piece in json.JSONEncoder(sort_keys=True,allow_nan=False).iterencode(
            ["native-v5",adaptive,list(specs),cut,first,seed,TICKS,FEE_RATES,train.markets,train.external]):
        digest.update(piece.encode())
    fingerprint=digest.hexdigest()
    model=NeuralNetwork(seed,encoder=lambda u:np.array([vectors[k] for k in u]),
                        width=96,metrics=OBJECTIVES)
    vectors={k:vector(s) for k,s in specs.items()}
    db=sqlite3.connect(db_path)
    try:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=NORMAL")
        db.execute("CREATE TABLE IF NOT EXISTS config (digest TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS evaluations (uid TEXT PRIMARY KEY,params TEXT,result TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS returns (uid TEXT PRIMARY KEY, series BLOB)")
        db.execute("CREATE TABLE IF NOT EXISTS proposals (arm TEXT,id INTEGER,reason TEXT,result TEXT,PRIMARY KEY(arm,id))")
        if not db.execute("SELECT COUNT(*) FROM config").fetchone()[0]:
            db.execute("INSERT INTO config VALUES (?)",(fingerprint,))
            db.commit()
        if db.execute("SELECT digest FROM config").fetchone()[0]!=fingerprint:
            raise ValueError("Checkpoint does not match training panel or configuration")
        if (db.execute("SELECT MAX(id) FROM proposals").fetchone()[0] or 0)>budget:
            raise ValueError("Budget below saved experiment")
        def evaluate(s):
            uid=s.uid()
            saved=db.execute("SELECT result FROM evaluations WHERE uid=?",(uid,)).fetchone()
            if saved:
                return json.loads(saved[0])
            r,ledger=train.execute(s,first)
            # End-of-UTC-day equity changes keep intraday inference bounded.
            ends={}
            for day in ledger:
                ends[day["timestamp"][:10]]=day["equity"]
            eq=np.array([10000.,*ends.values()])
            returns=np.diff(eq)/eq[:-1]
            db.execute("INSERT INTO returns VALUES (?,?)",(uid,returns.astype("<f8").tobytes()))
            db.execute("INSERT INTO evaluations VALUES (?,?,?)",
                       (uid,json.dumps(asdict(s)),json.dumps(r,allow_nan=False)))
            return r
        arms={"guided":[],"random":[]}
        history=[]
        for offset in range(0,budget,10):
            for arm,rows in arms.items():
                seen={r["uid"] for r in rows}
                pool=[uid for uid in initial if uid not in seen]
                random.Random(f"{seed}/{arm}/{offset//10}").shuffle(pool)
                picks=[]
                if arm=="guided" and sum(r["eligible"] for r in rows)>=2:
                    if discovery:
                        for spec,why in discovery.propose(rows,specs,pool):
                            uid=spec.uid()
                            specs[uid]=spec
                            vectors[uid]=vector(spec)
                            picks.append((uid,why))
                            seen.add(uid)
                    predictions=model.predict(pool)
                    per_metric=1 if len(picks)==4 else 2
                    for i,k in enumerate(OBJECTIVES):
                        top=[pool[j] for j in np.argsort(-predictions[:,i]) if pool[j] not in seen][:min(per_metric,8-len(picks))]
                        picks.extend((u,k) for u in top)
                        seen.update(top)
                picks.extend((u,"random") for u in pool if u not in seen)
                for uid,reason in picks[:min(10,budget-offset)]:
                    s=specs[uid]
                    r=assess(evaluate(s),[evaluate(v) for v in adjacent(s)],10000.)
                    r.update(reason=reason,arm=arm,id=len(rows)+1)
                    payload=json.dumps(r,allow_nan=False)
                    db.execute("INSERT OR IGNORE INTO proposals VALUES (?,?,?,?)",(arm,r["id"],reason,payload))
                    if db.execute("SELECT result FROM proposals WHERE arm=? AND id=?",(arm,r["id"])).fetchone()[0]!=payload:
                        raise ValueError("Proposal sequence changed")
                    rows.append(r)
                db.commit()
            if len(arms["guided"])%10==0:
                history.append(model.fit(arms["guided"]))
        series=list(db.execute("SELECT uid,series FROM returns ORDER BY uid"))
        matrix=np.column_stack([np.frombuffer(blob,dtype="<f8") for _,blob in series])
        if len(matrix)>=16:
            stats=validate(matrix,reps=reps,seed=seed)
            stats["uids"]=[u for u,_ in series]
        else:
            stats={"unavailable":"fewer than 16 daily observations"}
        diagnostics=dict(skipped_similar_or_invalid=discovery.skipped if discovery else 0,
                         proposed=sum(map(len,arms.values())),unique_evaluations=len(series))
        return dict(training=history,diagnostics=diagnostics,statistics=stats,
                    generated={k:asdict(s) for k,s in specs.items() if k not in vectors_initial},
                    leaderboards={k:boards(v) for k,v in arms.items()},
                    selected={k:select(v) for k,v in arms.items()},trials=arms)
    finally:
        db.close()



def research_targets(r, *, min_sharpe=1.5,min_pf=1.3,max_drawdown=.20,min_trades=200,
                     max_adjusted_p=.05,adjusted_p=None,stable=None,survivorship_checked=None):
    """Report unknown controls explicitly. These flags never train the network."""
    flags=dict(sharpe=r["sharpe"] is not None and r["sharpe"]>=min_sharpe,
               pf=r["profit_factor"] is not None and r["profit_factor"]>=min_pf,
               drawdown=r["risk"]<=max_drawdown,trades=r["trades"]>=min_trades,
               expectancy=r["expectancy"] is not None and r["expectancy"]>0,
               stress=r["double_fee_net"]>0,stable=stable,survivorship=survivorship_checked,
               multiplicity=None if adjusted_p is None else 0<=adjusted_p<=max_adjusted_p)
    return {**flags,"all_pass":all(flags.values())}


def walk_forward(panel,specs,folder,budget,seeds,targets=None,adaptive=False,reps=499,fold_pools=None):
    """Five chronological folds. A separate DB per market/side/seed/fold preserves the evidence."""
    from pathlib import Path
    from benchmark_gate import hold,spy_sessions,verify
    from parameter_engine import summarize
    from walk_forward import folds
    specs={s.uid():s for s in specs}
    seeds=list(seeds)
    if len(set(seeds))!=5 or len(seeds)!=5 or not specs:
        raise ValueError("Five distinct seeds and a nonempty candidate set required")
    base=next(iter(specs.values()))
    if base.frame=="1w":
        raise ValueError("Weekly histories lack the required training sample")
    registered=dict(specs)
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    bars=panel.markets[base.symbol]
    months=list(folds(bars))
    if fold_pools is not None:
        if set(fold_pools)!={cut for cut,_,_ in months}:
            raise ValueError("Missing or unexpected monthly shortlist")
        for pool in fold_pools.values():
            if not set(pool)<=registered.keys() or len(set(pool))<budget:
                raise ValueError("Invalid training shortlist")
    forward=[r for _,_,rows in months for r in rows]
    begin,finish=forward[0],forward[-1]
    spy=[r for r in spy_sessions() if r[0]>=begin["timestamp"] and
         r[0][:10]+"T21:00:00+00:00"<=finish["end_exclusive"]]
    if not begin.get("open_available",True) or not spy:
        raise ValueError("Missing benchmark opening or SPY data")
    if base.frame=="1d" and base.symbol=="AAPL" and [r[0] for r in spy]!=[r["timestamp"] for r in forward]:
        raise ValueError("SPY and AAPL calendars disagree")
    passive_open=begin["ask"][0] if "ask" in begin and base.direction=="long" else begin["open"]
    passive_close=finish["ask"][3] if "ask" in finish and base.direction=="short" else finish["close"]
    passive=hold(passive_open,passive_close,base.direction,TICKS[base.symbol],FEE_RATES[base.symbol])
    long,short=[hold(spy[0][1],spy[-1][2],d,.01,FEE_RATES["AAPL"]) for d in ("long","short")]
    paths=[]
    paired=[]
    for seed in seeds:
        ledgers={k:[] for k in ("guided","random")}
        choices={k:[] for k in ledgers}
        correct=dict.fromkeys(ledgers,0)
        for cut,train,future in months:
            start=train[0]["timestamp"]
            stop=future[-1]["end_exclusive"]
            window=Panel({k:[r for r in data if start<=r["timestamp"] and r["end_exclusive"]<=stop]
                          for k,data in panel.markets.items()},panel.external)
            pool=registered.values() if fold_pools is None else [registered[u] for u in fold_pools[cut]]
            result=training_search(window,pool,future[0]["timestamp"],
                                   folder/f"{base.symbol}-{base.direction}-{cut}-{seed}.sqlite",budget,seed,adaptive=adaptive,reps=reps)
            from parameter_engine import Strategy
            specs.update({u:Strategy.parse(v) for u,v in result["generated"].items()})
            (folder/f"{base.symbol}-{base.direction}-{cut}-{seed}-selection.json").write_text(
                json.dumps(dict(statistics=result["statistics"],diagnostics=result["diagnostics"]),allow_nan=False))
            for arm,chosen in result["selected"].items():
                ledger=ledgers[arm]
                offset=ledger[-1]["equity"]-10000 if ledger else 0.
                if chosen is None:
                    days=[dict(timestamp=b["timestamp"],entry=0.,exit=0.,pnl=0.,equity=10000.,
                               fees=0.,slippage=0.,reason="cash",forecast=None) for b in future]
                else:
                    summary,days=window.execute(specs[chosen["uid"]],first=len(train))
                    correct[arm]+=summary["correct"]
                assert [d["timestamp"] for d in days]==[r["timestamp"] for r in future]
                choices[arm].append(dict(month=cut,uid=chosen["uid"] if chosen else None,
                                         leaderboards=result["leaderboards"][arm]))
                ledger.extend(dict(d,equity=d["equity"]+offset) for d in days)
        for arm,ledger in ledgers.items():
            calls=sum(bool(d["entry"]) for d in ledger)
            r=summarize(ledger,base,calls,correct[arm])
            for k in ("uid","rule"):
                del r[k]
            ends={}
            for d in ledger:
                ends[d["timestamp"][:10]]=d["equity"]
            equity=np.array([10000.,*ends.values()])
            daily=np.diff(equity)/equity[:-1]
            paired.append(daily)
            if base.frame!="1d":
                r["sharpe"]=float(daily.mean()/daily.std(ddof=1)*np.sqrt(365 if base.symbol.endswith("USDT") else 252)) if daily.std(ddof=1)>0 else None
            gate=verify(r["profit"],calls,passive,long,short,base.direction)
            paths.append(dict(seed=seed,arm=arm,choices=choices[arm],**r,**gate,
                              targets=research_targets(r,**(targets or {}))))
            (folder/f"{base.symbol}-{base.direction}-{seed}-{arm}.json").write_text(json.dumps(ledger,allow_nan=False))
    from selection_tests import validate
    inference=validate(np.column_stack(paired),reps=reps)
    for i,path in enumerate(paths):
        path["conditional_by_q"]=inference["by_q"][i]
        path["conditional_dsr"]=inference["dsr"][i]
    result=dict(paths=paths,conditional_inference=inference,benchmark_pass={arm:sum(p["benchmark_pass"] for p in paths
                if p["arm"]==arm)>=3 for arm in ledgers},parameters={k:asdict(s) for k,s in specs.items()})
    (folder/f"{base.symbol}-{base.direction}-report.json").write_text(json.dumps(result,allow_nan=False))
    return result
