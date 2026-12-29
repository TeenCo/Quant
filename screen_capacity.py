"""Report benchmark capacity without extrapolating parallelism or trading outcomes."""
from pathlib import Path
import json,sys
import pandas as pd
from reconcile_screen import CACHE,sha


def report(path):
    frame=pd.read_csv(path/'timing.csv')
    primary=frame.iloc[:24].copy()
    assert len(frame)==29 and len(primary.drop_duplicates(['symbol','frame']))==24
    old=json.loads((path.parent/'engine_check'/'coverage.json').read_text())
    old={(r['symbol'],r['frame']):r['clean_origins'] for r in old}
    primary['previous_origins']=[old[(r.symbol,r.frame)] for r in primary.itertuples()]
    primary['complete']=[json.loads((CACHE/(r.symbol+'.json')).read_text())['frames'][r.frame]['complete'] for r in primary.itertuples()]
    orders=pd.read_csv(path/'order_checks.csv')
    assert len(orders)==frame.trades.sum()
    checks=orders[orders.job<24]
    primary['unverified']=primary.job.map(checks[checks.check.isin(['unverified_inputs','below_reference','exit_filter','exit_reference_uncertain'])].groupby('job').size()).fillna(0).astype(int)
    primary.to_csv(path/'readiness.csv',index=False)
    space=int(json.loads((path/'workload.json').read_text())['free']*.8)
    def rate(sec,size):
        return {str(hours):int(min(hours*3600*.7/sec,space/size)) for hours in [1,8,24]}
    rows=[]
    for name,d in [('24 single-market replays',primary),('1h four-market portfolio',frame.iloc[-3:]),
                   ('1h BTC',frame[frame.job.isin([10,24,25])])]:
        if d is primary:
            sec=d.seconds.sum()
            size=d.bytes.sum()
        else:
            assert d['trades'].nunique()==1 and d['net'].nunique()==1
            sec=d.seconds.max()
            size=d.bytes.max()
        rows.append(dict(workload=name,seconds=sec,bytes=int(size),capacity=rate(sec,size)))
    (path/'capacity.json').write_text(json.dumps(rows,indent=2))
    print(rows)
    print(primary.groupby('frame').previous_origins.sum())
    print(primary.previous_origins.sum(),primary.origins.sum())
    for file in CACHE.glob('*.json'):
        m=json.loads(file.read_text())
        for f,info in m['frames'].items():
            assert info['sha256']==sha(CACHE/f'{file.stem}_{f}.csv')
        for p,h in m['inputs'].items():
            assert sha(Path(p))==h
    (path/'checksums.json').write_text(json.dumps({str(p.relative_to(path)):sha(p)
        for p in path.rglob('*') if p.is_file() and p.name!='checksums.json'},indent=2))


if __name__=='__main__':
    report(CACHE.parent/sys.argv[1])
