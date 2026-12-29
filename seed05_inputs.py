"""Read verified in-window data through the project loader and cache compact arrays."""
from pathlib import Path
import numpy as np
from parameter_engine import load, FRAMES, seconds
from research_engine import START, STOP
from round03 import SYMS
ROOT=Path('market_data/seed_05')


def extract(sym,frame):
    rows=load(sym,frame)
    x=np.array([[seconds(r['timestamp']),seconds(r['end_exclusive']),r['open'],r['high'],
                 r['low'],r['close'],r['open_available'],r.get('complete',True)] for r in rows])
    assert np.isfinite(x).all() and x[0,0]>=START.timestamp() and x[-1,1]<=STOP.timestamp()
    assert (x[1:,0]>=x[:-1,1]).all() and (x[:,1]>x[:,0]).all()
    assert (x[:,4]>0).all() and (x[:,4]<=x[:,[2,5]].min(1)).all() and (x[:,3]>=x[:,[2,5]].max(1)).all()
    print(sym,frame,len(x),int(x[:,6].sum()),int(x[:,7].sum()),flush=True)
    with (ROOT/f'{sym}_{frame}.npy').open('xb') as f:
        np.save(f,x)


if __name__=='__main__':
    ROOT.mkdir(exist_ok=True)
    for frame in reversed(FRAMES):
        for sym in SYMS:
            if not (ROOT/f'{sym}_{frame}.npy').exists():
                extract(sym,frame)
