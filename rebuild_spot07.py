"""Separate verified transaction inputs and causal neural tapes. No strategy search."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
from gap_spot07 import *
from prepare07 import HOME,json,LO,HI,ACTIVE_MINUTES
from screen_context import Bar,Series
from screen_tape import compile_tape,Rule,screening_venue,Tape
from reduce07 import dump
from inputs07 import Prepared

def spot_dir(s,f):
    return OUT/(f'{s}_{f}'+('_v2' if (s,f)==('ETHUSDT','15m') else ''))

def rebuild(s,f):
    proof=json.loads((OUT/'spot_proof.json').read_text())
    for name,h in proof.items():assert sha(OUT/name)==h
    a=Prepared(s).observed('15m').set_index('start_s')
    p=pd.read_csv(OUT/'verified_patch.csv',float_precision='round_trip')
    p=p[p.symbol==s].copy()
    assert len(p)==5
    p.index=p.t*60
    fields=['o','h','l','c','base','quote','trades','buy_base','buy_quote']
    a=a[fields].copy()
    for i,r in p.iterrows():
        a.loc[i]=[r.o,r.h,r.l,r.c,r.volume,r.turnover,r.trades,r.buy,r.buy_quote]
    a=a.sort_index()
    a=a[a.trades>0].copy()
    assert len(a)==(HI-LO)//900-94
    a['t']=a.index//60
    # Shortened trading intervals keep coverage warnings even after confirmation.
    # An ordinary final second with no prints is not an interruption.
    # For repaired candles, identify a stop inside the bucket or a
    # truncated source interval. This is a retrospective coverage label.
    events=pd.read_csv(OUT/'spot_days.csv')
    stops=set(events.loc[events.symbol==s,'before_ms']//900000*15)
    evidence=pd.read_csv(OUT/'spot_15m.csv')
    cut=set(evidence.loc[(evidence.symbol==s)&(evidence.status=='truncated'),'t'])
    a['partial']=a.index.isin(p.index[p.t.isin(stops|cut)])
    a['first']=a.t
    a['last']=a.t
    width=ACTIVE_MINUTES[f]
    anchor=4*1440 if f=='1w' else 0
    start=(a.t-anchor)//width*width+anchor
    a=a[(start*60>=LO)&((start+width)*60<=HI)]
    g=a.groupby(start).agg(dict(o='first',h='max',l='min',c='last',base='sum',quote='sum',
          trades='sum',buy_base='sum',buy_quote='sum',first='min',last='max',partial='any',t='size'))
    g.index.name='start'
    g=g.rename(columns={'t':'observed'}).reset_index()
    g['end']=g.start+width
    g['expected']=width
    g['available']=g['first']==g.start
    g['missing_close']=(g['last']+15!=g.end)|g['last'].isin(a.loc[a.partial,'t'])
    g['complete']=(g.observed*15==width)&~g.partial
    g['gap']=g.start.diff()>width
    g['start_s']=g.start*60
    g['end_s']=g.end*60
    g['positive_samples']=g.observed
    old=checked(s,f)
    # Check every unchanged aggregate against the pinned source.
    touched=set((t-anchor)//width*width+anchor for t in pd.read_csv(OUT/'spot_15m.csv').query(
        'symbol==@s and (active==0 or candle_disagrees==1 or status!="checked")').t)
    left,right=[b[~b.start.isin(touched)] for b in (g,old)]
    np.testing.assert_array_equal(left.start,right.start)
    np.testing.assert_allclose(left[['o','h','l','c']],right[['o','h','l','c']],atol=1e-10,rtol=0)
    bars=[Bar(r.start_s,r.end_s,r.o,r.h,r.l,r.c,r.available,r.complete,r.gap,(),r.missing_close)
          for r in g.itertuples()]
    data=Series(s,f,bars)
    g['valid']=[not x for x in data.issues]
    return g,data

def build(s,f):
    dest=spot_dir(s,f)
    dest.mkdir(exist_ok=True)
    file=dest/'bars.csv'
    g,series=rebuild(s,f)
    if (dest/'tape').exists():
        assert file.read_text().splitlines()==g.to_csv(index=False).splitlines()
        t=Tape.load(dest/'tape')
        assert t.meta['reconciled']==sha(file)
        return
    g.to_csv(file,index=False)
    print(s,f,len(g),'compiling',flush=True)
    t=compile_tape({s:series},[Rule(s,'momentum',screening_venue(s))])
    t.bars[:,12]=100000 if s=='BTCUSDT' else 10000
    t.meta['reconciled']=sha(file)
    t.meta['order_increment']=1/t.bars[0,12]
    t.save(dest/'tape')
    print(s,f,'eligible',int(sum(t.bars[:,0]==0)),flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    import sys
    for f in reversed(list(ACTIVE_MINUTES)):
        for s in sys.argv[1:] or ['BTCUSDT','ETHUSDT']:build(s,f)
