"""Aggregate paired results without treating seeds or proposals as independent samples."""
import csv
import json
import numpy as np
from behavior_audit import DEST
from seed_round_02 import SEEDS, OUT, templates, instantiate, load, SYMBOLS, Panel, folds


def shortlist(groups):
    data = {s: load(s, "1d") for s in SYMBOLS}
    for group in groups:
        symbol, side = group.split("-")
        base = list(templates(symbol, side))
        for cut, train, future in folds(data[symbol]):
            panel = Panel({k: [r for r in v if train[0]["timestamp"] <= r["timestamp"]
                                and r["end_exclusive"] <= future[0]["timestamp"]] for k,v in data.items()})
            pool = json.loads((OUT/f"{group}-{cut}-pool.json").read_text())
            keys = []
            for p in pool:
                s = instantiate(base[p["template"]],p["variant"])
                _, path, _ = next(panel.batches([s], workers=1))
                keys.append(path[:,:2].tobytes())
            yield len(set(keys))


def read(name):
    with (DEST/f"{name}.csv").open() as f:
        return list(csv.DictReader(f))


def report():
    runs, months, proposals = map(read, ("runs", "monthly", "proposals"))
    assert (len(runs), len(months), len(proposals)) == (120, 600, 6000)
    groups = json.loads((DEST/"behaviors.json").read_text())
    lines = []
    def table(headers, rows):
        lines.extend(["| "+" | ".join(headers)+" |", "|"+"---|"*len(headers)])
        for row in rows:
            lines.append("| "+" | ".join(map(str,row))+" |")
        lines.append("")
    counts = [[g, r["joint"]["schedule"]["unique"], r["joint"]["fills"]["unique"]] for g,r in groups.items()]
    table(["Market","Schedules","Fills"], counts+[["Total",sum(r[1] for r in counts),sum(r[2] for r in counts)]])
    sizes = list(shortlist(groups))
    lines.append(f"Within the 20 shortlists, {sum(sizes)} of 5,120 slots had distinct fill paths, ranging from {min(sizes)} to {max(sizes)} per 256.\n")
    correlations = []
    for g in groups:
        for c in groups[g]:
            if c == "joint":
                continue
            for seed in SEEDS:
                for arm in ("guided","random"):
                    subset = [p for p in proposals if p["group"]==g and p["cut"]==c and int(p["seed"])==seed
                              and p["arm"]==arm and p["admissible"]=="True"]
                    if len(subset) >= 3:
                        x,y = [np.array([float(r[k]) for r in subset]) for k in ("score","net")]
                        if x.std() and y.std():
                            correlations.append(np.corrcoef(x,y)[0,1])
    lines.append(f"Median Pearson correlation of admitted scores and next-month returns across {len(correlations)} batches of 30 proposals was {np.median(correlations):.3f}.\n")
    def values(rows, key):
        return np.array([float(r[key]) for r in rows if r[key]])
    def pct(x):
        return f"{100*x:.2f}%"
    summary = []
    for group in groups:
        for arm in ("guided","random","legacy_net","adjusted_net","adjusted_random"):
            rows = [r for r in runs if r["group"]==group and r["arm"]==arm]
            assert len(rows)==5
            profit,sr,dd,trades,pf,exposure = [np.median(values(rows,k)) for k in
                ("profit","sharpe","risk","trades","profit_factor","exposure")]
            summary.append([group,arm,pct(profit),round(sr,2),pct(dd),int(trades),round(pf,2),pct(exposure),
                            int(sum(values(rows,"cash"))),sum(r["beat"]=="True" for r in rows)])
    table(["Market","Arm","Net","Sharpe","Max DD","Trades","PF","Touched","Cash","Pass"],summary)
    attribution = []
    for source in sorted({p["source"] for p in proposals}):
        rows = [p for p in proposals if p["source"]==source and p["batch"]!="1"]
        attribution.append([source,len(rows),pct(np.mean([r["admissible"]=="True" for r in rows])),
                            sum(r["won"]=="True" for r in rows),pct(values(rows,"net").mean())])
    table(["Source","Later picks","Admitted","Selected","Mean next month"],attribution)
    for arm in ("guided","random"):
        samples = [sum(r["eligible"]=="True" for r in proposals if r["group"]==g and r["arm"]==arm
                       and r["cut"]==c and int(r["seed"])==s and int(r["batch"])<=b)
                   for b in (1,2) for g in groups for c in groups[g] if c!="joint" for s in SEEDS]
        lines.append(f"{arm} median eligible samples at each decision {np.median(samples[:100])}, {np.median(samples[100:])}.")
    lines.append("")
    rng = np.random.default_rng(52)
    blocks = [(rng.integers(153,size=(4999,(152+b)//b,1))+np.arange(b)).reshape(4999,-1)[:,:153]%153 for b in (5,10)]
    comparisons = []
    for a,b in (("guided","random"),("legacy_net","random"),("adjusted_net","adjusted_random"),
                ("adjusted_net","legacy_net"),("adjusted_random","random")):
        for group in groups:
            def data(arm):
                daily = np.stack([np.load(DEST/f"{group}-{s}-{arm}.npy") for s in SEEDS])
                rows = [r for r in runs if r["group"]==group and r["arm"]==arm]
                cost = (values(rows,"fees")+values(rows,"slippage")).mean()/10000
                proxy = sum(float(r["passive"])*float(r["exposure"]) for r in months
                            if r["group"]==group and r["arm"]==arm)/5
                return daily, cost, proxy
            x,c,h = data(a)
            y,d,j = data(b)
            diff = (x-y).mean(0)
            intervals = [np.quantile(diff[idx].sum(1),[.025,.975]) for idx in blocks]
            comparisons.append([group,a+" vs "+b,pct(diff.sum()),int(((x-y).sum(1)>1e-10).sum()),
                                pct(c-d),pct(h-j),pct(diff.sum()-h+j),*[" to ".join(map(pct,q)) for q in intervals]])
    table(["Market","Pair","Net gap","Wins","Cost gap","Exposure proxy gap","Residual","5d interval","10d interval"],comparisons)
    (DEST/"tables.md").write_text("\n".join(lines),encoding="utf8")


if __name__ == "__main__":
    report()
