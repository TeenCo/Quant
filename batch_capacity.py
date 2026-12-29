"""Capacity arithmetic only. Repeated benchmark loads are never summed as new strategies."""
from pathlib import Path
import csv,math,json,shutil
from batch_replay import ROOT

def generate():
    data=json.loads((ROOT/'sustained/timing.json').read_text())
    with (ROOT/'grid/timing.csv').open() as fp:
        grid=list(csv.DictReader(fp))
    assert len(set((x['symbol'],x['frame']) for x in grid))==len(grid)==24
    free=shutil.disk_usage(ROOT).free
    rows=[]
    def add(name,n,setup,seconds,quantity):
        # 25 bytes allows 1 byte/row for amortized chunk overhead on large jobs.
        hourly=.7*3600/seconds
        cap=math.floor(.8*free/(25*n))
        rows.append(dict(workload=name,measurement=quantity,setup_seconds=round(setup,4),
            seconds_per_set=seconds,sets_per_hour=int(hourly),
            sets_per_day=min(cap,math.floor((86400*.7-setup)/seconds)),max_sets_by_disk=cap,
            hours_billion_cell_evaluations=(setup+seconds*1e9/n)/.7/3600,
            hours_billion_sets=(setup+seconds*1e9)/.7/3600,cells_per_set=n))
    for d,sec in zip(data,[.450882,12.43134,35.46691]):
        add(d['tape'],1,sec,1/d['per_second'],d['rows'])
    for f in ['15m','30m','1h','4h','1d','1w','all','30plus_fixture']:
        sample=[r for r in grid if f=='all' or f==r['frame'] or (f=='30plus_fixture' and int(r['trades'])>=30)]
        sec=sum(1/float(r['per_second']) for r in sample)
        build=sum(float(r['tape_seconds']) for r in sample)
        add(f,len(sample),build,sec,min(int(r['synthetic_count']) for r in sample))
    with (ROOT/'capacity.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print({k:sum(int(r[k]) for r in grid) for k in ('signals','trades','marks')},free)
    for r in rows:
        print(r['workload'],r['sets_per_day'],round(r['hours_billion_cell_evaluations'],2))
if __name__=='__main__':generate()
