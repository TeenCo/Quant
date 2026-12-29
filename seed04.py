"""Seed 4 fixed 100M screen. No score-driven selection or feedback."""
from pathlib import Path
import math, json, subprocess, hashlib
import numpy as np
from round03 import SYMS, prepare, native
from forecast_screen import sessions, FIELDS

ROOT=Path("market_data/seed_04")
EXE=Path("market_data/seed04.exe")
N=12_500_000
STRIDE=2654435761
COLS="net sharpe dd trades pf ex_best positive_blocks flags scored family".split()+FIELDS
DT=np.dtype([("id","<u4"),("side","<f4",(2,16))])


def digest(p):
    with open(p,"rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def inputs(sym):
    a,bars,_=prepare(sym,1)
    b,_,_=prepare(sym,-1)
    old,_,_=sessions(sym)
    # Fetch warmup bars only from the same verified daily input.
    from parameter_engine import load
    data=load(sym,"1d")
    extra=[]
    for i in range(32,len(data)):
        t=i-2
        location=[]
        expansion=[]
        for k in range(1,10):
            j=t-9-k
            r=data[j]
            location.append(2*r["close"]>r["high"]+r["low"])
            def size(h):
                return abs(data[h]["close"]/data[h-1]["close"]-1)
            expansion.append(size(t-k+1)>size(t-k))
        extra.append(np.r_[location,np.logical_not(location),expansion,np.logical_not(expansion)])
    ok=a[:,0].astype(bool)
    use=ok & (np.r_[0,0,np.cumsum(ok)[:-2]]>=30)
    np.testing.assert_array_equal(old[:,:90],a[use,2:])
    scores=np.zeros((len(a),12))
    scores[use]=old[:,90:]
    x=np.column_stack((a[:,2:],extra,ok,a[:,1],b[:,1],use,scores))
    assert x.shape==(len(bars),142) and np.isfinite(x).all()
    return x


def run():
    assert math.gcd(STRIDE,18**7)==1 and N<=18**7
    ROOT.mkdir(exist_ok=True)
    files=['seed04.py','seed04.rs',EXE,'round03.py','forecast_screen.py','session_network.py',
           'parameter_engine.py',native.LIB,'market_data/rust_v3/input/sha256']
    plan=dict(seed=4,paired_per_market=N,stride=STRIDE,symbols=list(SYMS),columns=COLS,
              hashes={str(p):digest(p) for p in files})
    reg=ROOT/'registration.json'
    if reg.exists():
        assert json.loads(reg.read_text())==plan
    else:
        reg.write_text(json.dumps(plan,indent=2))
    for sym in SYMS:
        print(sym,flush=True)
        x=inputs(sym)
        inp=ROOT/(sym+'.input')
        out=ROOT/(sym+'.bin')
        if out.exists():
            assert inp.read_bytes()==x.tobytes() and out.stat().st_size==N*DT.itemsize
            continue
        x.tofile(inp)
        tmp=out.with_suffix('.partial')
        subprocess.run([EXE,inp,tmp,'365' if sym.endswith('USDT') else '252'],check=True)
        assert tmp.stat().st_size==N*DT.itemsize
        tmp.rename(out)


if __name__=='__main__':
    run()
