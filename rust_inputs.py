"""Prepare local daily inputs and Python-compatible random streams for Rust."""
from datetime import datetime
import hashlib
from pathlib import Path
import random

from timeframes import load_bars
from neural_supervisor import NeuralNetwork
from research_engine import RULES, check_window
from walk_forward import SYMBOLS

ROOT = Path("market_data/rust_v3/input")


def minute(t):
    return int(datetime.fromisoformat(t).timestamp()) // 60


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    for symbol in SYMBOLS:
        path = Path("market_data/history") / symbol / "in_sample/1d.parquet"
        rows = load_bars(path, start="2020-11-01", until="2021-12-01")
        check_window(rows)
        with (ROOT / f"{symbol}.txt").open("w") as out:
            for r in rows:
                assert r["symbol"] == symbol and r["frame"] == "1d"
                print(minute(r["timestamp"]), minute(r["end_exclusive"]),
                      r["open"], r["high"], r["low"], r["close"],
                      int(r["open_available"] and not r["gap_before"]), file=out)
    for seed in range(47, 52):
        with (ROOT / f"{seed}.txt").open("w") as out:
            for param in NeuralNetwork(seed).params:
                print(*param.ravel().tolist(), file=out)
            for batch in range(10):
                for arm in ("guided", "random"):
                    indices = list(range(len(RULES)-10*batch))
                    random.Random(f"{seed}/{arm}/{batch}").shuffle(indices)
                    print(*indices, file=out)
    with (ROOT / "sha256").open("w") as out:
        for path in sorted(ROOT.glob("*.txt")):
            print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name, file=out)


if __name__ == "__main__":
    main()
