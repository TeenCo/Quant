"""Build compressed five-year calendar partitions from normalized inputs."""
from datetime import date,timedelta,datetime,time,timezone
from zoneinfo import ZoneInfo
import json
import hashlib
from history_minutes import ROOT,MONTHS,duckdb,pd

START = date(2020,11,1)
CUT = date(2025,9,1)
END = date(2025,11,1)
NY=ZoneInfo("America/New_York")
CLOSED=set("""
2020-11-26 2020-12-25
2021-01-01 2021-01-18 2021-02-15 2021-04-02 2021-05-31 2021-07-05 2021-09-06 2021-11-25 2021-12-24
2022-01-17 2022-02-21 2022-04-15 2022-05-30 2022-06-20 2022-07-04 2022-09-05 2022-11-24 2022-12-26
2023-01-02 2023-01-16 2023-02-20 2023-04-07 2023-05-29 2023-06-19 2023-07-04 2023-09-04 2023-11-23 2023-12-25
2024-01-01 2024-01-15 2024-02-19 2024-03-29 2024-05-27 2024-06-19 2024-07-04 2024-09-02 2024-11-28 2024-12-25
2025-01-01 2025-01-09 2025-01-20 2025-02-17 2025-04-18 2025-05-26 2025-06-19 2025-07-04 2025-09-01
""".split())
EARLY=set("2020-11-27 2020-12-24 2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24 2025-07-03".split())
FRAMES={"1m":1,"5m":5,"15m":15,"30m":30,"1h":60,"4h":240,"1d":1440,"1w":10080}


def utc(day):
    return int(datetime.combine(day,time(),timezone.utc).timestamp()/60)


def sessions(symbol):
    day=START-timedelta(days=8)
    while day<END+timedelta(days=8):
        if symbol=="AAPL":
            if day.weekday()<5 and str(day) not in CLOSED:
                t=int(datetime.combine(day,time(9,30),NY).timestamp()/60)
                yield t,210 if str(day) in EARLY else 390,day.toordinal()-day.weekday()
        elif symbol=="EURUSD":
            if day.weekday()<5:
                t=int(datetime.combine(day-timedelta(days=1),time(17),NY).timestamp()/60)
                yield t,1440,day.toordinal()-day.weekday()
        else:
            yield utc(day),1440,day.toordinal()-day.weekday()
        day+=timedelta(days=1)


def build(symbol):
    db=duckdb.connect(config={"threads":2,"memory_limit":"1250MB"})
    db.execute("SET TimeZone='UTC'")
    db.execute("SET preserve_insertion_order=false")
    folder=ROOT/symbol
    folder.mkdir(exist_ok=True,parents=True)
    inputs=[str(ROOT/"minutes"/symbol/(m+".parquet")) for m in MONTHS]
    db.read_parquet(inputs).create_view("raw")
    periods=pd.DataFrame(sessions(symbol),columns=["anchor","duration","week_id"])
    db.execute("""CREATE TEMP TABLE slots AS
        SELECT anchor,duration,week_id,min(anchor) OVER w AS wstart,
        max(anchor+duration) OVER w AS wend,sum(duration) OVER w AS wsize
        FROM periods WINDOW w AS (PARTITION BY week_id)""")
    db.execute("""CREATE TEMP TABLE joined AS SELECT r.*,s.* FROM raw r
        ASOF JOIN (SELECT * FROM slots ORDER BY anchor) s ON r.t>=s.anchor
        WHERE r.t<s.anchor+s.duration ORDER BY t""")
    count,distinct,months=db.execute("""SELECT count(*),count(distinct t),
          count(distinct strftime(to_timestamp(t*60),'%Y-%m')) FROM joined""").fetchone()
    assert count==distinct and months==60
    expected=db.execute("SELECT sum(least(anchor+duration,?)-greatest(anchor,?)) FROM slots WHERE anchor<? AND anchor+duration>?",
                        [utc(END),utc(START),utc(END),utc(START)]).fetchone()[0]
    meta=dict(symbol=symbol,months=months,minutes=count,missing=int(expected-count),frames={},
              sources=db.execute("SELECT source,min(t),max(t),count(*) FROM joined GROUP BY source").fetchall())
    db.execute(f"""COPY (SELECT v.t FROM
        (SELECT unnest(range(anchor,anchor+duration)) AS t FROM slots) v
        ANTI JOIN joined j ON v.t=j.t WHERE v.t>={utc(START)} AND v.t<{utc(END)} ORDER BY v.t)
        TO '{(folder/'missing.parquet').as_posix()}' (FORMAT parquet, COMPRESSION zstd)""")
    print(symbol,count,meta["missing"],meta["sources"],flush=True)
    for name,width in FRAMES.items():
        if width==1:
            query="SELECT t AS start_minute,t+1 AS end_minute,open,high,low,close,volume,source,1 AS observed,1 AS expected,true AS open_available FROM joined"
        else:
            a=f"anchor+((t-anchor)//{width})*{width}"
            b=f"({a})+{width}"
            n=str(width)
            if name=="1d": a,b,n="anchor","anchor+duration","duration"
            if name=="1w": a,b,n="wstart","wend","wsize"
            filt=f"({b})<=anchor+duration" if width<1440 else "true"
            query=f"""SELECT {a} AS start_minute,{b} AS end_minute,
                arg_min(open,t) AS open,max(high) AS high,min(low) AS low,arg_max(close,t) AS close,
                sum(volume) AS volume,CASE WHEN min(source)=max(source) THEN min(source) ELSE 'mixed' END AS source,
                count(*) AS observed,{n} AS expected,min(t)=({a}) AS open_available
                FROM joined WHERE {filt} GROUP BY 1,2,10"""
            # Determine availability from the first observed minute of each group.
            query=query.replace(f"min(t)=({a}) AS open_available","min(t) AS first_minute")
            query=f"SELECT * EXCLUDE(first_minute),first_minute=start_minute AS open_available FROM ({query})"
        meta["frames"][name]={}
        for label,lo,hi in [("in_sample",START,CUT),("out_of_sample",CUT,END)]:
            p=folder/label/(name+".parquet")
            p.parent.mkdir(exist_ok=True)
            db.execute(f"""COPY (SELECT * FROM ({query}) WHERE start_minute>={utc(lo)} AND
                    end_minute<={utc(hi)} ORDER BY start_minute) TO '{p.as_posix()}'
                    (FORMAT parquet,COMPRESSION zstd)""")
            stats=db.execute("""SELECT count(*),count(distinct start_minute),min(start_minute),max(end_minute),
                sum((observed=expected)::int),count(*) FILTER(WHERE observed>expected OR low>least(open,close)
                OR high<greatest(open,close) OR start_minute>=end_minute OR low<=0)
                FROM read_parquet(?)""",[str(p)]).fetchone()
            rows,unique,first,end,complete,invalid=stats
            assert rows==unique and rows>0 and not invalid and utc(lo)<=first<end<=utc(hi)
            meta["frames"][name][label]=dict(rows=rows,first=first,end=end,complete=complete,
                sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        print(symbol,name,[r["rows"] for r in meta["frames"][name].values()],flush=True)
    assert sum(r["rows"] for r in meta["frames"]["1m"].values())==count
    (folder/"manifest.json").write_text(json.dumps(meta,indent=2))
    db.close()


if __name__=="__main__":
    import sys
    for s in sys.argv[1:] or ["AAPL","EURUSD","BTCUSDT","ETHUSDT"]:
        build(s)
