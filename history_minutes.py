"""Normalize each cached month to UTC epoch minutes. Run after five_year_fetch.py."""
from five_year_fetch import MONTHS, archive
import sys
import hashlib
import json
import time
from pathlib import Path
import pandas as pd

sys.path.insert(0,"market_data/common/deps")
import duckdb

ROOT = Path("market_data/history")
AAPL = Path("market_data/common/AAPL.parquet")


def load(db,symbol,month,src):
    if symbol=="EURUSD":
        # Quote sequence uses physical row order as the millisecond tie breaker.
        return db.execute("""WITH quotes AS (SELECT epoch_ms(timestamp)//60000 AS t,
            bid/100000.0 AS px, struct_pack(ts:=timestamp,idx:=file_row_number) AS seq
            FROM read_parquet(?,file_row_number=true))
            SELECT t,arg_min(px,seq) AS open,max(px) AS high,min(px) AS low,
            arg_max(px,seq) AS close,NULL::DOUBLE AS volume,'Dukascopy' AS source
            FROM quotes GROUP BY t ORDER BY t""",[str(src)]).df()
    if symbol=="AAPL":
        a = pd.Timestamp(month+"-01")
        b = a+pd.offsets.MonthBegin()
        df = db.execute("""SELECT datetime, Open, High, Low, Close, Volume, source
            FROM read_parquet(?) WHERE datetime>=? AND datetime<? ORDER BY datetime""",
            [str(src),a.to_pydatetime(),b.to_pydatetime()]).df()
        df.columns = ["date","open","high","low","close","volume","source"]
        df.insert(0,"t",pd.DatetimeIndex(df.pop("date")).tz_localize("America/New_York").as_unit("s").asi8//60)
        return df
    if hashlib.sha256(src.read_bytes()).hexdigest()!=Path(str(src)+".CHECKSUM").read_text().split()[0]:
        raise ValueError(src)
    df = pd.read_csv(src,header=None,usecols=range(7),
                     names=["t","open","high","low","close","volume","end"])
    scale = 60000000 if month>="2025-01" else 60000
    valid=(df.t%scale==0)&(df.end==df.t+scale-1)
    if not valid.all():
        df[~valid].to_csv(ROOT/(src.stem+"-excluded.csv"),index=False)
    df=df[valid].drop(columns="end").copy()
    df.t = df.t//scale
    df["source"]="Binance"
    return df


def normalize(wait):
    db=duckdb.connect(config={"threads":2,"memory_limit":"800MB"})
    db.execute("SET TimeZone='UTC'")
    pending=[(s,m) for m in MONTHS for s in ("AAPL","BTCUSDT","ETHUSDT","EURUSD")]
    deadline=time.monotonic()+wait
    while pending:
        for symbol,month in pending.copy():
            path=ROOT/"minutes"/symbol/(month+".parquet")
            src=AAPL if symbol=="AAPL" else archive(symbol,month)[0]
            if not src.exists(): continue
            if not path.exists():
                df=load(db,symbol,month,src)
                assert len(df) and df.t.is_unique and df.t.is_monotonic_increasing,(symbol,month)
                assert (df.low>0).all() and (df.low<=df[["open","close"]].min(axis=1)).all()
                assert (df.high>=df[["open","close"]].max(axis=1)).all()
                assert (pd.to_datetime(df.t.iloc[[0,-1]],unit="m").dt.strftime("%Y-%m")==month).all()
                path.parent.mkdir(parents=True,exist_ok=True)
                tmp=path.with_suffix(".tmp")
                db.from_df(df).write_parquet(str(tmp),compression="zstd")
                tmp.replace(path)
            pending.remove((symbol,month))
            if len(pending)%20==0: print("months remaining",len(pending),flush=True)
        if pending:
            if time.monotonic()>deadline: raise SystemExit(f"Missing files: {pending[:5]}")
            time.sleep(8)
    db.close()


if __name__=="__main__":
    normalize(int(sys.argv[1]) if len(sys.argv)>1 else 0)
