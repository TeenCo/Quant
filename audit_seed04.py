"""Audit Seed 4 ledgers in bounded chunks and export rule and group diagnostics."""
import csv, json, time
import numpy as np
from seed04 import ROOT,N,DT,STRIDE,COLS,SYMS,inputs,prepare,native,digest
from forecast_screen import FIELDS
from collections import Counter


def audit(sym,review,summary):
    x=inputs(sym)
    assert (ROOT/(sym+'.input')).read_bytes()==x.tobytes()
    n=len(x)
    data=np.memmap(ROOT/(sym+'.bin'),dtype=DT,mode='r',shape=(N,))
    retained=[[],[]]
    counts=np.zeros((2,4),dtype=np.int64)
    nets=np.empty((2,N),np.float32)
    for start in range(0,N,125000):
        z=data[start:start+125000]
        assert np.array_equal(z['id'],(np.arange(start,start+len(z))*STRIDE+4)%18**7)
        for s in range(2):
            r=z['side'][:,s]
            flags=r[:,7].astype('u1')
            first=flags&1!=0
            passed=flags&2!=0
            keep=flags&4!=0
            assert np.all(flags<8) and np.all(first[keep]&passed[keep])
            assert np.array_equal(passed,(r[:,3]>=30)&(r[:,5]>0)&(r[:,6]>=2))
            assert np.all((r[:,8]<=r[:,3])&(r[:,8]>0))
            assert np.isfinite(r[:,10:]).all()
            assert np.all((r[:,10:12]>=0)&(r[:,10:12]<=1))
            nets[s,start:start+len(z)]=np.where(first,r[:,0],np.nan)
            counts[s]+=[first.sum(),(first&passed).sum(),keep.sum(),(first&(r[:,0]>0)).sum()]
            retained[s].extend(start+np.flatnonzero(keep))
    for s,side in enumerate(('long','short')):
        _,bars,terms=prepare(sym,1-2*s)
        masks=[]
        kept=[]
        for i in np.union1d(retained[s],np.linspace(0,N-1,128,dtype=int)):
            rule=int(data[i]['id'])
            row=data[i]['side'][s]
            digits=rule//18**np.arange(7)%18
            family=sum((digits//9)*2**np.arange(7))
            mask=(x[:,126]>0)&(x[:,18*np.arange(7)+digits].sum(1)>=4)
            d=np.zeros((n,4)); d[:,0]=mask
            path=native.execute(bars,d,terms)[0]
            np.testing.assert_array_equal(path[:,0]!=0,mask)
            np.testing.assert_array_equal(path[:,1]!=0,mask)
            pnl=path[:,2]
            eq=np.r_[10000,path[:,5]]
            ret=np.diff(eq)/eq[:-1]
            sr=ret.mean()/ret.std(ddof=1)*np.sqrt(365 if sym.endswith('USDT') else 252)
            pf=pnl[pnl>0].sum()/-pnl[pnl<0].sum() if min(pnl)<0 else np.nan
            blocks=np.bincount(np.arange(n)*3//n,weights=pnl)
            scored=mask&(x[:,129]>0)
            metrics=x[scored,130+6*s:136+6*s].mean(axis=0)
            check=[eq[-1]/10000-1,sr,max(1-eq/np.maximum.accumulate(eq)),mask.sum(),pf,
                (pnl.sum()-max(pnl))/10000,(blocks>0).sum(),row[7],scored.sum(),family,*metrics]
            np.testing.assert_allclose(row,check,rtol=1e-6,atol=1e-8)
            if int(row[7])&4:
                assert all(np.count_nonzero(m!=mask)*100>=12*n for m in masks)
                masks.append(mask)
                kept.append(row)
                review.writerow([sym,side,rule,*row,n-mask.sum(),path[:,3].sum(),path[:,4].sum(),
                    *blocks,*(np.where(digits<9,1,-1)*(digits%9+1))])
        assert len(kept)==counts[s,2] and max(Counter(k[9] for k in kept).values())<=4
        med=np.nanmedian(np.array(kept),axis=0)
        line=[sym,side,*counts[s],np.nanmedian(nets[s]),*med[:5],n-med[3],med[8],*med[10:]]
        print(*line,flush=True)
        summary.writerow(line)


def run():
    for name,h in json.loads((ROOT/'registration.json').read_text())['hashes'].items():
        assert digest(name)==h

    with (ROOT/'review.csv').open('w',newline='') as f,(ROOT/'summary.csv').open('w',newline='') as g:
        review=csv.writer(f)
        summary=csv.writer(g)
        review.writerow(['symbol','side','id',*COLS,'cash','fees','tick_cost','block1','block2','block3',
                         'trend','prior','location','range','body','close_location','move_expansion'])
        summary.writerow(['symbol','side','distinct','flagged','kept','positive','population_net',
                          *COLS[:5],'cash','scored',*FIELDS])
        for sym in SYMS:
            path=ROOT/(sym+'.bin')
            for _ in range(300):
                if path.exists():
                    break
                time.sleep(2)
            assert path.stat().st_size==N*DT.itemsize
            audit(sym,review,summary)
            f.flush()
            g.flush()
    (ROOT/'checksums.json').write_text(json.dumps({p.name:digest(p) for p in ROOT.iterdir()
        if p.name!='checksums.json'},indent=2))


if __name__=='__main__':
    run()
