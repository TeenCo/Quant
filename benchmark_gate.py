"""Post-selection verification of continuous V3 forward paths."""
from datetime import datetime, timezone
import json
import math
from pathlib import Path

from research_engine import FEE_RATES, TICKS
from timeframes import load_bars
from walk_forward import folds

MIN_LEAD = .005
SPY = Path("market_data/spy_jul_nov_2021.json")


def hold(opening, closing, direction, tick, fee):
    """One position, fixed initial units, return on the entire account."""
    side = {"long": 1, "short": -1}[direction]
    if not all(math.isfinite(p) and p > tick for p in (opening, closing)):
        raise ValueError("Invalid benchmark price")
    entry, exit_price = opening + side*tick, closing - side*tick
    return .2 * (side*(exit_price-entry) - fee*(entry+exit_price)) / entry


def verify(net, trades, asset, spy_long, spy_short, direction, margin=MIN_LEAD):
    if not math.isfinite(margin) or margin < 0:
        raise ValueError("Invalid benchmark margin")
    market = {"long": spy_long, "short": spy_short}[direction]
    if not all(math.isfinite(x) for x in (net, asset, spy_long, market)):
        raise ValueError("Missing benchmark or strategy return")
    hurdle = max(0., asset, spy_long, market)
    passed = trades > 0 and net > hurdle + margin
    return dict(hold_net=asset, spy_long_net=spy_long, spy_direction_net=market,
                excess_hold=net-asset, excess_spy_long=net-spy_long,
                excess_spy_direction=net-market, required_net=hurdle+margin,
                benchmark_pass=bool(passed))


def spy_sessions(path=SPY):
    data = json.loads(path.read_bytes())["chart"]["result"][0]
    quote = data["indicators"]["quote"][0]
    stamps = data["timestamp"]
    if (data["meta"]["symbol"] != "SPY" or len(stamps) != 106
            or stamps != sorted(set(stamps))):
        raise ValueError("Expected 106 ordered SPY sessions")
    return [(datetime.fromtimestamp(t, timezone.utc).isoformat(), o, c)
            for t, o, c in zip(stamps, quote["open"], quote["close"], strict=True)]


def benchmarks(daily):
    sessions = spy_sessions()
    result = {}
    for symbol, ledger in daily.groupby("symbol"):
        bars = load_bars(Path("market_data/history") / symbol / "in_sample/1d.parquet",
                         start="2020-11-01", until="2021-12-01")
        future = [bar for _, _, month in folds(bars) for bar in month]
        stamps = [bar["timestamp"] for bar in future]
        for _, days in ledger.groupby(["direction", "arm", "seed"]):
            if days.timestamp.tolist() != stamps:
                raise ValueError(f"{symbol} ledger and benchmark dates disagree")
        if symbol == "AAPL" and stamps != [s[0] for s in sessions]:
            raise ValueError("SPY and AAPL session calendars disagree")
        first, last = future[0], future[-1]
        if not first["open_available"]:
            raise ValueError(f"Missing opening price for {symbol}")
        # US sessions close by 21:00 UTC. Skip partial sessions at either boundary.
        eligible = [(t, o, c) for t, o, c in sessions if t >= stamps[0]
                    and t[:10]+"T21:00:00+00:00" <= last["end_exclusive"]]
        if not eligible:
            raise ValueError("No matching SPY sessions")
        for direction in ("long", "short"):
            result[symbol, direction] = (
                hold(first["open"], last["close"], direction, TICKS[symbol], FEE_RATES[symbol]),
                hold(eligible[0][1], eligible[-1][2], direction, .01, FEE_RATES["AAPL"]))
    return result
