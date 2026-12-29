"""Build complete, UTC-aligned candles for continuously traded crypto pairs."""
import calendar
import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("market_data")
DAY = 86400
STEPS = {"1m":60, "5m":300, "15m":900, "30m":1800, "1h":3600,
         "4h":14400, "1d":DAY, "1w":7*DAY, "1mo":None}
ACTIVE_MINUTES = {name: STEPS[name] // 60 for name in ("15m","30m","1h","4h","1d","1w")}
FIELDS = ("open", "high", "low", "close", "volume")


def stamp(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat()


def bounds(t, frame):
    if frame == "1mo":
        d = datetime.fromtimestamp(t, timezone.utc)
        start = calendar.timegm((d.year,d.month,1,0,0,0))
        return start, start + calendar.monthrange(d.year,d.month)[1]*DAY
    step = STEPS[frame]
    offset = 4*DAY if frame == "1w" else 0  # Monday
    start = t - (t-offset) % step
    return start, start+step


def checked(rows, step):
    last = None
    for row in rows:
        t,o,h,l,c,v = row
        if t % step or (last is not None and t <= last):
            raise ValueError(f"Unaligned, duplicate or reversed time {stamp(t)}")
        if not (all(map(math.isfinite,row)) and 0 < l <= min(o,c) <= max(o,c) <= h and v >= 0):
            raise ValueError(f"Invalid OHLCV at {stamp(t)}")
        last = t
        yield row


def aggregate(rows, step, frame):
    end = None
    for t,o,h,l,c,v in rows:
        if end is None or t >= end:
            start,end = bounds(t,frame)
            opening,high,low,volume,count = o,h,l,0.,0
        high,low = max(high,h),min(low,l)
        volume += v
        count += 1
        if t+step == end and count*step == end-start:
            yield start,end,opening,high,low,c,volume


def build(folder, rows, step, source):
    folder.mkdir(parents=True,exist_ok=True)
    data = list(checked(rows,step))
    if not data:
        raise ValueError("Empty input")
    report = dict(source=source, source_seconds=step, rows=len(data),
                  gaps=[[stamp(a[0]+step),stamp(b[0])] for a,b in zip(data,data[1:])
                        if b[0]-a[0] != step], frames={})
    for frame,seconds in STEPS.items():
        if seconds and (frame not in ACTIVE_MINUTES or seconds < step):
            continue
        path = folder / (frame+".csv")
        tmp = path.with_suffix(".tmp")
        count = 0
        with tmp.open("w",newline="") as stream:
            out = csv.writer(stream)
            out.writerow(["timestamp","end_exclusive",*FIELDS])
            for start,end,*values in aggregate(data,step,frame):
                out.writerow([stamp(start),stamp(end),*values])
                count += 1
        tmp.replace(path)
        report["frames"][frame] = count
    (folder/"manifest.json").write_text(json.dumps(report,indent=2))
    print(folder,report["frames"],"gaps",len(report["gaps"]),flush=True)


def daily(pair, rejected):
    directory = Path("lse_daily_series/candles_1d/crypto") / (pair+"%2FUSD")
    for path in sorted(directory.glob("part-*.jsonl")):
        with path.open(encoding="utf8") as file:
            for line in file:
                record = json.loads(line)
                row = record["row"]
                if record["resolution"] != "1d" or row["symbol"] != pair+"/USD":
                    raise ValueError(path)
                t = int(datetime.fromisoformat(row["timestamp"].replace("Z","+00:00")).timestamp())
                retrieved = datetime.fromisoformat(record["retrieved_at_utc"]).timestamp()
                if t + DAY <= retrieved:
                    values = (t,*(float(row[k]) for k in FIELDS))
                    if values[3] <= 0:
                        rejected.append(stamp(t))
                        continue
                    yield values


class TrainingBars(list):
    """Already separated by calendar date. No additional percentage split."""


def load_training(path):
    import hashlib
    if path.parent.name != "in_sample":
        raise ValueError("The out-of-sample partition is reserved for final evaluation")
    meta = json.loads((path.parent.parent/"manifest.json").read_text())
    info = meta["frames"][path.stem]["in_sample"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256"]:
        raise ValueError("Calendar data checksum mismatch")
    bars = TrainingBars()
    with (path.parent.parent/"missing.csv").open(newline="") as missing:
        gaps = {datetime.fromisoformat(r["missing_utc"]) for r in csv.DictReader(missing)
                if r["missing_utc"][:10] < "2025-09-01"}
    previous_end = None
    with path.open(newline="") as file:
        for r in csv.DictReader(file):
            a,b = (datetime.fromisoformat(r[k]) for k in ("timestamp","end_exclusive"))
            if not datetime(2025,1,1,tzinfo=timezone.utc) <= a < b <= datetime(2025,9,1,tzinfo=timezone.utc):
                raise ValueError("Outside training dates")
            bars.append(dict(timestamp=a.isoformat(),open_available=a not in gaps,
                             gap_before=previous_end in gaps and previous_end!=a,
                             complete=r["observed"]==r["expected"],
                             **{k:float(r[k]) for k in FIELDS if r[k]}))
            previous_end = b
    return bars


def load_bars(path, start=None, until=None, longest=False):
    if path.stem in ("1m", "5m"):
        raise ValueError("Retired screening timeframe")
    if path.suffix==".parquet":
        if longest:
            raise ValueError("Use explicit --start and --until for history Parquet")
        from history_reader import training_history
        return training_history(path,start,until)
    if path.parent.name in ("in_sample","out_of_sample"):
        raise ValueError("The 2025 calendar CSVs are outside the engine development window")
    start = start or "2020-11-01"
    until = until or "2021-12-01"
    if not "2020-11-01" <= start < until <= "2021-12-01":
        raise ValueError("Outside engine development dates")
    frame = path.stem
    meta = json.loads((path.parent/"manifest.json").read_text())
    offset = meta.get("anchor_seconds", 0)
    session = meta.get("session_seconds", DAY)
    bars = []
    best = []
    previous = None
    with path.open(newline="") as file:
        for row in csv.DictReader(file):
            if start and row["timestamp"][:10] < start:
                continue
            if until and row["end_exclusive"] > until+"T00:00:00+00:00":
                continue
            t = int(datetime.fromisoformat(row["timestamp"]).timestamp())
            a,b = bounds(t-offset,frame)
            a,b = a+offset,b+offset
            if frame == "1d":
                b = a+session
            if frame == "1w" and "session_seconds" in meta:
                a,b = t,t+4*DAY+session
            # Only bridge scheduled overnight/weekend closes in the fixed sample.
            if (previous is not None and frame=="1d" and session==DAY
                    and "session_seconds" in meta
                    and datetime.fromtimestamp(previous,timezone.utc).weekday()==4):
                previous += 2*DAY
            if previous is not None and session < DAY and frame != "1w":
                day = (previous-1-offset)//DAY*DAY+offset
                width = STEPS[frame]
                if previous == day + (session if frame=="1d" else session//width*width):
                    previous = day + (3 if datetime.fromtimestamp(day,timezone.utc).weekday()==4 else 1)*DAY
            if longest and previous is not None and t > previous:
                if len(bars) > len(best):
                    best = bars
                bars = []
                previous = None
            if a != t or stamp(b) != row["end_exclusive"] or previous not in (None,t):
                raise ValueError(f"Gap or malformed bar at {stamp(t)}. Select a continuous date range.")
            previous = t+7*DAY if frame=="1w" and "session_seconds" in meta else b
            bars.append(dict(timestamp=stamp(t), end_exclusive=stamp(b), frame=frame,
                             symbol=path.parent.name, **{k:float(row[k]) for k in FIELDS if row[k]}))
    return best if len(best) > len(bars) else bars


if __name__ == "__main__":
    for pair in ("BTC","ETH"):
        rejected = []
        build(ROOT/"lse"/(pair+"USD"), daily(pair,rejected), DAY,
              dict(provider="LSE",symbol=pair+"/USD",excluded_nonpositive_lows=rejected))
