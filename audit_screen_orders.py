"""Independent quantity, prior volume-weighted reference and exit feasibility audit."""
import csv,json,sys
from decimal import Decimal
import pandas as pd
import numpy as np
from reference_inputs import MONTHS,LO,HI,OUT
from five_year_fetch import archive
from reconcile_screen import sha

SWITCH=1629957600


def reference(sym):
    # Existing shared raw archives only. No retired timeframes written.
    chunks=[]
    for month in MONTHS:
        path=archive(sym,month)[0]
        assert sha(path)==path.with_suffix('.zip.CHECKSUM').read_text().split()[0]
        q=pd.read_csv(path,header=None,usecols=[0,3,5,6,7])
        q.columns=['time','low','base','end','quote']
        q=q[q.end==q.time+59999]
        chunks.append(q.set_index('time'))
    full=pd.concat(chunks).reindex(np.arange(LO,HI)*60000)
    full.index=full.index//1000
    return (full.quote.rolling(5).sum()/full.base.rolling(5).sum()).shift(1),full.low


def audit(root):
    snap=json.loads((OUT.parent/'spot_rules.json').read_text())
    refs={}
    for info in snap['symbols']:
        sym=info['symbol']
        filters={f['filterType']:f for f in info['filters']}
        assert sym in ('BTCUSDT','ETHUSDT') and info['status']=='TRADING'
        assert Decimal(filters['LOT_SIZE']['stepSize'])==Decimal('0.00001' if sym=='BTCUSDT' else '0.0001')
        assert Decimal(filters['NOTIONAL']['minNotional'])==5 and filters['NOTIONAL']['avgPriceMins']==5
        refs[sym]=reference(sym)
    results=[]
    jobs=list(csv.DictReader((root/'timing.csv').open()))
    assert len(jobs)==29
    for job in jobs:
        path=root/("{:02}_{}_{}".format(int(job['job']),job['symbol'],job['frame']))
        for trade in json.loads((path/'trades.json').read_text()):
            s=trade['symbol']
            a,b=trade['start'],trade['end']
            qty=Decimal(str(trade['units']))
            assert qty>0
            status='size_grid'
            if s in refs:
                vwap,low=refs[s]
                step=Decimal('0.00001' if s=='BTCUSDT' else '0.0001')
                assert trade['side']==1 and qty%(step if a>=SWITCH else step/10)==0
                assert float(qty)*trade['entry']>=10
                entry=vwap.loc[a]*float(qty)
                interval=low.loc[a-300:b-60]
                if not np.isfinite(entry) or interval.isna().any() or trade['suspect']:
                    status='unverified_inputs'
                elif entry<10:
                    status='below_reference'
                elif not trade['exit_size_ok'] or qty%(step if b-1>=SWITCH else step/10):
                    status='exit_filter'
                elif interval.min()*float(qty)<10:
                    status='exit_reference_uncertain'
                else:
                    status='reference_bounds_ok'
            elif s=='AAPL':
                assert trade['side']==1 and qty%1==0
            elif s=='EURUSD':
                assert qty%1000==0
            else:
                raise ValueError(s)
            results.append([job['job'],s,job['frame'],a,b,qty,status])
    with (root/'order_checks.csv').open('w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['job','symbol','frame','entry_utc_s','exit_bar_end_utc_s','qty','check'])
        w.writerows(results)
    df=pd.DataFrame(results)
    print(df[df[0].astype(int)<24].groupby([1,6]).size())
    print('replicates checked:',len(results))

if __name__=='__main__':
    audit(OUT.parent/sys.argv[1])
