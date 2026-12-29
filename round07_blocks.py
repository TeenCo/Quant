"""Round 7 circular block maxima with a conservative bound and dense refinement."""
from functools import lru_cache
import ctypes as ct
from pathlib import Path
import numpy as np
from register_inference07 import DAYS, B, starts, weights, LENGTHS
from round07_family import reduce_part as dense

HOME = Path('market_data/pre_seed_07/blocks_v1')
LIB = HOME/'blocks.dll'


@lru_cache(None)
def kernel():
    fn = ct.CDLL(str(LIB.resolve())).bounds
    fn.argtypes = [ct.c_void_p]*3+[ct.c_size_t]*4+[ct.c_void_p]*3
    fn.restype = ct.c_int
    return fn


def parameters(x,length):
    # Match the registered centering and standard error operation by operation.
    mean = x.mean(axis=1)
    z = x-mean[:,None]
    cs = np.cumsum(np.column_stack((np.zeros(len(z)),z,z[:,:length])),axis=1)
    q,r = divmod(DAYS,length)
    full = cs[:,length:length+DAYS]-cs[:,:DAYS]
    rem = cs[:,r:r+DAYS]-cs[:,:DAYS]
    scale = np.sqrt(q*full.var(axis=1)+rem.var(axis=1))/DAYS
    return mean,z,scale,full,rem


def exact_max(z,den,w,winner,uncertain):
    # On the pinned OpenBLAS build a two-row GEMM has the same reduction order
    # as a full even batch. Keep both dimensions >=2 to avoid switching to GEMV.
    out = np.empty(B)
    order = np.argsort(winner,kind='stable')
    edges = np.r_[0,np.flatnonzero(np.diff(winner[order]))+1,B]
    for lo,hi in zip(edges,edges[1:]):
        cols = order[lo:hi]
        row = winner[cols[0]]
        pair = row & ~1
        selected = w[cols] if len(cols)>1 else w[[cols[0],cols[0]]]
        y = z[pair:pair+2]@selected.T
        out[cols] = y[row-pair,:len(cols)]/den[row]
    if uncertain.any():
        cols = np.flatnonzero(uncertain)
        selected = w[cols] if len(cols)>1 else w[[cols[0],cols[0]]]
        worst = np.full(len(selected),-np.inf)
        for i in range(0,len(z),64):
            y = (z[i:i+64]@selected.T)/den[i:i+64,None]
            np.maximum(worst,y.max(0),out=worst)
        out[cols] = worst[:len(cols)]
    return out


class Reducer:
    def __init__(self):
        self.current = None
        self.fallback = 0
        self.draws = 0
        self.uncertain = 0

    def __call__(self,a,length,w):
        idx = np.flatnonzero(a['status']==0)
        if (len(idx)<64 or length not in LENGTHS or len(idx)>768 or
                a['x'].shape!=(len(a['status']),395) or (DAYS,B)!=(395,9999)):
            return dense(a,length,w)
        if self.current is not w or self.length!=length:
            draws = starts(length)
            if (not np.array_equal(w,weights(draws,length)) or draws.dtype!=np.int32
                    or not draws.flags.c_contiguous or draws.shape!=(B,1+DAYS//length)):
                raise ValueError('Unregistered bootstrap weights')
            self.current,self.length,self.draws_table = w,length,draws
        # A final odd batch may use a different reduction for its last row.
        # Evaluate that entire tail with the registered routine.
        n = len(idx) if len(idx)%2==0 else len(idx)//64*64
        if n<len(idx):
            tail = a['status'].copy()
            tail[idx[:n]] = 5
            result = dense(dict(a,status=tail),length,w)
            result['status'][idx[:n]] = 0
        else:
            # Preserve the frozen NPZ member order as well as array bytes.
            result = dict(observed=np.full(len(a['status']),np.nan),maximum=np.full(B,-np.inf),
                          status=a['status'].copy(),source=a['source'])
        best = np.full(B,-np.inf)
        second = best.copy()
        winner = np.full(B,-1,'i4')
        z = np.empty((n,DAYS))
        den = np.empty(n)
        blocks = np.zeros((2,DAYS,64))
        radius = 0.
        for start in range(0,n,64):
            ids = idx[start:min(n,start+64)]
            k = len(ids)
            sl = slice(start,start+k)
            x = np.asarray(a['x'][ids],float)
            mean,center,scale,full,rem = parameters(x,length)
            if not (np.isfinite(scale)&(scale>0)).all():
                self.fallback += 1
                return dense(a,length,w)
            result['observed'][ids] = mean/scale
            den[sl] = DAYS*scale
            z[sl] = center
            # At most 423 additions per prefix, two prefixes per block and
            # <=57 full blocks plus a remainder. Both dot and block errors
            # fit inside 1e-8 * max(abs(center))/den for ordinary binary64.
            bound = np.max(np.abs(center),axis=1)/den[sl]
            if not np.isfinite(bound).all() or np.max(bound)>1e100 or np.min(den[sl])<1e-200:
                self.fallback += 1
                return dense(a,length,w)
            radius = max(radius,1e-8*bound.max(),1e-90)
            blocks[0,:,:k] = (full/den[sl,None]).T
            blocks[1,:,:k] = (rem/den[sl,None]).T
            if kernel()(blocks[0].ctypes.data,blocks[1].ctypes.data,self.draws_table.ctypes.data,
                        DAYS//length,B,k,start,best.ctypes.data,second.ctypes.data,winner.ctypes.data):
                raise ValueError('Invalid native block inputs')
        if (winner<0).any() or not np.isfinite(best).all():
            raise ValueError('Incomplete block reduction')
        uncertain = best-second<=2*radius
        self.draws += B
        self.uncertain += int(uncertain.sum())
        np.maximum(result['maximum'],exact_max(z,den,w,winner,uncertain),out=result['maximum'])
        return result
