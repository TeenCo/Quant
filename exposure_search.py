"""Paired, fixed-shortlist Rust supervisor and random control. Training data only."""
import random
import numpy as np
from benchmark_gate import hold
from parameter_search import OBJECTIVES, vector, adjacent
from native_v4 import NativeNetwork
from parameter_engine import Panel, seconds
from research_engine import assess, select, TICKS, FEE_RATES


def occupancy(ledger):
    """Fraction of bars touched, counting a same-bar round trip once."""
    active = False
    count = 0
    for bar in ledger:
        if bar["entry"]:
            if active:
                raise ValueError("Overlapping trades")
            active = True
        count += int(active)
        if bar["exit"]:
            if not active:
                raise ValueError("Unmatched exit")
            active = False
    if active or not ledger:
        raise ValueError("Incomplete ledger")
    return count / len(ledger)


def adjust(row, exposure, passive):
    # Cash is the floor. A falling same-side benchmark cannot excuse a loss.
    excess = row["profit"] - exposure * max(0., passive)
    failures = list(row["rejected"])
    if excess <= 0:
        failures.append("exposure_hurdle")
    return dict(row, exposure=exposure, passive=passive, excess=excess,
                legacy_score=row["score"], score=excess,
                rejected=failures, admissible=not failures)


class TrainingPool:
    """Lazy evaluation cache shared across seeds, with no access to future bars."""
    def __init__(self, panel, specs, cut, first=50):
        end = seconds(cut)
        self.panel = Panel({k: [r for r in v if seconds(r["end_exclusive"]) <= end]
                            for k, v in panel.markets.items()},
                           {k: [r for r in v if r[0] <= end] for k, v in panel.external.items()})
        self.specs = {s.uid(): s for s in specs}
        if len({(s.symbol, s.frame, s.direction) for s in self.specs.values()}) != 1:
            raise ValueError("Expected one instrument, direction and timeframe")
        s = next(iter(self.specs.values()))
        bars = self.panel.markets[s.symbol][first:]
        if first < 1 or not bars or not bars[0].get("open_available", True):
            raise ValueError("Invalid benchmark window")
        opening = bars[0].get("ask", [bars[0]["open"]])[0] if s.direction == "long" else bars[0]["open"]
        closing = bars[-1]["ask"][3] if s.direction == "short" and "ask" in bars[-1] else bars[-1]["close"]
        self.passive = hold(opening, closing, s.direction, TICKS[s.symbol], FEE_RATES[s.symbol])
        self.first = first
        self.cache = {}
        self.rows = {}
        self.vectors = {u: vector(s) for u, s in self.specs.items()}

    def evaluate(self, spec):
        uid = spec.uid()
        if uid not in self.cache:
            row, ledger = self.panel.execute(spec, self.first)
            self.cache[uid] = row, occupancy(ledger)
        return self.cache[uid]

    def trial(self, uid, adjusted=True):
        if uid not in self.rows:
            spec = self.specs[uid]
            row, exposure = self.evaluate(spec)
            base = assess(row, [self.evaluate(n)[0] for n in adjacent(spec)], 10000.)
            self.rows[uid] = base, adjust(base, exposure, self.passive)
        return self.rows[uid][int(adjusted)].copy()

    def search(self, seed, budget=30, guided=True, adjusted=True):
        """Same shuffled pool per batch in each arm. Only observed rows train the network."""
        if not 1 <= budget <= len(self.specs):
            raise ValueError("Invalid budget")
        metrics = ("excess", *OBJECTIVES[1:]) if adjusted else OBJECTIVES
        model = NativeNetwork(seed, encoder=lambda ids: np.array([self.vectors[u] for u in ids]),
                              width=96, metrics=metrics)
        trials, history, seen = [], [], set()
        for offset in range(0, budget, 10):
            pool = [u for u in self.specs if u not in seen]
            random.Random(f"{seed}/random/{offset//10}").shuffle(pool)
            picks = []
            if guided and sum(r["eligible"] for r in trials) >= 2:
                history.append(model.fit(trials))
                predictions = model.predict(pool)
                quota = min(8, budget-offset)
                for i, metric in enumerate(metrics):
                    for j in np.argsort(-predictions[:, i], kind="stable"):
                        if pool[j] not in seen:
                            picks.append((pool[j], metric))
                            seen.add(pool[j])
                            if len(picks) >= min(quota, 2*(i+1)):
                                break
                    if len(picks) >= quota:
                        break
            picks.extend((u, "random") for u in pool if u not in seen)
            for uid, reason in picks[:min(10, budget-offset)]:
                trials.append(dict(self.trial(uid, adjusted), reason=reason))
                seen.add(uid)
        return dict(selected=select(trials), trials=trials, training=history)
