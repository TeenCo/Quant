"""Private Round 7 features. No strategy enumeration or model changes."""
import csv,json,sys,gc
from pathlib import Path
import numpy as np
import pandas as pd
from prepare07 import HOME,BASE,sha,SYMBOLS
from features07_price import prices,GROUPS,CAT,N,F
from features07_context import source,context_features,clocks,FRAMES,PEERS,TICKS,lookup

DEST=HOME/'features'
NAMES=sum(GROUPS.values(),[])
IDS=[f'{g}.{i:02}' for g,items in GROUPS.items() for i in range(1,len(items)+1)]
FILES=[CAT,*map(Path,['features07.py','features07_price.py','features07_context.py','prepare07.py',
                      'history_frames.py','screen_context.py','screen_tape.py','timeframes.py','parameter_engine.py'])]
assert len(NAMES)==len(set(NAMES))==366

def dependencies():
    return dict(code={str(p):sha(p) for p in FILES},
        data={f'{s}_{f}':sha(BASE/f'{s}_{f}.csv') for s in SYMBOLS for f in FRAMES},
        ticks={s:TICKS[s] for s in SYMBOLS},pandas=pd.__version__,numpy=np.__version__,fast=F,slow=N)

def eligibility(b):
    # The existing context at i checks i-14 through i-2 inclusive.
    return (b.clean.rolling(13).sum().shift(2)==13).to_numpy()

def decision_matrix(s,f,b):
    # Keep open availability separate so it never enters a historical condition.
    valid=eligibility(b)
    if s=='EURUSD' and f=='1w':valid=np.zeros(len(b),dtype=bool)
    a=np.full((len(b),len(NAMES)),np.nan)
    def insert(data,delay):
        for name,val in data.items():
            a[delay:,NAMES.index(name)]=val.to_numpy()[:len(b)-delay]
    insert(clocks(s,f,b),0)
    price=prices(b,TICKS[s])
    if f!='1w':
        # Completed session variance, not a series of adjacent intraday gaps.
        daily=source(s,'1d')
        k=daily.end.searchsorted(b.end,side='right')-1
        for name,leg in [('overnight variance',daily.o/daily.c.shift()),('intraday variance',daily.c/daily.o)]:
            price[name]=lookup(np.log(leg).rolling(N).var(ddof=0),k)
    else:
        price[['overnight variance','intraday variance']]=np.nan
    insert(price,2)
    del price
    insert(context_features(s,f,b),2)
    a[~valid]=np.nan
    assert not np.isinf(a).any()
    return a,valid

def build(s,f,root,dep):
    b=source(s,f)
    a,valid=decision_matrix(s,f,b)
    folder=root/f'{s}_{f}'
    folder.mkdir(parents=True,exist_ok=True)
    mask=np.isfinite(a)
    ready=valid & b.available.to_numpy()
    # Existing immutable tape is only used to verify clock and regime agreement.
    from screen_tape import Tape,ROOT
    grid=list((ROOT/'grid').glob(f'??_{s}_{f}'))
    if len(grid)!=1:raise ValueError((s,f,grid))
    t=Tape.load(grid[0])
    np.testing.assert_array_equal(t.bars[:,14],b.start*60)
    np.testing.assert_array_equal(t.bars[:,0]==0,ready)
    for code,name in enumerate(GROUPS['P20'][:3],1):
        np.testing.assert_array_equal(a[ready,NAMES.index(name)],t.regimes[ready]==code)
    del t
    arrays=dict(values=a,valid=np.packbits(mask,axis=1,bitorder='little'),
                start_s=b.start.to_numpy()*60,cutoff_s=np.r_[-1,-1,b.end.to_numpy()[:-2]*60],eligible=ready)
    for key,v in arrays.items():np.save(folder/(key+'.npy'),v,allow_pickle=False)
    info=dict(symbol=s,frame=f,rows=len(b),eligible=int(ready.sum()),peers=PEERS[s],
              present=(mask&ready[:,None]).sum(axis=0).tolist(),
              files={key:sha(folder/(key+'.npy')) for key in arrays},dependencies=dep)
    (folder/'manifest.json').write_text(json.dumps(info,indent=2))
    print(s,f,len(b),info['eligible'],np.count_nonzero(info['present']),flush=True)
    return info

def read(s,f,root=DEST,dep=None):
    if s not in SYMBOLS or f not in FRAMES:raise ValueError('Inactive input')
    p=root/f'{s}_{f}'
    info=json.loads((p/'manifest.json').read_text())
    if (info['symbol'],info['frame'])!=(s,f) or info['dependencies']!=(dep or dependencies()):
        raise ValueError('Rebuild stale feature cache')
    result={}
    for key,h in info['files'].items():
        path=p/(key+'.npy')
        if sha(path)!=h:raise ValueError(f'Corrupt {path}')
        result[key]=np.load(path,mmap_mode='r',allow_pickle=False)
    return result

def for_tape(tape,names,root=DEST):
    """Align the requested features to each chronological opening in an existing tape."""
    if len(set(names))!=len(names) or not names:raise ValueError('Specify unique feature names')
    columns=[NAMES.index(n) for n in names]
    data=np.full((len(tape.bars),len(names)),np.nan)
    for k,s in enumerate(tape.meta['symbols']):
        f=tape.meta['frame']
        table=read(s,f,root)
        select=tape.bars[:,15]==k
        bars=tape.bars[select]
        np.testing.assert_array_equal(table['start_s'],bars[:,14])
        b=source(s,f)
        np.testing.assert_allclose(bars[b.clean,3:7],b.loc[b.clean,['o','h','l','c']],rtol=0,atol=0)
        data[select]=table['values'][:,columns]
    return data,np.isfinite(data)

def main(root=DEST):
    dep=dependencies()
    reports=[]
    for f in FRAMES[::-1]:
        for s in SYMBOLS:
            p=root/f'{s}_{f}'/'manifest.json'
            if p.exists() and json.loads(p.read_text())['dependencies']==dep:
                read(s,f,root,dep)
                reports.append(json.loads(p.read_text()))
            else:
                reports.append(build(s,f,root,dep))
            gc.collect()
    with (root/'coverage.csv').open('w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['id','feature','total_valid',*[r['symbol']+'_'+r['frame'] for r in reports]])
        for i,name in enumerate(NAMES):
            counts=[r['present'][i] for r in reports]
            w.writerow([IDS[i],name,sum(counts),*counts])
    print('Zero coverage:',[name for i,name in enumerate(NAMES) if not any(r['present'][i] for r in reports)])

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()

