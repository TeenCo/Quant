"""Verify all IDs, screen flags and retained paths. Export private review files."""
from round03 import *
import csv

def audit(sym,side,writer):
    name=sym+('_long' if side==1 else '_short')
    x,b,terms=prepare(sym,side)
    n=len(x)
    assert (ROOT/(name+'.input')).read_bytes()==x.tobytes()
    data=np.memmap(ROOT/(name+'.bin'),dtype='<f8',mode='r',shape=(N,len(COLS)))
    ids=data[:,0].astype(int)
    assert np.array_equal(ids,(np.arange(N)*774911+307)%N)
    assert np.bincount(ids,minlength=N).min()==1
    passed=(data[:,5]>=30)&(data[:,7]>0)&((data[:,8:11]>0).sum(axis=1)>=2)
    assert np.array_equal(passed,data[:,12])
    first=data[:,11]==1
    keep=data[:,13]==1
    assert np.all((passed&first)[keep])
    masks=[]
    for j in np.union1d(np.where(keep)[0],np.linspace(0,N-1,32,dtype=int)):
        r=data[j]
        digits=ids[j]//18**np.arange(5)%18
        assert r[1]==sum((digits//9)*2**np.arange(5))
        mask=(x[:,2+18*np.arange(5)+digits].sum(axis=1)>=3)&(x[:,0]>0)
        d=np.zeros((n,4));d[:,0]=mask
        path=native.execute(b,d,terms)[0]
        np.testing.assert_array_equal(path[:,0]!=0,mask)
        np.testing.assert_array_equal(path[:,1]!=0,mask)
        pnl=path[:,2]
        equity=np.r_[10000,path[:,5]]
        ret=np.diff(equity)/equity[:-1]
        pf=pnl[pnl>0].sum()/-pnl[pnl<0].sum() if min(pnl)<0 else np.nan
        sr=ret.mean()/ret.std(ddof=1)*np.sqrt(365 if sym.endswith('USDT') else 252) if ret.std()>0 else np.nan
        np.testing.assert_allclose(r[2:11],[equity[-1]/10000-1,sr,max(1-equity/np.maximum.accumulate(equity)),mask.sum(),pf,
            (pnl.sum()-max(0,max(pnl)))/10000,*np.bincount(np.arange(n)*3//n,weights=pnl)],atol=1e-10)
        if keep[j]:
            assert all(np.count_nonzero(m!=mask)*100>=12*n for m in masks)
            masks.append(mask)
            writer.writerow([name,*r.astype(object),*(np.where(digits<9,1,-1)*(digits%9+1)),n-mask.sum(),path[:,3].sum(),path[:,4].sum()])
    k=data[keep]
    assert len(k) and np.bincount(k[:,1].astype(int)).max()<=4
    stats=np.nanmedian(k[:,2:7],axis=0)
    print(name,n,int(first.sum()),int((first&passed).sum()),len(k),len(set(k[:,1])),np.round(stats,6),n-stats[3],flush=True)
    return [int(first.sum()),int((first&passed).sum()),len(k)]

if __name__=='__main__':
    for p,h in json.loads((ROOT/'freeze.json').read_text()).items():
        assert digest(p)==h
    with (ROOT/'review.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['screen',*COLS,'trend','prior','location','range','body','cash','fees','tick_cost'])
        totals=np.sum([audit(s,d,writer) for s in SYMS for d in [1,-1]],axis=0)
    assert totals[0]>=10000000
    print('Totals',totals)
    (ROOT/'checksums.json').write_text(json.dumps({p.name:digest(p) for p in ROOT.iterdir() if p.suffix in ('.csv','.input','.bin')},indent=2))
