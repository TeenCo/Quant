"""Replay the registered Round 02 training cubes without changing them."""
import hashlib
import json
from itertools import product
from pathlib import Path
import numpy as np
from seed_round_02 import OUT, SYMBOLS, SIDES, TERMS, templates, folds, Panel, load, register
import native_v4

DEST = Path("market_data/pre_seed_03")


def fingerprints(paths):
    fills = np.ascontiguousarray(paths[:, :, :2])
    schedules = np.packbits((fills != 0).reshape(len(paths), -1), axis=1)
    prices = np.array([hashlib.blake2b(row, digest_size=16).digest() for row in fills], dtype="V16")
    return schedules, prices.view('u1').reshape(len(paths), 16)


def distinct(matrix):
    rows = np.ascontiguousarray(matrix).view(f'V{matrix.shape[1]}').ravel()
    counts = np.unique(rows, return_counts=True)[1]
    return dict(unique=len(counts), largest=int(counts.max()), singletons=int(sum(counts == 1)))


def main():
    register()
    DEST.mkdir(exist_ok=True)
    data = {s: load(s, "1d") for s in SYMBOLS}
    results = {}
    for symbol, side in product(SYMBOLS, SIDES):
        label = f"{symbol}-{side}"
        terms = np.empty((len(TERMS), 8))
        terms[:, :3] = [1 if side == "long" else -1, .01, .001]
        terms[:, 5] = 0
        terms[:, [3, 4, 6, 7]] = TERMS
        schedules, fills = [], []
        results[label] = {}
        for cut, train, future in folds(data[symbol]):
            start, end = train[0]["timestamp"], future[0]["timestamp"]
            panel = Panel({k: [r for r in v if start <= r["timestamp"] and r["end_exclusive"] <= end]
                           for k, v in data.items()})
            cube = np.load(OUT / f"{label}-{cut}.npy", mmap_mode="r")
            pairs = []
            for i, spec in enumerate(templates(symbol, side)):
                bars, decisions, _ = panel._inputs([spec], 50, None)
                paths = native_v4.execute(bars, decisions, terms)
                np.testing.assert_allclose(paths[:, :, 2].sum(axis=1), cube[i, :, 0]*10000, atol=1e-7, rtol=0)
                np.testing.assert_array_equal((paths[:, :, 0] != 0).sum(axis=1), cube[i, :, 3])
                pairs.append(fingerprints(paths))
            sch, px = [np.vstack(x) for x in zip(*pairs)]
            schedules.append(sch)
            fills.append(px)
            results[label][str(cut)] = dict(schedule=distinct(sch), fills=distinct(px))
            print(label, cut, results[label][str(cut)], flush=True)
        results[label]["joint"] = dict(schedule=distinct(np.hstack(schedules)), fills=distinct(np.hstack(fills)),
                                       cash=int((~np.hstack(schedules).any(axis=1)).sum()))
        (DEST / "behaviors.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
