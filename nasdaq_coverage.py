"""Reconcile available historical listing snapshots to regular-session bars.

The union is for data discovery. Never use it as point-in-time membership.
"""
import csv, json, re
from collections import defaultdict
from nasdaq_fetch import ROOT, MONTHS

def listings():
    csv.field_size_limit(2_000_000)
    evidence=defaultdict(list)
    for path in sorted(ROOT.glob('listing_*.csv')):
        date=path.stem[8:]
        with path.open(encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f):
                if row['Symbol'].startswith('File Creation Time:'):
                    continue
                name=row.get('Security Name') or row.get('Name')
                if not name or not row['Symbol'].strip():
                    continue
                if 'Security Name' in row and not re.search(
                    r'common stock|common share|ordinary share|depositary share|deposit[oa]ry receipt|beneficial interest|limited partnership interest|voting share|capital stock',name,re.I):
                    continue
                if re.search(r'\b(ETF|ETN|warrants?|rights|preferred|debentures?|notes|units)\b',name.split(' - ')[-1],re.I):
                    continue
                evidence[row['Symbol'].strip()].append((date,name))
    for path in sorted(ROOT.glob('finance_*')):
        year=path.name[8:12]
        size={'2021':20320825,'2022':22478266,'2023':82856202,'2024':82916429}[year]
        if path.stat().st_size!=size:
            path=ROOT/f'{year}_finance.download'
            if not path.exists() or path.stat().st_size!=size:
                raise ValueError(f'Incomplete {year} listing file')
        with path.open(encoding='utf-8-sig',newline='') as f:
            rows=(((k,v) for k,v in json.load(f).items()) if path.suffix=='.json'
                  else ((r['symbol'],r) for r in csv.DictReader(f)))
            for s,r in rows:
                if r.get('exchange') in {'NMS','NGM','NCM'}:
                    evidence[s].append((year,r.get('name') or r.get('long_name') or r.get('short_name')))
    return evidence

def summarize():
    evidence=listings()
    observed=defaultdict(dict)
    months=[]
    for month in MONTHS:
        p=ROOT/'regular'/(month+'.csv')
        if not p.exists():
            continue
        months.append(month)
        with p.open(encoding='utf8') as f:
            for row in csv.DictReader(f):
                observed[row['ticker']][month]=int(row['minutes'])
    with (ROOT/'coverage.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.writer(f)
        writer.writerow(['ticker','latest_snapshot_name','snapshot_evidence','months','minutes',*months])
        for s in sorted(evidence):
            entries=sorted(evidence[s])
            counts=observed.get(s,{})
            writer.writerow([s,entries[-1][1],' '.join(x[0] for x in entries),len(counts),
                             sum(counts.values()),*(counts.get(m,0) for m in months)])
    matched=set(evidence)&set(observed)
    stats=dict(months=len(months),candidates=len(evidence),matched=len(matched),
               all_60=sum(len(observed[s])==60 for s in matched),
               minutes=sum(sum(observed[s].values()) for s in matched),
               at_least_473589=sum(sum(observed[s].values())>=473589 for s in matched),
               aapl=sum(observed['AAPL'].values()))
    print(stats)
    (ROOT/'status.json').write_text(json.dumps(stats,indent=2))

if __name__=='__main__':
    summarize()
