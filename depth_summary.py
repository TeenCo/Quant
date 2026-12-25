"""Reconcile completed CRC checks against the requested calendar and transfer manifests."""
from bybit_year import ROOT,START,archive,dt,json,shutil
import statistics

def summarize():
    rows=[json.loads(line) for line in (ROOT/"checks.jsonl").read_text().splitlines()]
    checks={(r["symbol"],r["day"]):r for r in rows}
    assert len(rows)==len(checks)==730
    report={}
    for symbol in ("BTCUSDT","ETHUSDT"):
        days=[]
        for i in range(365):
            date=START+dt.timedelta(days=i)
            path,url=archive(symbol,date)
            meta=json.loads(path.with_suffix(".json").read_text())
            c=checks[symbol,str(date)]
            assert c["crc_ok"] and path.stat().st_size==meta["bytes"]==c["bytes"]
            assert meta["url"]==url and meta["sha256"]==c["sha256"]
            days.append(c)
        summary=dict(days=len(days),bytes=sum(c["bytes"] for c in days),
                     messages=sum(c["messages"] for c in days),
                     snapshots=sum(c["snapshots"] for c in days),
                     max_start_delay_ms=max(c["first_delay_ms"] for c in days),
                     max_end_gap_ms=max(c["last_gap_ms"] for c in days),
                     monthly_median_messages={m:statistics.median(c["messages"] for c in days
                         if c["day"].startswith(m)) for m in sorted({c["day"][:7] for c in days})})
        summary["first_day_above_500k"]=next((c["day"] for c in days if c["messages"]>500000),None)
        summary["shortest_days"]=sorted((c["messages"],c["day"]) for c in days)[:3]
        report[symbol]=summary
    result=dict(completed=len(checks),bytes=sum(c["bytes"] for c in rows),
                failed=[],updated=dt.datetime.now(dt.timezone.utc).isoformat(),verified=report)
    (ROOT/"status.json").write_text(json.dumps(result,indent=2))
    print(result,shutil.disk_usage(ROOT).free)


if __name__=="__main__":
    summarize()
