"""Build private replacement bars solely inside the development period."""
from datetime import datetime,timezone,date
from pathlib import Path
import hashlib,json
import pandas as pd
import numpy as np
from history_frames import sessions,duckdb,FRAMES
from reference_inputs import LO,HI,MONTHS,OUT
from five_year_fetch import archive
from screen_context import SYMBOLS

COLUMNS=['o','h','l','c']
CACHE=OUT.parent/'checked_bars'
CACHE.mkdir(exist_ok=True)


def sha(p):
    with open(p,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def base(sym):
    if sym=='AAPL':
        paths=[OUT/f'AAPL_{m}.parquet' for m in MONTHS]
        df=duckdb.execute("""select epoch(timestamp)//60 as t,open o,high h,low l,close c from read_parquet(?)
              where ticker='AAPL' and epoch(timestamp)>=? and epoch(timestamp)<? order by t""",
              [list(map(str,paths)),LO*60,HI*60]).df()
        return df,paths
    if sym=='EURUSD':
        paths=[archive(sym,m)[0] for m in MONTHS]
        batches=[]
        for path in paths:
            batches.append(duckdb.execute("""with q as (
              select epoch_ms(timestamp) as ms,bid,ask,file_row_number as idx,
              struct_pack(time_ms:=ms,seq:=idx) as ord from read_parquet(?,file_row_number=true)
              where epoch_ms(timestamp)>=? and epoch_ms(timestamp)<?)
              select ms//60000 as t,min(ms) as first_ms,max(ms) as last_ms,
              arg_min(bid,ord)/1e5 as o,max(bid)/1e5 as h,min(bid)/1e5 as l,arg_max(bid,ord)/1e5 as c,
              arg_min(ask,ord)/1e5 as ao,max(ask)/1e5 as ah,min(ask)/1e5 as al,arg_max(ask,ord)/1e5 as ac,
              min(ask-bid) as min_spread from q group by 1 order by 1""",[str(path),LO*60000,HI*60000]).df())
        df=pd.concat(batches,ignore_index=True)
        assert df.min_spread.min()>=0
        return df,paths
    paths=[OUT/f'{sym}-15m-{m}.zip' for m in MONTHS]
    batches=[]
    for p in paths:
        assert sha(p)==Path(str(p)+'.CHECKSUM').read_text().split()[0]
        a=pd.read_csv(p,header=None,usecols=[0,1,2,3,4,6])
        a.columns=['t',*COLUMNS,'end']
        assert (a.t%900000==0).all()
        a=a[a.end==a.t+899999].copy()
        a.t//=60000
        batches.append(a)
    return pd.concat(batches,ignore_index=True),paths


def build(sym):
    df,paths=base(sym)
    step=15 if sym.endswith('USDT') else 1
    slots=pd.DataFrame(sessions(sym),columns=['anchor','duration','week'])
    slots['wend']=(slots.anchor+slots.duration).groupby(slots.week).transform('max')
    slots['wstart']=slots.anchor.groupby(slots.week).transform('min')
    slots['wminutes']=slots.duration.groupby(slots.week).transform('sum')
    slots=slots[(slots.anchor>=LO)&(slots.anchor+slots.duration<=HI)]
    df['t']=df.t.astype('int64')
    df=pd.merge_asof(df,slots,left_on='t',right_on='anchor')
    df=df[df.t<df.anchor+df.duration].copy()
    conflicts=int(df.t.duplicated(keep=False).sum())
    df=df.drop_duplicates(subset=['t'],keep=False)
    assert df.t.is_unique and df.t.is_monotonic_increasing and df.t.between(LO,HI-1).all()
    assert (df.l>0).all() and (df.h>=df[['o','c']].max(axis=1)).all() and (df.l<=df[['o','c']].min(axis=1)).all()
    if sym=='EURUSD':
        df['silence']=(df.first_ms-df.last_ms.shift()).where(df.anchor==df.anchor.shift(),0)
    meta=dict(conflicting_rows=conflicts,inputs={str(p):sha(p) for p in paths},frames={})
    for f,width in FRAMES.items():
        a=df.copy()
        if f=='1w':
            a['start'],a['until'],a['expected']=a.wstart,a.wend,a.wminutes
        elif f=='1d':
            a['start'],a['until'],a['expected']=a.anchor,a.anchor+a.duration,a.duration
        else:
            a['start']=a.anchor+(a.t-a.anchor)//width*width
            a['until']=a.start+width
            a['expected']=width
            a=a[a['until']<=a.anchor+a.duration]
        a=a[(a.start>=LO)&(a['until']<=HI)].copy()
        group=a.groupby('start')
        result=group.agg(end=('until','first'),first=('t','min'),last=('t','max'),expected=('expected','first'),
            observed=('t','size'),o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'))
        result['available']=result['first']==result.index
        result['missing_close']=result['last']+step!=result.end
        result['complete']=result.observed*step==result.expected
        if sym=='EURUSD':
            # Tick feeds record events, not scheduled minute bars. Require endpoints and bound silence.
            result[['ao','ah','al','ac']]=group.agg(ao=('ao','first'),ah=('ah','max'),al=('al','min'),ac=('ac','last'))
            result['max_silence_ms']=group.silence.max()
            result['complete']=result.available & ~result.missing_close & (result.max_silence_ms<=300000)
        # Reconstruct the expected bucket calendar to detect fully absent intervals.
        if f=='1w':
            expected=slots.wstart[(slots.wstart>=LO)&(slots.wend<=HI)].unique()
        elif f=='1d':
            expected=slots.anchor.to_numpy()
        else:
            expected=np.concatenate([np.arange(t,t+length-width+1,width) for t,length in zip(slots.anchor,slots.duration)])
        index=pd.Index(expected).get_indexer(result.index)
        assert min(index)>=0 and (np.diff(index)>0).all()
        result['gap']=np.r_[False,np.diff(index)>1]
        if sym=='AAPL' and f=='1d':
            ref=json.loads((OUT/'daily.json').read_text())['chart']['result'][0]
            dates=pd.to_datetime(ref['timestamp'],unit='s',utc=True).date
            check=pd.DataFrame(ref['indicators']['quote'][0],index=dates)
            day=check.reindex(pd.to_datetime(result.index,unit='m',utc=True).date)
            assert day.close.notna().all()
            errors=abs(result.c.to_numpy()/day.close.to_numpy()-1)
            meta['reference']={'sha256':sha(OUT/'daily.json'),'max_close_bp':float(errors.max()*10000),
                               'median_close_bp':float(np.median(errors)*10000),'dates':len(day)}
            print(meta['reference'],flush=True)
        for col in ['end','first','last','expected']:
            result[col]=result[col].astype('int64')
        result.index=result.index.astype('int64')
        name=CACHE/f'{sym}_{f}.csv'
        result.to_csv(name)
        meta['frames'][f]=dict(rows=len(result),complete=int(result.complete.sum()),missing=int(len(expected)-len(result)),sha256=sha(name))
        print(sym,f,len(result),int(result.complete.sum()),len(expected)-len(result),flush=True)
    (CACHE/f'{sym}.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    import sys
    for s in sys.argv[1:] or SYMBOLS:
        build(s)
