"""Round 02 attribution and paired fixed-pool ablation. Never registers a new round."""
import csv
import json
import sqlite3
from collections import defaultdict
from contextlib import closing
from itertools import product
import numpy as np
from behavior_audit import DEST
from seed_round_02 import (OUT, SYMBOLS, SIDES, SEEDS, templates, instantiate, register,
                           folds, Panel, load, Strategy)
from exposure_search import TrainingPool, occupancy
from parameter_engine import summarize
from parameter_search import OBJECTIVES
from research_engine import select
from benchmark_gate import hold, verify


def save(name, rows):
    with (DEST / (name+".csv")).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def source(row):
    if row["arm"] == "random":
        return "control"
    return "neural" if row["reason"] in OBJECTIVES else row["reason"]


def main():
    register()
    DEST.mkdir(exist_ok=True)
    data = {s: load(s, "1d") for s in SYMBOLS}
    with (OUT/"runs.csv").open() as f:
        saved = {(r["symbol"], r["side"], int(r["seed"]), r["arm"]): r for r in csv.DictReader(f)}
    runs, monthly, proposals, trials = [], [], [], []
    for symbol, side in product(SYMBOLS, SIDES):
        label = f"{symbol}-{side}"
        base = list(templates(symbol, side))
        paths = defaultdict(list)
        cash = defaultdict(int)
        for cut, train, future in folds(data[symbol]):
            start, end = train[0]["timestamp"], future[-1]["end_exclusive"]
            window = Panel({k: [r for r in v if start <= r["timestamp"] and r["end_exclusive"] <= end]
                            for k, v in data.items()})
            pool = json.loads((OUT/f"{label}-{cut}-pool.json").read_text())
            specs = {p["uid"]: instantiate(base[p["template"]], p["variant"]) for p in pool}
            assert all(u == s.uid() for u, s in specs.items())
            engine = TrainingPool(window, specs.values(), future[0]["timestamp"])
            passive = hold(future[0]["open"], future[-1]["close"], side, .01, .001)
            cache = {}

            def forward(uid):
                if uid not in cache:
                    cache[uid] = window.execute(specs[uid], first=len(train)) if uid else (
                        dict(profit=0., trades=0), [dict(timestamp=b["timestamp"], entry=0., exit=0.,
                        pnl=0., equity=10000., fees=0., slippage=0.) for b in future])
                return cache[uid]

            for seed in SEEDS:
                info = dict(group=label, cut=cut, seed=seed)
                db = OUT / f"{label}-{cut}-{seed}.sqlite"
                with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True)) as conn:
                    old = defaultdict(list)
                    for payload, in conn.execute("SELECT result FROM proposals ORDER BY arm,id"):
                        row = json.loads(payload)
                        old[row["arm"]].append(row)
                        uid = row["uid"]
                        if uid not in specs:
                            spec = conn.execute("SELECT params FROM evaluations WHERE uid=?", (uid,)).fetchone()
                            specs[uid] = Strategy.parse(json.loads(spec[0]))
                            assert specs[uid].uid() == uid
                chosen = {}
                for arm, rows in old.items():
                    assert len(rows) == 30
                    winner = select(rows)
                    chosen[arm] = winner
                    for row in rows:
                        r, _ = forward(row["uid"])
                        proposals.append(dict(**info, arm=arm, batch=(row["id"]-1)//10+1, source=source(row),
                            reason=row["reason"], uid=row["uid"], eligible=row["eligible"], score=row["score"],
                            admissible=row["admissible"], won=row == winner, net=r["profit"], trades=r["trades"]))
                for adjusted, guided in product((False, True), repeat=2):
                    name = ("adjusted" if adjusted else "legacy") + ("_net" if guided else "_random")
                    result = engine.search(seed, guided=guided, adjusted=adjusted)
                    rows = result["trials"]
                    n = 10 if guided else 30
                    assert [r["uid"] for r in rows[:n]] == [r["uid"] for r in old["random"][:n]]
                    chosen[name] = result["selected"]
                    for i, row in enumerate(rows):
                        trials.append(dict(**info, arm=name, id=i+1, uid=row["uid"], reason=row["reason"],
                            score=row["score"], eligible=row["eligible"], admissible=row["admissible"],
                            profit=row["profit"], exposure=engine.cache[row["uid"]][1], passive=engine.passive))
                assert chosen["legacy_random"]["uid"] == chosen["random"]["uid"]
                for arm, winner in chosen.items():
                    uid = winner["uid"] if winner else None
                    r, ledger = forward(uid)
                    key = seed, arm
                    path = paths[key]
                    offset = path[-1]["equity"]-10000 if path else 0.
                    path.extend(dict(d, equity=d["equity"]+offset) for d in ledger)
                    cash[key] += int(uid is None)
                    monthly.append(dict(**info, arm=arm, uid=uid, reason=winner["reason"] if winner else "cash",
                        net=r["profit"], exposure=occupancy(ledger), passive=passive, trades=r["trades"],
                        train_score=winner["score"] if winner else None))
            print(label, cut, flush=True)
        for (seed, arm), path in paths.items():
            ref = saved[symbol, side, seed, "random"]
            calls = sum(bool(d["entry"]) for d in path)
            r = summarize(path, base[0], calls, 0)
            if arm in ("guided", "random"):
                check = saved[symbol, side, seed, arm]
                for k in ("profit", "sharpe", "risk", "trades", "profit_factor", "fees", "slippage"):
                    np.testing.assert_allclose(r[k], float(check[k]), atol=1e-10)
            runs.append(dict(group=label, seed=seed, arm=arm, exposure=occupancy(path), cash=cash[seed,arm],
                             beat=calls > 0 and r["profit"] > float(ref["required_net"]),
                             **{k:r[k] for k in ("profit","sharpe","risk","trades","profit_factor","fees","slippage")}))
            np.save(DEST/f"{label}-{seed}-{arm}.npy", np.diff([10000.,*[d["equity"] for d in path]])/10000.)
    for name, rows in zip(("runs","monthly","proposals","trials"), (runs,monthly,proposals,trials)):
        save(name, rows)


if __name__ == "__main__":
    main()
