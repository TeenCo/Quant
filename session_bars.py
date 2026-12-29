"""Fixed winter samples only. All session boundaries below are in UTC."""
import csv
import gzip
import io
import json
import zipfile
from datetime import datetime, timezone
from timeframes import ROOT, DAY, FIELDS, STEPS, ACTIVE_MINUTES, aggregate, checked, stamp


def fx_rows(path):
    with gzip.open(ROOT/path,"rt") as file:
        for r in csv.DictReader(file):
            dt = datetime.strptime(r["DateTime"],"%m/%d/%Y %H:%M:%S.%f").replace(tzinfo=timezone.utc)
            if path == "eurusd-2020-daily.gz":
                if dt.month != 2 or not 2 <= dt.day <= 27 or dt.weekday() in (4,5):
                    continue
            yield (int(dt.timestamp()),*(float(r["Bid"+k.title()]) for k in FIELDS[:4]),0.)


def stocks(interval):
    with zipfile.ZipFile(ROOT/"frd_sample_stock_AAPL.zip") as archive:
        with archive.open(f"AAPL_{interval}_sample.csv") as data:
            for r in csv.DictReader(io.TextIOWrapper(data)):
                dt = datetime.fromisoformat(r["timestamp"])
                if not "2026-12-07" <= dt.date().isoformat() <= "2026-12-18":
                    raise ValueError("Recheck dates, holidays and Eastern offset for changed sample")
                minutes = dt.hour*60 + dt.minute if interval=="1min" else 570
                if 570 <= minutes < 960:
                    t = int(dt.replace(hour=0,minute=0,tzinfo=timezone.utc).timestamp())
                    yield (t+(minutes+300)*60,*(float(r[k]) for k in FIELDS))


def make(folder, source, minutes, days, anchor, duration, fx=False):
    folder.mkdir(parents=True, exist_ok=True)
    minutes = list(checked(minutes,60))
    days = list(checked(days,60))
    report = dict(source=source, anchor_seconds=anchor, session_seconds=duration, frames={},
                  gaps=[[stamp(a[0]+60),stamp(b[0])] for a,b in zip(minutes,minutes[1:])
                        if b[0]-a[0]>60 and (a[0]-anchor)//DAY==(b[0]-anchor)//DAY])
    def write(frame, bars):
        with (folder/(frame+".csv")).open("w",newline="") as file:
            out = csv.writer(file)
            out.writerow(["timestamp","end_exclusive",*FIELDS])
            count = 0
            for start,end,o,h,l,c,v in bars:
                out.writerow([stamp(start),stamp(end),o,h,l,c,None if fx else v])
                count += 1
            report["frames"][frame] = count
    for frame,step in STEPS.items():
        if frame in ACTIVE_MINUTES and step < DAY:
            shifted = ((t-anchor,*values) for t,*values in minutes)
            write(frame, ((t+anchor,end+anchor,*values) for t,end,*values in aggregate(shifted,60,frame)))
    write("1d", ((t,t+duration,*values) for t,*values in days))
    weeks = []
    for i in range(0,len(days),5):
        group = days[i:i+5]
        start = group[0][0]
        if (datetime.fromtimestamp(start,timezone.utc).weekday() != (6 if fx else 0)
                or [r[0] for r in group] != [start+j*DAY for j in range(5)]):
            raise ValueError("Missing or irregular session")
        weeks.append((start,group[-1][0]+duration,group[0][1],max(r[2] for r in group),
                      min(r[3] for r in group),group[-1][4],sum(r[5] for r in group)))
    write("1w",weeks)
    (folder/"manifest.json").write_text(json.dumps(report,indent=2))
    print(folder,report["frames"],len(report["gaps"]),flush=True)


if __name__ == "__main__":
    make(ROOT/"fxcm"/"EURUSD","FXCM bid, 2020 week 6 minutes and February D1",
         fx_rows("eurusd.gz"),fx_rows("eurusd-2020-daily.gz"),22*3600,DAY,True)
    make(ROOT/"firstrate"/"AAPL","FirstRate Data split-adjusted regular hours and vendor daily",
         stocks("1min"),stocks("1day"),870*60,390*60)
