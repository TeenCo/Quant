"""Build the January-October 2025 panel, using only local source archives."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from extend_history import BASE, MONTHS
from timeframes import ROOT

sys.path.insert(0,str(BASE/"deps"))
import duckdb

OUT = ROOT/"2025"
START, CUT, STOP = [pd.Timestamp(s,tz="UTC").timestamp()//60 for s in
                    ("2025-01-01","2025-09-01","2025-11-01")]
FIELDS = ["open","high","low","close","volume"]
FRAMES = {"1m":1,"5m":5,"15m":15,"30m":30,"1h":60,"4h":240,"1d":1440,"1w":10080}
NY = "America/New_York"
HOLIDAYS = set("01-01 01-09 01-20 02-17 04-18 05-26 06-19 07-04 09-01".split())


def schedule(symbol):
    # Generate nominal slots before joining observed prices, including edge weeks.
    sessions = []
    for day in pd.date_range("2024-12-30","2025-11-02"):
        weekday = day.weekday()
        if symbol == "AAPL":
            if weekday >= 5 or day.strftime("%m-%d") in HOLIDAYS:
                continue
            start = day.tz_localize(NY)+pd.Timedelta(minutes=570)
            length = 210 if day.strftime("%m-%d")=="07-03" else 390
        elif symbol == "EURUSD":
            if weekday >= 5:
                continue
            start = (day-pd.Timedelta(days=1)+pd.Timedelta(hours=17)).tz_localize(NY)
            length = 1440
        else:
            start = day.tz_localize("UTC")
            length = 1440
        t = int(start.timestamp()/60)
        sessions.append(pd.DataFrame(dict(session=t, week=day.toordinal()-weekday,
                                          length=length),index=np.arange(t,t+length)))
    return pd.concat(sessions)


def read(symbol):
    if symbol.endswith("USDT"):
        files = [ROOT/"binance"/symbol/"archives"/f"{symbol}-1m-{m}.zip" for m in MONTHS]
        for p in files:
            assert hashlib.sha256(p.read_bytes()).hexdigest()==Path(str(p)+".CHECKSUM").read_text().split()[0]
        data = pd.concat([pd.read_csv(p,header=None,usecols=range(6),
                                     names=["time",*FIELDS]) for p in files])
        assert (data.time % 60000000 == 0).all()
        data.index = data.pop("time")//60000000
        return data,files
    db = duckdb.connect(config={"threads":2,"memory_limit":"800MB"})
    db.execute("SET TimeZone='UTC'")
    if symbol=="AAPL":
        files = [BASE/"AAPL.parquet"]
        data = db.execute("""SELECT datetime, Open, High, Low, Close, Volume FROM read_parquet(?)
            WHERE datetime >= '2025-01-01' and datetime < '2025-11-01' AND source='iex'
            ORDER BY datetime""",[str(files[0])]).df()
        data.columns = ["date",*FIELDS]
        data.index = pd.DatetimeIndex(data.pop("date")).tz_localize(NY).as_unit("s").asi8//60
    else:
        files = [BASE/f"EURUSD_{m}.parquet" for m in MONTHS]
        # File row number breaks ties for quotes sharing the same millisecond.
        chunks = []
        for p in files:
            part = db.execute("""WITH quotes AS (SELECT epoch_ms(timestamp)//60000 AS minute_id,
                bid/100000.0 AS price, epoch_ms(timestamp)*1000000+file_row_number AS seq
                FROM read_parquet(?,file_row_number=true))
                SELECT minute_id,arg_min(price,seq),max(price),min(price),arg_max(price,seq)
                FROM quotes GROUP BY minute_id ORDER BY minute_id""",[str(p)]).df()
            chunks.append(part)
        data = pd.concat(chunks).set_index("minute_id")
        data.columns = FIELDS[:4]
        data["volume"] = np.nan
    db.close()
    return data,files


def build(symbol):
    data,files = read(symbol)
    assert data.index.is_unique and data.index.is_monotonic_increasing
    assert np.isfinite(data[FIELDS[:4]]).all().all()
    assert ((data.low>0)&(data.low<=data[["open","close"]].min(axis=1))&
            (data.high>=data[["open","close"]].max(axis=1))).all()
    if symbol!="EURUSD":
        assert (data.volume>=0).all()
    grid = schedule(symbol)
    data = grid.join(data)
    data["minute"] = data.index
    data["seen"] = data.open.notna()
    inside = data.loc[START:STOP-1]
    if symbol.endswith("USDT"):
        assert inside.seen.all()
    folder = OUT/symbol
    folder.mkdir(exist_ok=True,parents=True)
    missing = inside.index[~inside.seen]
    pd.Series(pd.to_datetime(missing,unit="m",utc=True),name="missing_utc").to_csv(folder/"missing.csv",index=False)
    report = dict(symbol=symbol, files={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
                  missing=len(missing), observed=int(inside.seen.sum()), monthly={},frames={})
    for month,g in inside.groupby(pd.to_datetime(inside.index,unit="m").month):
        report["monthly"][int(month)] = [int(g.seen.sum()),len(g)]
    print(symbol,report["monthly"],flush=True)
    for name,width in FRAMES.items():
        key = data.week if name=="1w" else data.session+(data.minute-data.session)//width*width
        bars = data.groupby(key,sort=True).agg(
            start=("minute","min"),end=("minute","max"),expected=("minute","size"),
            observed=("seen","sum"),open=("open","first"),high=("high","max"),
            low=("low","min"),close=("close","last"),volume=("volume","sum"))
        bars.end += 1
        if symbol=="EURUSD":
            bars.volume = np.nan
        if width<1440:
            bars = bars[bars.expected==width]
        bars = bars[bars.observed>0].copy()
        report["frames"][name] = {}
        for label,a,b in [("in_sample",START,CUT),("out_of_sample",CUT,STOP)]:
            view = bars[(bars.start>=a)&(bars.end<=b)].copy()
            assert len(view) and (view.start.to_numpy()[1:]>=view.end.to_numpy()[:-1]).all()
            info = dict(rows=len(view),complete=int((view.observed==view.expected).sum()),
                        first=int(view.start.iloc[0]),end=int(view.end.iloc[-1]))
            view["timestamp"] = pd.to_datetime(view.start,unit="m",utc=True)
            view["end_exclusive"] = pd.to_datetime(view.end,unit="m",utc=True)
            dest = folder/label
            dest.mkdir(exist_ok=True)
            path = dest/(name+".csv")
            view[["timestamp","end_exclusive",*FIELDS,"observed","expected"]].to_csv(path,index=False)
            info["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            report["frames"][name][label] = info
        print(symbol,name,[(i["rows"],i["complete"]) for i in report["frames"][name].values()],flush=True)
    (folder/"manifest.json").write_text(json.dumps(report,indent=2))


if __name__=="__main__":
    for symbol in sys.argv[1:] or ["AAPL","EURUSD","BTCUSDT","ETHUSDT"]:
        build(symbol)
