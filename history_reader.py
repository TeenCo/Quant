"""Load only pre-cutoff candles. A Parquet query can select a bounded date range."""
from datetime import date, datetime, timezone
import hashlib
import json
from timeframes import TrainingBars


def training_history(path,start=None,until=None,*,close_quality=False):
    if path.parent.name!="in_sample":
        raise ValueError("Holdout files are reserved for final evaluation")
    from history_frames import START,utc,duckdb
    CUT=date(2021,12,1)
    lo=date.fromisoformat(start) if start else START
    hi=date.fromisoformat(until) if until else CUT
    if not START<=lo<hi<=CUT:
        raise ValueError("Engine development is restricted to Nov 2020 through Nov 2021")
    folder=path.parent.parent
    info=json.loads((folder/"manifest.json").read_text())["frames"][path.stem]["in_sample"]
    with path.open("rb") as file:
        if hashlib.file_digest(file,"sha256").hexdigest()!=info["sha256"]:
            raise ValueError("History checksum mismatch")
    bars=TrainingBars()
    with duckdb.connect(config={"threads":2}) as db:
        extra=", c.t IS NOT NULL" if close_quality else ""
        join=" LEFT JOIN read_parquet(?) c ON x.end_minute-1=c.t" if close_quality else ""
        missing=str(folder/"missing.parquet")
        query=db.execute(f"""WITH x AS (
            SELECT *,lag(end_minute) OVER (ORDER BY start_minute) AS prev
            FROM read_parquet(?) WHERE start_minute>=? AND end_minute<=?)
            SELECT start_minute,end_minute,open,high,low,close,open_available,
                   observed=expected, m.t IS NOT NULL AND prev<start_minute{extra}
            FROM x LEFT JOIN read_parquet(?) m ON x.prev=m.t{join} ORDER BY start_minute""",
            [str(path),utc(lo),utc(hi),missing]+([missing] if close_quality else []))
        while chunk:=query.fetchmany(8192):
            for t,end,o,h,l,c,available,complete,gap,*quality in chunk:
                bars.append(dict(timestamp=datetime.fromtimestamp(t*60,timezone.utc).isoformat(),
                                 end_exclusive=datetime.fromtimestamp(end*60,timezone.utc).isoformat(),
                                 symbol=folder.name,frame=path.stem,
                                 open=o,high=h,low=l,close=c,open_available=available,
                                 complete=complete,gap_before=gap))
                if close_quality:
                    bars[-1]["missing_close"]=quality[0]
    return bars
