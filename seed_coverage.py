"""Compare nested search budgets on identical seeds, using training scores only."""
import json
import sqlite3
from collections import Counter, defaultdict
from seed_round import ROOT, BUDGET, SEEDS
from walk_forward import SYMBOLS, write_csv
from research_engine import select


def describe(pick):
    return " ".join(map(str,pick["rule"])) if pick else "cash"


def main():
    rows = []
    seen = defaultdict(set)
    stats = defaultdict(Counter)
    for symbol in SYMBOLS:
        for side in ("long","short"):
            for month in range(7,12):
                cut = f"2021-{month:02}-01"
                for seed in SEEDS:
                    path = ROOT/f"{symbol}-{cut}-{side}-{seed}.sqlite"
                    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True) as db:
                        for arm in ("guided","random"):
                            trials = [json.loads(r[0]) for r in db.execute(
                                "SELECT result FROM trials WHERE arm=? ORDER BY id", (arm,))]
                            assert len(trials)==BUDGET==len({tuple(t["rule"]) for t in trials})
                            first, last = select(trials[:40]), select(trials)
                            a, b = describe(first), describe(last)
                            if a!=b:
                                assert last["id"]>40
                            key = symbol,side,arm
                            seen[key].update(tuple(t["rule"]) for t in trials)
                            stats[key].update(changed=int(a!=b), cash_to_trade=int(a=="cash" and a!=b),
                                              cash=int(b=="cash"), admissible=sum(t["admissible"] for t in trials))
                            rows.append(dict(symbol=symbol,direction=side,arm=arm,fold=cut,seed=seed,
                                first_40=a,full_100=b,selected_id=last["id"] if last else None))
                    db.close()
    write_csv("budget_decisions.csv",rows,ROOT)
    write_csv("coverage.csv",[dict(symbol=k[0],direction=k[1],arm=k[2],
        unique_settings=len(seen[k]),**v) for k,v in stats.items()],ROOT)
    print("Distinct settings",len(set.union(*seen.values())))
    print(sum(stats.values(),Counter()))


if __name__=="__main__":
    main()
