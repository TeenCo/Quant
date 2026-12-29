"""Seed 5 causal features, neural sizing and fixed regime rule library."""
import json, hashlib
import numpy as np
from itertools import combinations, product
from seed05_inputs import ROOT, SYMS, FRAMES
from session_network import forecast
from parameter_engine import TICKS,FEE_RATES

WIDTHS=(250,250,250,100)
KEYS=[(s,f) for f in reversed(FRAMES) for s in SYMS]
SIDE=['long','short']


def digest(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def library():
    # Three independent signed inputs per majority rule.
    universe=np.array([[a*i,b*j,c*k] for a,b,c in combinations(range(1,25),3)
                       for i,j,k in product([-1,1],repeat=3)])
    return np.random.default_rng(5).permutation(universe)[:sum(WIDTHS)]


def features(b):
    o,h,l,c=b[:,2:6].T
    t=np.arange(8,len(b))-2
    rng=(h-l)/o
    move=np.r_[0,np.diff(c)/c[:-1]]
    state=2*(move[t]>0).astype(int)+(rng[t]>rng[t-1])
    votes=[]
    for k in range(1,7):
        i=t-k+1
        votes.extend([c[i]>o[i],2*c[i]>h[i]+l[i],move[i]>0,rng[i]>rng[i-1]])
    x=np.column_stack(votes)
    risk=np.mean([rng[t-j] for j in range(6)],axis=0)
    return state,x,risk


def size(p,risk,annual):
    # Pre-trade notional. Full participation would budget $500k turnover per year.
    limit=np.minimum(min(2000.,500000./annual),25./np.maximum(risk,1e-10))
    return limit[:,None]*(.25+.75*p[:,:2])


def build(sym,frame,b):
    state,x,risk=features(b)
    ok=b[8:,6].astype(bool)
    direction=np.array([1.,-1.])
    tick=TICKS[sym]
    entry=b[8:,2,None]+direction*tick
    exit_price=b[8:,5,None]-direction*tick
    net=(direction*(exit_price-entry)-FEE_RATES[sym]*(entry+exit_price))/entry
    p,base,hist=forecast(x*2.-1.,ok,*net.T)
    days=365 if sym.endswith('USDT') else 252
    minutes=390 if sym=='AAPL' else 1440
    annual={'1w':52,'1d':days,'4h':days*(minutes//240),'1h':days*(minutes//60),
            '30m':days*(minutes//30),'15m':days*(minutes//15),'5m':days*(minutes//5),'1m':days*minutes}[frame]
    notional=size(p,risk,annual)
    pnl=np.rint(net*notional*1e6).astype(np.int64)
    assert np.all(notional<=2000) and np.all(notional*risk[:,None]<=25.000001)
    assert np.all(pnl[ok].clip(max=0).sum(axis=0)>-10000*1e6)
    return dict(state=state,votes=x,ok=ok,annual=annual,notional=notional,pnl=pnl,
                p=p,base=base,hist=hist,risk=risk)


def freeze():
    paths=[ROOT/f'{s}_{f}.npy' for s,f in KEYS]+['seed05_inputs.py','seed05_features.py','session_network.py']
    plan=dict(seed=5,widths=WIDTHS,groups=len(KEYS)*2,minimum_trades=30,minimum_positive_blocks=2,
              drop_best=True,review_limit=32,distance=.12,hashes={str(p):digest(p) for p in paths})
    path=ROOT/'features.json'
    if path.exists():
        assert json.loads(path.read_text())==json.loads(json.dumps(plan))
    else:
        path.write_text(json.dumps(plan,indent=2))
        np.save(ROOT/'library.npy',library())


if __name__=='__main__':
    freeze()
    for sym,frame in KEYS:
        path=ROOT/f'{sym}_{frame}.npz'
        if path.exists():
            continue
        b=np.load(path.with_suffix('.npy'))
        d=build(sym,frame,b)
        np.savez(path,**d)
        print(sym,frame,len(b),flush=True)
