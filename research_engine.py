"""Development-only strategy search. See ENGINE.md for units and assumptions."""
import argparse
import hashlib
import json
import random
import sqlite3
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from neural_supervisor import METRICS, NeuralNetwork
from timeframes import TrainingBars

RULES = [("ma", f, s) for f in range(2, 13) for s in range(15, 51)]
RULES += [("breakout", n, bp) for n in range(3, 41) for bp in range(0, 51, 5)]
BATCH = 10
WARMUP = 50
PERIOD = 20


TICKS = {"BTCUSDT": .01, "ETHUSDT": .01, "AAPL": .01, "EURUSD": .00001, "MOCK": .01}
# Illustrative per-fill costs, not verified historical account commissions.
FEE_RATES = {"BTCUSDT": .001, "ETHUSDT": .001, "EURUSD": .000035,
             "AAPL": .0001, "MOCK": .001}
START = datetime(2020, 11, 1, tzinfo=timezone.utc)
STOP = datetime(2021, 12, 1, tzinfo=timezone.utc)


def check_window(rows):
    symbols = {r.get("symbol") for r in rows}
    if len(symbols) != 1 or not symbols <= TICKS.keys():
        raise ValueError("A single supported symbol is required for tick slippage")
    def utc(value):
        t = datetime.fromisoformat(value)
        return t.astimezone(timezone.utc) if t.tzinfo else t.replace(tzinfo=timezone.utc)

    previous = None
    for row in rows:
        t = utc(row["timestamp"])
        end = utc(row["end_exclusive"]) if "end_exclusive" in row else t
        if not START <= t < STOP or not t <= end <= STOP or (previous and previous >= t):
            raise ValueError("Need ordered bars within November 2020 through November 2021 UTC")
        previous = t


def generate_mock_candles(n=390, start_price=100., seed=42):
    rng = np.random.default_rng(seed)
    price = start_price
    rows = []
    for i in range(n):
        opening = price * np.exp(rng.normal(0, .003))
        price = opening * np.exp(rng.normal(0, .012))
        rows.append(dict(timestamp=(START.date() + timedelta(days=i)).isoformat(), symbol="MOCK",
                         open=float(opening), close=float(price),
                         high=float(max(opening, price) * (1 + rng.uniform(0, .005))),
                         low=float(min(opening, price) * (1 - rng.uniform(0, .005)))))
    return rows


class Market:
    def __init__(self, rows):
        check_window(rows)
        self.symbol = rows[0]["symbol"]
        self.tick = TICKS[self.symbol]
        self.frame = rows[0].get("frame", "1d")
        self.open, self.high, self.low, self.close = np.array(
            [[r[k] for k in ("open", "high", "low", "close")] for r in rows], float
        ).T
        self.windows = {}
        self.tradable = np.array([r.get("open_available",True) and not r.get("gap_before",False)
                                  for r in rows])

    def indicator(self, field, n):
        key = field, n
        if key not in self.windows:
            windows = np.lib.stride_tricks.sliding_window_view(getattr(self, field), n)
            reduce = {"high": np.max, "low": np.min, "close": np.mean}[field]
            self.windows[key] = np.pad(reduce(windows, axis=1), (n-1, 0),
                                       constant_values=np.nan)
        return self.windows[key]

    def signals(self, rule):
        kind, a, b = rule
        # Signal at t-1 for each execution day t, with common warmup.
        if kind == "ma":
            return np.sign(self.indicator("close", a) - self.indicator("close", b))[WARMUP-1:-1]
        if kind != "breakout":
            raise ValueError(kind)
        high = self.indicator("high", a)[WARMUP-2:-2]
        low = self.indicator("low", a)[WARMUP-2:-2]
        close = self.close[WARMUP-1:-1]
        return np.select([close > high*(1+b/10000), close < low*(1-b/10000)], [1, -1])


def backtest(market, rule, capital=10000., fee=None, *, size=.2, ledger=None, direction="both"):
    fee = FEE_RATES[market.symbol] if fee is None else fee
    if not 0 <= fee < 1 or direction not in ("long", "short", "both"):
        raise ValueError("Invalid fee or direction")
    side = market.signals(rule) if rule is not None else np.zeros(len(market.open)-WARMUP)
    if direction != "both":
        side = np.where(side == (1 if direction=="long" else -1), side, 0)
    # Later missing minutes cannot determine whether we entered at the open.
    side = np.where(market.tradable[WARMUP:],side,0)
    opening, closing = market.open[WARMUP:], market.close[WARMUP:]
    entry = opening + side * market.tick
    exit_price = closing - side * market.tick
    units = capital * size * side / entry
    gross = units * (closing - opening)
    turnover = abs(units) * (entry + exit_price)
    fees = turnover * fee
    slippage = abs(units) * (2 * market.tick)
    net = gross - fees - slippage
    equity = np.r_[capital, capital + np.cumsum(net)]
    if equity.min() <= 0:
        raise ValueError("Fixed notional exhausted capital")
    peaks = np.maximum.accumulate(equity)
    returns = net / equity[:-1]
    vol = returns.std(ddof=1) if len(net)>1 else 0
    annual = 365 if market.symbol in ("BTCUSDT","ETHUSDT") else 252
    sr = float(returns.mean()/vol) if vol else None
    losses = float(-net[net<0].sum())
    wins = float(net[net>0].sum())
    if ledger is not None:
        for i in range(len(net)):
            ledger.append(dict(side=int(side[i]), entry=entry[i] if side[i] else None,
                exit=exit_price[i] if side[i] else None, units=units[i], gross=gross[i],
                fees=fees[i], slippage=slippage[i], net=net[i], equity=equity[i+1],
                bar_return=returns[i]))
    # Only complete periods count toward consistency.
    ends = equity[::PERIOD]
    periods = np.diff(ends) / ends[:-1]
    calls = int(np.count_nonzero(side))
    correct = int((gross > 0).sum())
    return dict(rule=rule, direction=direction, trades=calls, calls=calls, correct=correct,
                best_trade=float(net.max(initial=0)), win_share=wins/(wins+losses) if wins+losses else 0.,
                sharpe=sr * annual**.5 if sr is not None and market.frame=="1d" else None,
                sharpe_per_bar=sr, profit_factor=wins/losses if losses else None,
                winning_pnl=wins, losing_pnl=losses, winners=int((net>0).sum()),
                gross_pnl=float(gross.sum()), max_drawdown=float((1-equity/peaks).max()),
                fees=float(fees.sum()), slippage=float(slippage.sum()),
                profit=float(equity[-1]/capital - 1), risk=float((1-equity/peaks).max()),
                period_returns=periods.tolist(),
                consistency=float((periods > 0).mean()) if periods.size else None,
                accuracy=correct/calls if calls else None,
                eligible=calls >= 20 and len(periods) >= 5 and sr is not None)


def neighbors(rule):
    kind, a, b = rule
    step = 5 if kind == "breakout" else 1
    for da, db in ((1,0),(-1,0),(0,step),(0,-step)):
        other = (kind,a+da,b+db)
        if other in RULE_SET:
            yield other


RULE_SET = set(RULES)


def assess(result, nearby, capital):
    """Score only training observations. Adjacent settings cannot win by proxy."""
    r = result.copy()
    concentration = r["best_trade"]/r["winning_pnl"] if r["winning_pnl"] else 1.
    robust = sum(x["eligible"] and x["profit"] > 0 for x in nearby)/len(nearby)
    score = (np.tanh(10*(r["sharpe_per_bar"] or 0)) + 2*r["win_share"]-1
             + min(r["trades"]/100, 1)*.25 - 4*r["risk"]
             - concentration - .5*(1-robust))
    failures = []
    if not r["eligible"]:
        failures.append("insufficient_sample")
    if r["profit"] <= 0 or r["win_share"] <= .5:
        failures.append("unprofitable")
    if r["profit"]*capital <= r["best_trade"] + 1e-10:
        failures.append("best_trade_dependent")
    if score <= 0:
        failures.append("score")
    r.update(score=float(score), concentration=concentration, stable_fraction=robust,
             rejected=failures, admissible=not failures,
             neighbors=[dict(rule=list(x["rule"]),profit=x["profit"],eligible=x["eligible"])
                        for x in nearby])
    return r


def select(rows):
    return max((r for r in rows if r["admissible"]), key=lambda r:r["score"], default=None)


def choose(rows, model, rng, guided):
    seen = {tuple(r["rule"]) for r in rows}
    pool = [rule for rule in RULES if rule not in seen]
    rng.shuffle(pool)
    picks = []
    if guided and sum(r["eligible"] for r in rows) >= 2:
        scores = model.predict(pool)
        for i, metric in enumerate(METRICS):
            for j in np.argsort(-scores[:, i]):
                if pool[j] not in seen:
                    picks.append((pool[j], metric))
                    seen.add(pool[j])
                    if len(picks) % 2 == 0:
                        break
    picks.extend((r, "random") for r in pool if r not in seen)
    return picks[:BATCH]


def rankings(rows):
    valid = [r for r in rows if r["eligible"]]
    return {m: sorted(valid, key=lambda r: r[m], reverse=m != "risk")
            for m in (*METRICS,"profit","consistency","accuracy")}


def run_engine(n_trials=30, initial_capital=10000., fee_rate=None, *,
               data=None, checkpoint_path=Path("development_v3.sqlite"), seed=42, direction="both"):
    """Target count per arm. Persist selections before execution and each trial on completion."""
    start = time.perf_counter()
    if not 1 <= n_trials <= len(RULES):
        raise ValueError(f"Choose 1 to {len(RULES)} trials per arm")
    if not (initial_capital > 0 and (fee_rate is None or 0 <= fee_rate < 1)):
        raise ValueError("Invalid capital or costs")
    source = "synthetic" if data is None else "provided"
    data = generate_mock_candles(seed=seed) if data is None else data
    check_window(data)
    dates = [r["timestamp"] for r in data]
    if len(data) < 65 or any(a >= b for a,b in zip(dates, dates[1:])):
        raise ValueError("Need at least 65 strictly ordered bars")
    search = data if isinstance(data,TrainingBars) else data[:len(data)*4//5]
    if isinstance(data,TrainingBars):
        source = "development calendar"
    market = Market(search)
    fee_rate = FEE_RATES[market.symbol] if fee_rate is None else fee_rate
    cache = {}
    def evaluate(rule):
        key = tuple(rule)
        if key not in cache:
            cache[key] = backtest(market, key, initial_capital, fee_rate, direction=direction)
        return cache[key]

    config = dict(version=3, direction=direction, source=source, seed=seed, capital=initial_capital, size=.2,
                  fee=fee_rate, tick=market.tick, ticks_per_fill=1, symbol=market.symbol,
                  first=dates[WARMUP], last=search[-1]["timestamp"],
                  reserved=len(data)-len(search), bars=len(search)-WARMUP,
                  digest=hashlib.sha256(json.dumps(search, sort_keys=True, allow_nan=False).encode()).hexdigest())
    db = sqlite3.connect(checkpoint_path)
    try:
        # Append commits to the WAL instead of recreating a journal per trial.
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=NORMAL")
        db.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, payload TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS trials (arm TEXT, id INTEGER, result TEXT, PRIMARY KEY(arm,id))")
        saved = db.execute("SELECT payload FROM state WHERE id=1").fetchone()
        state = json.loads(saved[0]) if saved else dict(config=config, model=None, training=[], pending=[])
        if state["config"] != config:
            raise ValueError("Checkpoint settings or data changed. Use a new path.")
        model = NeuralNetwork(seed, state["model"])
        arms = {arm: [json.loads(row[0]) for row in db.execute(
            "SELECT result FROM trials WHERE arm=? ORDER BY id", (arm,))]
            for arm in ("guided", "random")}

        def save():
            db.execute("INSERT OR REPLACE INTO state VALUES(1,?)", (json.dumps(state, allow_nan=False),))
            db.commit()

        if max(map(len, arms.values())) > n_trials:
            raise ValueError("Target below completed count")
        while True:
            batch = len(state["training"])
            offset = batch * BATCH
            end = min(offset+BATCH, len(RULES))
            if offset >= n_trials:
                break
            if not state["pending"]:
                state["pending"] = {arm: choose(rows, model, random.Random(f"{seed}/{arm}/{batch}"),
                                                arm == "guided") for arm, rows in arms.items()}
                save()
            for arm, rows in arms.items():
                while len(rows) < min(end, n_trials):
                    i = len(rows)
                    rule, reason = state["pending"][arm][i-offset]
                    result = assess(evaluate(rule), [evaluate(x) for x in neighbors(rule)], initial_capital)
                    result.update(id=i+1, reason=reason, arm=arm, rule=list(rule))
                    db.execute("INSERT INTO trials VALUES(?,?,?)",
                               (arm, i+1, json.dumps(result, allow_nan=False)))
                    db.commit()
                    rows.append(result)
            if n_trials < end:
                break
            state["training"].append(model.fit(arms["guided"]))
            state.update(model=[p.tolist() for p in model.params], pending=[])
            save()
        return dict(config=config, completed_trials=len(arms["guided"]), training=state["training"],
                    selected={arm:select(rows) for arm,rows in arms.items()},
                    rankings={arm: rankings(rows) for arm, rows in arms.items()},
                    seconds=time.perf_counter()-start)
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bars", type=Path, help="Generated candle CSV or training history Parquet")
    parser.add_argument("--longest", action="store_true", help="Select longest continuous segment")
    parser.add_argument("--start", help="First UTC day inclusive")
    parser.add_argument("--until", help="UTC day exclusive")
    parser.add_argument("--trials", type=int, default=30, help="Total per arm, training every ten")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--capital", type=float, default=10000.)
    parser.add_argument("--fee-rate", type=float)
    parser.add_argument("--direction", choices=("long","short","both"),default="both")
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--resume", action="store_true", help="Require existing checkpoint")
    args = parser.parse_args()
    data = None
    if args.bars:
        from timeframes import load_bars
        data = load_bars(args.bars, args.start, args.until, args.longest)
        args.checkpoint = args.checkpoint or args.bars.with_suffix(f".{args.direction}.v3.sqlite")
    elif args.start or args.until or args.longest:
        parser.error("Date limits require --bars")
    else:
        args.checkpoint = args.checkpoint or Path(f"development_{args.direction}_v3.sqlite")
    if args.resume and not args.checkpoint.is_file():
        parser.error("Missing checkpoint")
    report = run_engine(args.trials, args.capital, args.fee_rate,
                        data=data, checkpoint_path=args.checkpoint, seed=args.seed, direction=args.direction)
    report["rankings"] = {arm: {m: [{k:r[k] for k in ("rule",m,"profit","sharpe","sharpe_per_bar","max_drawdown","trades","profit_factor")} for r in rows[:1]]
                                 for m,rows in lists.items()} for arm,lists in report["rankings"].items()}
    print(json.dumps(report, indent=2))
