"""Verify both partitions structurally without running a strategy on the holdout."""
import hashlib
import json
from pathlib import Path
import pandas as pd
from timeframes import load_bars, ACTIVE_MINUTES

base = Path("market_data/2025")
for symbol in ["AAPL","EURUSD","BTCUSDT","ETHUSDT"]:
    folder = base/symbol
    meta = json.loads((folder/"manifest.json").read_text())
    assert len(meta["monthly"])==10 and set(meta["frames"])==set(ACTIVE_MINUTES)
    for frame,sets in meta["frames"].items():
        for label,lo,hi in [("in_sample","2025-01-01","2025-09-01"),
                            ("out_of_sample","2025-09-01","2025-11-01")]:
            p = folder/label/(frame+".csv")
            assert hashlib.sha256(p.read_bytes()).hexdigest()==sets[label]["sha256"]
            df = pd.read_csv(p)
            assert len(df)==sets[label]["rows"]>0
            assert df.timestamp.is_monotonic_increasing and df.timestamp.is_unique
            assert df.timestamp.iloc[0]>=lo and df.end_exclusive.iloc[-1]<=hi+" 00:00:00+00:00"
            assert (df.timestamp<df.end_exclusive).all()
            assert (df.observed>0).all() and (df.observed<=df.expected).all()
            assert (df.low<=df[["open","close"]].min(axis=1)).all()
            assert (df.high>=df[["open","close"]].max(axis=1)).all()
            if frame=="15m":
                assert df.timestamp.str[:7].nunique()==(8 if label=="in_sample" else 2)
            if label=="out_of_sample":
                try:
                    load_bars(p)
                except ValueError as exc:
                    assert "outside" in str(exc) or "reserved" in str(exc)
                else:
                    raise AssertionError("Training loader accepted holdout")
    try:
        load_bars(folder/"in_sample"/"1h.csv")
    except ValueError as exc:
        assert "outside" in str(exc)
    else:
        raise AssertionError("Training loader accepted 2025 observations")
    print(symbol,2*len(ACTIVE_MINUTES),"partitions OK",meta["observed"],meta["missing"],flush=True)
