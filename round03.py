"""Run after rustc -O round03.rs -o round03.exe. Private outputs only."""
from pathlib import Path
import numpy as np
import hashlib, subprocess, json
from parameter_engine import load, native, TICKS, FEE_RATES, seconds

ROOT=Path("market_data/round_03")
SYMS=("AAPL","EURUSD","BTCUSDT","ETHUSDT")
N=18**5
COLS="id family net sharpe dd trades pf ex_best block1_usd block2_usd block3_usd first pass_flag keep".split()

def prepare(sym,side):
    rows=load(sym,"1d")
    bars=np.array([[seconds(r['timestamp'])/60,seconds(r['end_exclusive'])/60,
                    r['open'],r['high'],r['low'],r['close'],r['open_available']] for r in rows])
    assert np.all(bars[1:,0]>=bars[:-1,1])
    votes=[]
    for i in range(32,len(rows)):
        # Skip one whole session between last observation and fill
        t=i-2
        flags=[[],[],[],[],[]]
        for k in range(1,10):
            a=bars[t-k+1]
            flags[0].append(bars[t,5]>bars[t-k,5])
            flags[1].append(bars[t-10,5]>bars[t-10-k,5])
            flags[2].append(a[5]+a[2]>a[3]+a[4])
            flags[3].append((a[3]-a[4])/a[2]>np.mean([(b[3]-b[4])/b[2] for b in bars[t-k-8:t-k+1]]))
            flags[4].append(bars[t-2*k,5]>bars[t-2*k,2])
        votes.append(np.hstack([np.r_[f,np.logical_not(f)] for f in flags]))
    b=bars[32:]
    d=np.zeros((len(b),4));d[:,0]=1
    tick,fee=TICKS[sym],FEE_RATES[sym]
    terms=[[side,tick,fee,1,0,0,0,0]]
    path=native.execute(b,d,terms)[0]
    entry=b[:,2]+side*tick
    exit_price=b[:,5]-side*tick
    np.testing.assert_allclose(path[:,2],b[:,6]*2000/entry*(side*(exit_price-entry)-fee*(entry+exit_price)),atol=1e-10)
    return np.column_stack((b[:,6],path[:,2],votes)),b,terms

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    state={str(p):digest(p) for p in ['round03.rs','round03.py','round03.exe',native.LIB,'market_data/rust_v3/input/sha256']}
    plan=ROOT/'freeze.json'
    if plan.exists():
        assert json.loads(plan.read_text())==state
    else:
        plan.write_text(json.dumps(state,indent=2))
    for sym in SYMS:
        for side in [1,-1]:
            name=sym+('_long' if side==1 else '_short')
            x,_,_=prepare(sym,side)
            inp=ROOT/(name+'.input')
            out=ROOT/(name+'.bin')
            if out.exists():
                assert out.stat().st_size==N*8*len(COLS)
                continue
            x.tofile(inp)
            tmp=out.with_suffix('.partial')
            print(name,flush=True)
            subprocess.run([str(Path('round03.exe').resolve()),inp,tmp,'365' if sym.endswith('USDT') else '252'],check=True)
            assert tmp.stat().st_size==N*8*len(COLS)
            tmp.rename(out)
