"""Bounded in-process Rust calls. Python owns contiguous buffers throughout each call."""
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np
from neural_supervisor import NeuralNetwork

REASONS=("flat","hold","signal","gap_stop","gap_target","stop","target","time")
LIB=Path(__file__).resolve().parent/"engine_rs/target/release"/(
    "quant_native.dll" if sys.platform=="win32" else "libquant_native.dylib" if sys.platform=="darwin" else "libquant_native.so")


@lru_cache(None)
def library():
    lib=ct.CDLL(str(LIB))
    size=ct.c_size_t
    array=np.ctypeslib.ndpointer(np.float64,flags=("C_CONTIGUOUS","ALIGNED"))
    lib.quant_roll.argtypes=[size,size,size,array,array]
    lib.quant_smooth.argtypes=[size,size,size,array,array,array]
    lib.quant_batch_v5.argtypes=[size,size,size,array,array,array,array]
    lib.quant_screen.argtypes=lib.quant_batch_v5.argtypes
    lib.quant_net.argtypes=[size,size,array,array,array]
    return lib


def floats(x):
    return np.require(x,dtype=np.float64,requirements=("C","A"))


def roll(x,width,mode):
    x=floats(x)
    out=np.empty_like(x)
    if x.ndim!=1 or width<1 or library().quant_roll(x.size,width,mode,x,out):
        raise ValueError("Invalid rolling operation")
    return out


def smooth(x,width,mode,weights=None):
    x=floats(x)
    if not 3<=width<=1_000_000 or x.ndim!=1:
        raise ValueError("Invalid smoothing shape")
    weights=np.zeros(width) if weights is None else floats(weights)
    out=np.empty_like(x)
    if weights.shape!=(width,) or library().quant_smooth(len(x),width,mode,x,weights,out):
        raise ValueError("Invalid smoother")
    return out


def execute(bars,decisions,terms,workers=4):
    bars,decisions,terms=map(floats,(bars,decisions,terms))
    n,k=len(bars),len(terms)
    if bars.shape!=(n,7) or decisions.shape!=(n,4) or terms.shape!=(k,8) or n*k>2_000_000:
        raise ValueError("Invalid batch shape or more than 2M bar-candidates per chunk")
    if not all(np.isfinite(x).all() for x in (bars,decisions,terms)):
        raise ValueError("Nonfinite native input")
    out=np.empty((k,n,7))
    if library().quant_batch_v5(n,k,workers,bars,decisions,terms,out):
        raise ValueError("Rust rejected candidate, bar interval or equity path")
    return out


class NativeNetwork(NeuralNetwork):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.weights=np.concatenate([a.ravel() for a in self.params])
        if self.weights.shape!=(19012,):
            raise ValueError("Expected V4 96-96-96-4 network")
        start=0
        for j,p in enumerate(self.params):
            self.params[j]=self.weights[start:start+p.size].reshape(p.shape)
            start+=p.size

    def _run(self,x,epochs=0):
        x=floats(x)
        if x.ndim!=2 or x.shape[1]!=(100 if epochs else 96):
            raise ValueError("Invalid training width")
        y=np.empty((len(x),4))
        if library().quant_net(len(x),epochs,self.weights,x,y):
            raise ValueError("Rust network failure")
        return y

    def predict(self,rules):
        return self._run(self.encoder(rules))

    def fit(self,rows,epochs=50):
        rows=[r for r in rows if r["eligible"]]
        if len(rows)<2:
            return dict(samples=len(rows),epochs=0)
        x=self.encoder([r["rule"] for r in rows])
        y=np.array([[r[m] for m in self.metrics] for r in rows],float)
        y[:,1]*=-1
        targets=(y-y.mean(0))/y.std(0).clip(1e-8)
        before=float(np.mean((self._run(x)-targets)**2))
        self._run(np.column_stack([x,y]),epochs)
        return dict(samples=len(rows),epochs=epochs,mse_before=before,
                    mse_after=float(np.mean((self._run(x)-targets)**2)))
