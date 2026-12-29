"""Private source preparation. No network, no strategy generation or fills."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from screen_context import SYMBOLS, ACTIVE_MINUTES, load_series, Series

BASE=Path('market_data/pre_seed_06/checked_bars')
HOME=Path('market_data/pre_seed_07')
LO,HI=1604188800,1638316800

def sha(path):
    with open(path,'rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()

def checked(s,f):
    p=BASE/f'{s}_{f}.csv'
    if sha(p)!=json.loads((BASE/f'{s}.json').read_text())['frames'][f]['sha256']:
        raise ValueError(f'Changed checked input {p}')
    a=pd.read_csv(p,float_precision='round_trip')
    assert a.start.min()*60>=LO and a.end.max()*60<=HI and a.start.is_unique
    assert (a.start%15==0).all() and (a.end%15==0).all()
    return a

def align(a,parents):
    # Source timestamps and bar boundaries here are UTC epoch minutes.
    k=np.searchsorted(parents.start,a.t,side='right')-1
    keep=(k>=0)&(a.t.to_numpy()<parents.end.to_numpy()[k])
    return a.loc[keep].assign(parent=k[keep])

def candles(s,paths):
    if s=='AAPL':
        from history_frames import duckdb
        data=duckdb.execute("""select epoch(timestamp)//60 as t,open o,high h,low l,
          close c,volume shares from read_parquet(?) where ticker='AAPL'
          and epoch(timestamp)>=? and epoch(timestamp)<? order by t""",
          [paths,LO,HI]).df()
        data['share_price_proxy']=data.shares*(data.h+data.l+data.c)/3
        cols=['shares','share_price_proxy']
    else:
        cols=['base','quote','trades','buy_base','buy_quote']
        tables=[]
        for path in paths:
            assert sha(path)==Path(path+'.CHECKSUM').read_text().split()[0]
            raw=pd.read_csv(path,header=None)
            assert raw.shape[1]==12 and (raw[0]%900000==0).all()
            x=raw.loc[raw[6]==raw[0]+899999,[0,1,2,3,4,5,7,8,9,10]].copy()
            x.columns=['t','o','h','l','c',*cols]
            x.t=x.t//60000
            assert (x.buy_base<=x.base).all() and (x.buy_quote<=x.quote).all()
            assert (x.trades%1==0).all()
            tables.append(x)
        data=pd.concat(tables,ignore_index=True)
    data['t']=data.t.astype('int64')
    assert np.isfinite(data[cols]).all().all() and (data[cols]>=0).all().all()
    data=align(data,checked(s,'15m')).drop_duplicates('t',keep=False)
    assert data.t.is_monotonic_increasing
    agg={c:'sum' for c in cols}
    agg.update(o='first',h='max',l='min',c='last',t='size')
    a=data.groupby('parent').agg(agg).rename(columns={'t':'observed'})
    a['t']=checked(s,'15m').start
    a['positive_samples']=data.iloc[:,5].gt(0).groupby(data.parent).sum()
    return a.reset_index(drop=True),cols+['positive_samples']

def quotes(paths,dest):
    from history_frames import duckdb
    # Keep ordered observed quotes so exact percentiles and durations can be
    # computed at any allowed resolution without averaging quantiles.
    con=duckdb.connect(config={'threads':2,'memory_limit':'650MB'})
    bars=checked('EURUSD','15m')
    parts=[]
    offset=0
    for path in sorted(paths):
        a=con.execute("""select epoch_ms(timestamp) as ms,bid,ask,bid_volume,ask_volume
          from read_parquet(?,file_row_number=true) where epoch_ms(timestamp)>=?
          and epoch_ms(timestamp)<? order by ms,file_row_number""",[path,LO*1000,HI*1000]).df()
        a['t']=a.ms//60000
        a=align(a,bars).reset_index(drop=True)
        assert np.isfinite(a).all().all() and (a.ask>=a.bid).all() and (a[['bid_volume','ask_volume']]>0).all().all()
        assert a.ms.is_monotonic_increasing and (not parts or a.ms.iloc[0]>=parts[-1].last_ms.iloc[-1])
        fields=['ms','bid','ask','bid_volume','ask_volume']
        np.save(dest/(Path(path).stem+'.npy'),a[fields].to_records(index=False),allow_pickle=False)
        a['event']=np.arange(offset,offset+len(a))
        offset+=len(a)
        g=a.groupby('parent').agg(o=('bid','first'),h=('bid','max'),l=('bid','min'),c=('bid','last'),
           ao=('ask','first'),ah=('ask','max'),al=('ask','min'),ac=('ask','last'),observed=('t','nunique'),
           first_ms=('ms','first'),last_ms=('ms','last'),event_start=('event','min'),updates=('ms','size'),
           bid_size=('bid_volume','last'),ask_size=('ask_volume','last'))
        parts.append(g)
    con.close()
    a=pd.concat(parts)
    assert a.index.is_unique and a.index.is_monotonic_increasing
    prices=['o','h','l','c','ao','ah','al','ac']
    a[prices]=a[prices]/1e5
    a['t']=bars.start
    return a.reset_index(drop=True),['updates']

def prepare(s,root):
    meta=json.loads((BASE/f'{s}.json').read_text())
    paths=list(meta['inputs'])
    assert len(paths)==13 and all(sha(p)==meta['inputs'][p] for p in paths)
    dest=root/s
    dest.mkdir(exist_ok=True,parents=True)
    a,extra=quotes(paths,dest) if s=='EURUSD' else candles(s,paths)
    assert np.array_equal(a.t,checked(s,'15m').start)
    summary={}
    for f in ACTIVE_MINUTES:
        b=checked(s,f)
        x=align(a,b)
        agg=dict(o='first',h='max',l='min',c='last',observed='sum')
        if s=='EURUSD':
            agg.update(ao='first',ah='max',al='min',ac='last',first_ms='first',last_ms='last',
                       event_start='first',bid_size='last',ask_size='last')
        agg.update({k:'sum' for k in extra})
        y=x.groupby('parent').agg(agg)
        assert np.array_equal(y.index,b.index)
        for k in ['o','h','l','c','observed']+(['ao','ah','al','ac'] if s=='EURUSD' else []):
            np.testing.assert_allclose(y[k],b[k],rtol=1e-12,atol=1e-12,err_msg=s+f+k)
        if s=='EURUSD':
            y['event_stop']=y.event_start+y.updates
            assert np.array_equal(y.event_stop,x.assign(stop=x.event_start+x.updates).groupby('parent').stop.last())
        series=Series(s,f,load_series(s,f))
        y['valid']=[not issue for issue in series.issues]
        if s!='EURUSD':y['valid'] &= y.positive_samples.eq(y.observed)
        y['start_s']=b.start*60
        y['end_s']=b.end*60
        y.to_csv(dest/(f+'.csv'),index=False)
        summary[f]={'rows':len(y),'valid':int(y.valid.sum()),'checked_sha256':sha(BASE/f'{s}_{f}.csv')}
    report=dict(symbol=s,frames=summary,inputs=meta['inputs'],source=sha(__file__),
                files={p.name:sha(p) for p in dest.iterdir() if p.suffix in ('.csv','.npy')})
    (dest/'manifest.json').write_text(json.dumps(report,indent=2))
    print(s,summary['15m'],flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    for s in sys.argv[1:] or SYMBOLS:
        if s not in SYMBOLS:raise ValueError(s)
        prepare(s,HOME/'raw')

