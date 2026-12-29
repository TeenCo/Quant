"""Private V01..V06 cache, joined to the original 366 by opening timestamp."""
import csv,json
from pathlib import Path
import numpy as np
import pandas as pd
import features07 as base
from features07_context import source,session_for,FRAMES
from features07_price import div,flag,ema,slope,run,windows,N,F
from inputs07 import Prepared
from prepare07 import HOME,sha,SYMBOLS

ROOT=HOME/'flow'
G={g['id']:g['items'] for g in json.loads(base.CAT.read_text())['groups'] if g['id'].startswith('V')}
V=sum(G.values(),[])
VID=[f'{g}.{i:02}' for g,items in G.items() for i in range(1,len(items)+1)]
NAMES=base.NAMES+V
IDS=base.IDS+VID
assert len(set(NAMES))==len(set(IDS))==437

def ratio(a,b):
    return a/b if b>0 else np.nan

def quote_stats(q,end_ms):
    """Use only the half-open slice supplied for this completed bar."""
    ms=q['ms']
    assert len(ms) and ms[-1]<end_ms
    bid,ask=q['bid'].astype(float),q['ask'].astype(float)
    bv,av=q['bid_volume'].astype(float),q['ask_volume'].astype(float)
    spread=(ask-bid)/1e5
    dt=np.diff(ms)/1000.
    # Do not backfill before the first quote, or project a stale quote past 300s.
    weights=np.minimum(np.r_[dt,(end_ms-ms[-1])/1000.],300.)
    adjacent=dt<=300.
    mb=np.diff(bid)
    ma=np.diff(ask)
    moves=np.sign(mb+ma)
    turns=(moves[1:]*moves[:-1]<0)&adjacent[1:]&adjacent[:-1]
    changes=(moves[1:]!=0)&(moves[:-1]!=0)&adjacent[1:]&adjacent[:-1]
    # Recovery from the first widening until a return to the previous spread.
    recovery=np.nan
    widen=np.flatnonzero((np.diff(spread)>0)&adjacent)
    if len(widen):
        i=widen[0]
        hits=np.flatnonzero(spread[i+1:]<=spread[i])
        if len(hits):
            j=i+1+hits[0]
            if adjacent[i:j].all():recovery=(ms[j]-ms[i+1])/1000.
    size=bv+av
    imbalance=(bv-av)/size
    micro=(bid[-1]*av[-1]+ask[-1]*bv[-1])/size[-1]/1e5
    depletion=(np.maximum(-np.diff(bv),0)*(mb==0)+np.maximum(-np.diff(av),0)*(ma==0))
    med,tail=np.quantile(spread,[.5,.95])
    total=weights.sum()
    return [dt.mean() if len(dt) else np.nan,dt.std() if len(dt) else np.nan,
        dt.max() if len(dt) else np.nan,np.sum((moves!=0)&adjacent),
        np.sum((mb!=0)&adjacent),np.sum((ma!=0)&adjacent),ratio(weights@spread,total),
        med,tail,np.mean(spread==0),recovery,ratio(turns.sum(),changes.sum()),
        bv[-1],av[-1],size[-1],imbalance[-1],bv[-1]/av[-1],size[-1]-size[0],
        micro,micro-(bid[-1]+ask[-1])/2e5,
        ratio(np.sum((imbalance[1:]*imbalance[:-1]>0)&adjacent),adjacent.sum()),
        ratio(weights@imbalance,total),depletion[adjacent].sum()]

def quotes(prep,d):
    result=np.full((len(d),25),np.nan)
    for i,r in enumerate(d.itertuples()):
        if not r.valid:continue
        q=prep.quote_slice(r.event_start,r.event_stop)
        secs=r.end_s-r.start_s
        v=quote_stats(q,r.end_s*1000)
        v[4]/=secs
        v[5]/=secs
        result[i]=[r.updates,r.updates/secs,*v]
    return pd.DataFrame(result,columns=G['V05']+G['V06'])

def weighted_bins(c,v):
    """Eight equally spaced close-price bins in the trailing window."""
    a=windows(c)
    z=windows(v)
    valid=np.isfinite(a).all(1)&np.isfinite(z).all(1)
    lo=a[valid].min(1)
    width=np.ptp(a[valid],axis=1)/8
    bins=np.minimum(7,((a[valid]-lo[:,None])/np.where(width==0,1,width)[:,None]).astype(int))
    mass=np.zeros((len(lo),8))
    np.add.at(mass,(np.arange(len(lo))[:,None],bins),z[valid])
    out=np.full((len(c),2),np.nan)
    out[valid,0]=mass[np.arange(len(lo)),bins[:,-1]]
    out[valid,1]=a[valid,-1]-lo-(mass.argmax(1)+.5)*width
    return out.T

def volume(s,f,d,b):
    result={}
    def put(key,*xs):
        result.update(zip(G[key],xs,strict=True))
    ok=d.valid & b.clean
    missing=pd.Series(np.nan,index=d.index)
    v=(d.shares if s=='AAPL' else d.base).where(ok)
    turnover=(d.share_price_proxy if s=='AAPL' else d.quote).where(ok)
    c,h,l=[b[k].where(ok) for k in ('c','h','l')]
    typical=(h+l+c)/3
    q=session_for(s,b)
    slot=b.start-q.anchor
    def cumulative(y):return y.groupby(y.isna().cumsum()).cumsum()
    def grouped(y,groups):
        clean=ok.groupby(groups).cummin()
        return y.groupby(groups).cumsum().where(clean)
    avg=v.shift().rolling(N).mean()
    same=v.groupby(slot).transform(lambda a:a.shift().rolling(F).mean())
    session=grouped(v,q.anchor) if f!='1w' else missing
    put('V01',v if s!='AAPL' else missing,v if s=='AAPL' else missing,
        turnover if s!='AAPL' else missing,turnover,v.diff(),div(v,avg),div(v,same),
        v.rolling(N).rank(pct=True),div(v-avg,v.shift().rolling(N).std()),slope(v),
        run(flag(v>2*avg,v,avg)),session)
    def total(y):return y.rolling(N).sum()
    vw=div(total(turnover),total(v))
    anchor=q.month if f=='1w' else q.week
    anchored=div(grouped(turnover,anchor),grouped(v,anchor))
    sv=div(grouped(turnover,q.anchor),session)
    band=np.sqrt((div(total(c*c*v),total(v))-2*vw*div(total(c*v),total(v))+vw*vw).clip(lower=0))
    r=c/c.shift()-1
    put('V02',vw,sv,anchored,c-vw,slope(vw),2*band,div(total(c*v),total(v)),div(total(r*v),total(v)),
        *weighted_bins(c,v))
    obv=cumulative(np.sign(c.diff())*v)
    flow=typical*v
    change=typical.diff()
    plus=total(flow*flag(change>0,change))
    minus=total(flow*flag(change<0,change))
    money=v*div(2*c-h-l,h-l)
    ad=cumulative(money)
    high=h.shift().rolling(N).max()
    low=l.shift().rolling(N).min()
    br=flag(c>high,c,high)-flag(c<low,c,low)
    put('V03',obv,100*div(plus,plus+minus),ad,div(total(money),total(v)),ema(ad,F)-ema(ad,N),
        cumulative(v*r),c.diff()*v,div(((h+l)/2).diff()*(h-l),v),
        r.rolling(N).corr(v),br*flag(v>avg,v,avg),np.sign(slope(c))-np.sign(slope(v)),div(r.abs(),turnover))
    if s!='AAPL':
        trades=d.trades.where(ok)
        buy=d.buy_base.where(ok)
        signed=2*buy-v
        put('V04',trades,trades/(d.end_s-d.start_s),div(v,trades),div(turnover,trades),
            div(buy,v),div(d.buy_quote.where(ok),turnover),v-buy,signed,cumulative(signed),
            flag(signed*signed.shift()>0,signed,signed.shift()).rolling(N).mean(),
            np.sign(c.diff(F))-np.sign(signed.rolling(F).sum()),div(c.diff(),signed))
    return pd.DataFrame(result)

def compute(prep,s,f):
    b=source(s,f)
    d=prep.observed(f)
    obs=quotes(prep,d) if s=='EURUSD' else volume(s,f,d,b)
    values=obs.reindex(columns=V).shift(2).to_numpy(dtype=float,copy=True)
    values[~base.eligibility(b) | ~d.valid.shift(2,fill_value=False).to_numpy()]=np.nan
    if s=='EURUSD' and f=='1w':values[:]=np.nan
    assert not np.isinf(values).any()
    return values

def version(s):
    return {str(p):sha(p) for p in (Path(__file__),Path('inputs07.py'),HOME/'raw'/s/'manifest.json',base.CAT)}

def read(s,f,dep=None):
    original=base.read(s,f,dep=dep)
    path=ROOT/f'{s}_{f}'
    meta=json.loads((path/'manifest.json').read_text())
    if (meta['version']!=version(s) or meta['base']!=sha(base.DEST/f'{s}_{f}'/'manifest.json')
        or meta['columns']!=V or meta['sha256']!=sha(path/'values.npy')):
        raise ValueError('Stale or corrupt flow data')
    v=np.load(path/'values.npy',mmap_mode='r',allow_pickle=False)
    if v.shape!=(len(original['start_s']),71):raise ValueError('Invalid shape')
    return original,v

def for_tape(tape,names):
    if not names or len(set(names))!=len(names):raise ValueError('Specify unique names')
    data=np.full((len(tape.bars),len(names)),np.nan)
    old=[i for i,n in enumerate(names) if n in base.NAMES]
    new=[i for i,n in enumerate(names) if n not in base.NAMES]
    prior,_=base.for_tape(tape,[names[i] for i in old] or ['close'])
    if old:data[:,old]=prior
    if new:
        for i,s in enumerate(tape.meta['symbols']):
            _,flow=read(s,tape.meta['frame'])
            data[np.ix_(tape.bars[:,15]==i,new)]=flow[:,[V.index(names[j]) for j in new]]
    return data,np.isfinite(data)

def build():
    dep=base.dependencies()
    coverage={}
    for s in SYMBOLS:
        prep=Prepared(s)
        for f in FRAMES:
            path=ROOT/f'{s}_{f}'
            path.mkdir(parents=True,exist_ok=True)
            a=base.read(s,f,dep=dep)
            v=compute(prep,s,f)
            np.save(path/'values.npy',v,allow_pickle=False)
            meta=dict(version=version(s),base=sha(base.DEST/f'{s}_{f}'/'manifest.json'),
                      columns=V,sha256=sha(path/'values.npy'))
            (path/'manifest.json').write_text(json.dumps(meta,indent=2))
            counts=[]
            for x in (a['values'],v):
                counts.extend((np.isfinite(x)&a['eligible'][:,None]).sum(0).tolist())
            coverage[f'{s}_{f}']=counts
            print(s,f,'additional',np.count_nonzero(counts[366:]),flush=True)
    with (ROOT/'coverage.csv').open('w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['id','feature','total_valid',*coverage])
        for i,name in enumerate(NAMES):
            counts=[a[i] for a in coverage.values()]
            w.writerow([IDS[i],name,sum(counts),*counts])
    print('No support', [n for i,n in enumerate(NAMES) if not any(a[i] for a in coverage.values())])

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    build()
