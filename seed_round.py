"""Five new seeds, 100 proposals per arm. Preserve the original V3 run."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os

from walk_forward import SYMBOLS, run_symbol, write_csv

ROOT = Path("market_data/seed_round_01")
BUDGET = 100
SEEDS = range(47,52)


def search(symbol):
    return run_symbol(symbol, ROOT, BUDGET, SEEDS)


def main():
    ROOT.mkdir(exist_ok=True)
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    decisions, ledger = [], []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for choices, days in pool.map(search, SYMBOLS):
            decisions.extend(choices)
            ledger.extend(days)
    assert {r["seed"] for r in decisions} == set(SEEDS)
    write_csv("folds.csv", decisions, ROOT)
    write_csv("daily.csv", ledger, ROOT)
    from audit_walk import audit
    audit(ROOT, BUDGET)


if __name__ == "__main__":
    main()
