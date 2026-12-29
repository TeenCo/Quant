"""Read-only local coverage and calibration audit. No provider requests."""
import json
from pathlib import Path
import sqlite3

from five_year_fetch import archive
from parameter_engine import load, seconds, FRAMES
from history_frames import duckdb

ROOT=Path("market_data/history")
OUT=Path("market_data/pre_seed_02")
LOW,HIGH=26736480,27305280


def inventory():
    data={}
    for folder,name in (("lse_daily_series","acquisition_manifest"),("lse_reference_exports","reference_export_manifest")):
        path=Path(folder)/(name+".sqlite")
        with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
            data[folder]=db.execute("""SELECT dataset,status,count(*) FROM tasks
                WHERE dataset IN ('economics','economic_calendar','options_chain','options_flow',
                                  'options_flow_1m','fx_derivatives','sovereign_yields')
                GROUP BY dataset,status ORDER BY dataset,status""").fetchall()
            if folder=="lse_daily_series":
                for family in ("economics","fx_derivatives","sovereign_yields"):
                    samples=db.execute("""SELECT file_path FROM pages JOIN tasks USING(task_id)
                        WHERE dataset=? AND first_time<'2021-12-01' AND last_time>='2020-11-01'
                        ORDER BY task_id,page_no LIMIT 10""",(family,)).fetchall()
                    fields=set()
                    found=0
                    for (p,) in samples:
                        file=Path(p).resolve()
                        if not file.is_relative_to(Path(folder).resolve()):
                            raise ValueError("Unexpected provider path")
                        with file.open(encoding="utf8") as f:
                            for line in f:
                                row=json.loads(line)["row"]
                                if "2020-11-01"<=str(row.get("date",""))<"2021-12-01":
                                    fields.update(row)
                                    found+=1
                                    break
                    data[family+"_sample"]=dict(files=found,fields=sorted(fields))
        db.close()
    return data


def main():
    OUT.mkdir(exist_ok=True)
    report=dict(inventory=inventory(),bars={})
    with duckdb.connect(config={"threads":2,"memory_limit":"384MB"}) as db:
        for symbol in ("BTCUSDT","ETHUSDT","AAPL","EURUSD"):
            for frame in FRAMES:
                p=ROOT/symbol/"in_sample"/(frame+".parquet")
                row=db.execute("""WITH b AS (SELECT *,lag(end_minute) OVER(ORDER BY start_minute) prev
                    FROM read_parquet(?) WHERE start_minute>=? AND end_minute<=?)
                    SELECT count(*),sum((observed<expected)::int),sum(expected-observed),
                    sum((not open_available)::int),sum((prev>start_minute)::int),
                    sum((low<=0 or low>least(open,close) or high<greatest(open,close))::int)
                    FROM b""",[str(p),LOW,HIGH]).fetchone()
                report["bars"][symbol+"_"+frame]=dict(zip(
                    ("count","partial","missing_minutes","no_open","overlaps","bad_ohlc"),row))
        quotes=[]
        for month in ["2020-11","2020-12"]+[f"2021-{m:02}" for m in range(1,12)]:
            p,_=archive("EURUSD",month)
            row=db.execute("""WITH x AS (SELECT bid,ask,10000.0*(ask-bid)/nullif(bid,0) bp
                FROM read_parquet(?) WHERE epoch(timestamp)>=? AND epoch(timestamp)<?)
                SELECT count(*),count(*) filter(where ask<bid or bid<=0 or ask is null or bid is null),
                median(bp) filter(where ask>=bid and bid>0),
                quantile_cont(bp,.95) filter(where ask>=bid and bid>0)
                FROM x""",[str(p),LOW*60,HIGH*60]).fetchone()
            quotes.append(dict(month=month,quotes=row[0],invalid=row[1],median_bps=row[2],p95_bps=row[3]))
        report["eurusd_spreads"]=quotes
        # Session-specific quotes at the first and last actual observation.
        db.execute("CREATE TABLE sessions (t BIGINT,e BIGINT)")
        rows=load("EURUSD","1d")
        db.executemany("INSERT INTO sessions VALUES (?,?)",
                       [(int(seconds(r["timestamp"])),int(seconds(r["end_exclusive"]))) for r in rows])
        sources=[str(archive("EURUSD",r["month"])[0]) for r in quotes]
        observed=db.execute("""WITH q AS (
            SELECT timestamp,bid,ask,file_row_number AS seq FROM read_parquet(?,file_row_number=true)
            WHERE epoch(timestamp)>=? AND epoch(timestamp)<? AND ask>=bid AND bid>0)
            SELECT t,arg_min(bid,(timestamp,seq)),arg_min(ask,(timestamp,seq)),
            arg_max(bid,(timestamp,seq)),arg_max(ask,(timestamp,seq)),max(ask),min(ask)
            FROM q JOIN sessions ON timestamp>=to_timestamp(t) AND timestamp<to_timestamp(e)
            GROUP BY t ORDER BY t""",[sources,LOW*60,HIGH*60]).fetchall()
        lookup={r[0]:r[1:] for r in observed}
        bounds={}
        for r in rows:
            v=lookup.get(int(seconds(r["timestamp"])))
            if v and abs(v[0]/100000-r["open"])<1e-9 and abs(v[2]/100000-r["close"])<1e-9:
                bounds[r["timestamp"]]=[v[i]/100000 for i in (1,4,5,3)]
        report["matched_fx_sessions"]=len(bounds)
        report["fx_sessions"]=len(rows)
        (OUT/"eurusd_ask.json").write_text(json.dumps(bounds))
    (OUT/"audit.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report))


if __name__=="__main__":
    main()
