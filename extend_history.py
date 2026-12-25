"""Populate the Binance cache for calendar_data.py. Other inputs are in CALENDAR_2025.md."""
from crypto_bars import minutes
from timeframes import ROOT

MONTHS = [f"2025-{m:02}" for m in range(1,11)]
BASE = ROOT/"common"


if __name__ == "__main__":
    BASE.mkdir(exist_ok=True,parents=True)
    for symbol in ("BTCUSDT","ETHUSDT"):
        for month in MONTHS:
            print(symbol,month,sum(1 for _ in minutes(symbol,[month])),flush=True)
