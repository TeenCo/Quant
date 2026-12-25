"""Compare Rust output to the archived V3 seed round without retraining."""
from collections import Counter
import csv
from datetime import datetime
import hashlib
import json
from math import isclose, isnan
from pathlib import Path
import sqlite3
import sys
from functools import lru_cache
from datetime import timezone
from research_engine import Market, RULES, assess, backtest, neighbors
from walk_forward import folds
import numpy as np

BASE = Path("market_data/rust_v3")
REF = Path("market_data/seed_round_01")
SYMBOLS = ("BTCUSDT","ETHUSDT","EURUSD","AAPL")


def read(path):
    with path.open(newline="") as file:
        yield from csv.DictReader(file)


def key(r):
    return r["symbol"], r["direction"], r["seed"], r["arm"]


def markets(symbol):
    rows = []
    def stamp(t):
        return datetime.fromtimestamp(int(t)*60, timezone.utc).isoformat()
    for line in (BASE/"input"/f"{symbol}.txt").read_text().splitlines():
        t,end,o,h,l,c,ok = line.split()
        rows.append(dict(timestamp=stamp(t),end_exclusive=stamp(end),symbol=symbol,
                         open=float(o),high=float(h),low=float(l),close=float(c),open_available=bool(int(ok))))
    return {cut:Market(train) for cut,train,_ in folds(rows)}


def verify_sweep(root):
    n = 0
    tests = 0
    for symbol in SYMBOLS:
        blocks = markets(symbol)
        report = list(read(root/f"{symbol}_sweep.csv"))
        assert len(report)==3960
        n += sum(int(r["evaluations"]) for r in report)
        for r in read(root/f"{symbol}_samples.csv"):
            m = blocks[f"2021-{int(r['month']):02}-01"]
            side = int(r["side"])
            a,b = (m.signals(RULES[int(r[k])]) for k in ("ma_id","breakout_id"))
            class Pair:
                def signals(self, rule):
                    return np.where((a==side)&(b==side),side,0)
                def __getattr__(self,name):
                    return getattr(m,name)
            ref=backtest(Pair(),("pair",))
            for name,key in (("trades","trades"),("pnl","profit"),("fees","fees"),("slippage","slippage"),
                             ("drawdown","risk"),("sharpe","sharpe"),("pf","profit_factor")):
                value=ref[key]
                if key=="profit":
                    value*=10000
                assert (isnan(float(r[name])) if value is None else
                        isclose(float(r[name]),value,abs_tol=1e-9,rel_tol=1e-10)), (symbol,r,key,value)
            tests+=1
    assert n==6621120 and tests==800
    print(n,"evaluations,",tests,"sampled combinations verified")


def check(root):
    counts = Counter()
    errors = Counter()
    examples = []
    changed = Counter()
    def compare(field, actual, expected):
        if isinstance(expected, str):
            ok = actual == expected
        else:
            a = float(actual)
            ok = (isnan(a) and isnan(expected)) or isclose(a, expected, abs_tol=1e-9, rel_tol=1e-10)
        if not ok:
            errors[field] += 1
            if len(examples)<8:
                examples.append([field,actual,expected])
    for line in (BASE/"input/sha256").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((BASE/"input"/name).read_bytes()).hexdigest()==digest
    for symbol in SYMBOLS:
        blocks=markets(symbol)
        @lru_cache(None)
        def raw(cut,direction,rule):
            return backtest(blocks[cut],rule,direction=direction)
        @lru_cache(None)
        def scored(cut,direction,rule):
            return assess(raw(cut,direction,rule),[raw(cut,direction,n) for n in neighbors(rule)],10000)
        ref = {}
        for file in REF.glob(f"{symbol}-*.sqlite"):
            _,y,m,d,direction,seed = file.stem.split("-")
            with sqlite3.connect(file.resolve().as_uri()+"?mode=ro",uri=True) as db:
                for arm,i,result in db.execute("SELECT arm,id,result FROM trials"):
                    ref[direction,seed,arm,f"{y}-{m}-{d}",str(i)] = json.loads(result)
            db.close()
        for row in read(root/f"{symbol}_trials.csv"):
            r = ref.pop(tuple(row[k] for k in ("direction","seed","arm","fold","id")))
            if row["rule"]!=" ".join(map(str,r["rule"])):
                changed["/".join([symbol,row["fold"],row["direction"],row["seed"],row["arm"]])]+=1
            kind,a,b=row["rule"].split()
            r=scored(row["fold"],row["direction"],(kind,int(a),int(b)))
            for k in ("profit","trades","score"):
                compare(k,row[k],r[k])
            for k in ("eligible","admissible"):
                compare(k,row[k],str(r[k]).lower())
            counts["trials"] += 1
        assert not ref
    for tag,source,metrics in (
        ("folds","folds","profit trades fees slippage"),
        ("daily","equity","side entry exit units gross fees slippage net continuous_equity"),
        ("runs","runs","net sharpe drawdown trades profit_factor fees slippage cash_months double_fee_net without_best")):
        ref = {}
        for r in read(REF/f"{source}.csv"):
            idx = key(r)+(r.get("fold"),)
            if tag=="daily":
                idx += (int(datetime.fromisoformat(r["timestamp"]).timestamp())//60,)
            assert idx not in ref
            ref[idx] = r
        for symbol in SYMBOLS:
            for row in read(root/f"{symbol}_{tag}.csv"):
                row["symbol"] = symbol
                idx = key(row)+(row.get("fold"),)
                if tag=="daily":
                    idx += (int(row["minute"]),)
                r = ref.pop(idx)
                if tag=="folds":
                    compare("decision",row["rule"],r["rule"])
                for k in metrics.split():
                    compare(tag+"."+k,row[k],float(r[k] or ("0" if k in ("entry","exit") else "nan")))
                counts[tag]+=1
        assert not ref
    assert counts["trials"]==40000 and counts["folds"]==400 and counts["runs"]==80
    result=json.dumps(dict(rows=counts,proposal_differences=changed,metric_and_decision_mismatches=errors,examples=examples),indent=2)
    print(result)
    (root/"parity.json").write_text(result)
    if errors or (changed and "--strict" in sys.argv):
        raise SystemExit(1)


if __name__=="__main__":
    if sys.argv[1:2]==["sweep"]:
        verify_sweep(Path(sys.argv[2]))
    else:
        check(Path(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1]!="--strict" else BASE/"replay")
