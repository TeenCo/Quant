"""Run exact decomposed Seed 5 screen. Use one fixed rule for each of four states."""
import csv, subprocess, time, math
from seed05_features import ROOT,KEYS,SIDE,WIDTHS,np,library,json,digest,freeze
EXE=ROOT.parent/'seed05.exe'
OFF=np.array([0,250,500,750])
TOTAL=math.prod(WIDTHS)


def components(d):
    x=d['votes']
    pnl=d['pnl']
    rules=library()
    rows=np.zeros((2,850,12),dtype='i8')
    masks=[]
    distinct=1
    for g,(off,width) in enumerate(zip(OFF,WIDTHS)):
        ix=np.flatnonzero(d['ok']&(d['state']==g))
        votes=x[ix].T.copy()
        votes=np.vstack([np.zeros((1,len(ix)),bool),votes,~votes[::-1]])
        b=ix*3//len(x)
        pay=pnl[ix].T.copy()
        seen=set()
        for j in range(off,off+width):
            a,c,e=rules[j]
            mask=(votes[a]&votes[c])|((votes[a]|votes[c])&votes[e])
            key=np.packbits(mask).tobytes()
            masks.append(int.from_bytes(key,'little'))
            active=np.flatnonzero(mask)
            cuts=np.searchsorted(b[active],[1,2])
            for s in range(2):
                v=pay[s,active]
                gain=np.maximum(v,0).sum()
                rows[s,j]=[len(v),v[:cuts[0]].sum(),v[cuts[0]:cuts[1]].sum(),v[cuts[1]:].sum(),
                    v.sum(),v.max(initial=0),int(key not in seen),gain,gain-v.sum(),(v>0).sum(),(v<0).sum(),0]
            seen.add(key)
        distinct*=len(seen)
    return rows,masks,distinct


def verify(r,z):
    # Enumerate 25,000 completions directly at 16 fixed left-hand indices.
    right=r[np.arange(25000)//100+500]+r[np.arange(25000)%100+750]
    right[:,5]=np.maximum(r[np.arange(25000)//100+500,5],r[np.arange(25000)%100+750,5])
    for j in np.linspace(0,62499,16,dtype=int):
        a,b=r[j//250],r[250+j%250]
        u=right+a+b
        good=(u[:,0]>=30)&(u[:,4]>np.maximum(right[:,5],max(a[5],b[5])))&((u[:,1:4]>0).sum(1)>=2)
        canonical=good&(u[:,6]==4)
        assert tuple(z[j,:3])==((u[:,4]>0).sum(),good.sum(),canonical.sum())
        assert (z[j,3]==2**32-1 if not canonical.any() else canonical[z[j,3]])


def select(z,masks,n):
    chosen=[]
    for j in (np.arange(62500)*7919+5)%62500:
        k=int(z[j,3])
        if k==2**32-1:
            continue
        ids=(j//250,250+j%250,500+k//100,750+k%100)
        if all(sum((masks[i]^masks[h]).bit_count() for i,h in zip(ids,prev))*100>=12*n for prev in chosen):
            chosen.append(ids)
            if len(chosen)==32:
                break
    return chosen


def run():
    freeze()
    np.testing.assert_array_equal(library(),np.load(ROOT/'library.npy'))
    files=['seed05.py','seed05.rs',EXE,ROOT/'features.json',ROOT/'library.npy']
    reg=ROOT/'screen.json'
    state={str(p):digest(p) for p in files}
    if reg.exists():
        assert json.loads(reg.read_text())==state
    else:
        reg.write_text(json.dumps(state,indent=2))
    for sym,frame in KEYS:
        name=sym+'_'+frame
        path=ROOT/(name+'.npz')
        for _ in range(600):
            if path.exists():
                break
            time.sleep(1)
        with np.load(path) as raw:
            d=dict(raw)
        rows,masks,unique=components(d)
        n=len(d['ok'])
        for s,side in enumerate(SIDE):
            prefix=name+'_'+side
            inp=ROOT/(prefix+'.parts')
            out=ROOT/(prefix+'.counts')
            r=rows[s]
            r[:,:7].tofile(inp)
            if not out.exists():
                subprocess.run([EXE,inp,out],check=True)
            z=np.fromfile(out,dtype='<u4').reshape(62500,4)
            assert np.all(z[:,0]>=z[:,1]) and np.all(z[:,1]>=z[:,2])
            verify(r,z)
            ids=select(z,masks,n)
            avg=sum(r[o:o+w].mean(axis=0) for o,w in zip(OFF,WIDTHS))
            positive,passed,canonical=map(int,z[:,:3].sum(0))
            assert canonical<=unique<=TOTAL
            result=dict(symbol=sym,frame=frame,side=side,n=n,unique=unique,total=TOTAL,positive=positive,
                passed=passed,unique_pass=canonical,kept=len(ids),mean_net=avg[4]/1e10,mean_trades=avg[0],
                mean_cash=n-avg[0],gross_win=avg[7]/1e6,gross_loss=avg[8]/1e6,wins=avg[9],losses=avg[10],
                pf=avg[7]/avg[8] if avg[8] else None,rr=avg[7]*avg[10]/(avg[8]*avg[9]) if avg[8]*avg[9] else None,
                ids=np.asarray(ids,dtype=int).tolist(),feature_hash=digest(path))
            (ROOT/(prefix+'.json')).write_text(json.dumps(result,indent=2))
            print(prefix,unique,passed,canonical,len(ids),flush=True)


if __name__=='__main__':
    run()
