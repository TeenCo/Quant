"""Paired, synchronous resampling of a fixed family of net return paths."""
from itertools import combinations
from statistics import NormalDist
import numpy as np


def fdr(p, arbitrary_dependence=True):
    """Benjamini-Yekutieli by default, Benjamini-Hochberg on request."""
    p=np.asarray(p,float)
    if p.ndim!=1 or not len(p) or not np.isfinite(p).all() or (p<0).any() or (p>1).any():
        raise ValueError("Invalid p-values")
    order=np.argsort(p)
    rank=np.arange(1,len(p)+1)
    factor=np.sum(1/rank) if arbitrary_dependence else 1.
    result=np.empty_like(p)
    result[order]=np.minimum.accumulate((p[order]*factor*len(p)/rank)[::-1])[::-1].clip(0,1)
    return result


def deflated(x,sharpe_dispersion,trials):
    """Approximate DSR using per-observation Sharpe, non-excess kurtosis."""
    n=len(x)
    sd=x.std(ddof=1)
    if n<4 or sd<1e-14 or (trials>1 and sharpe_dispersion<=0):
        return None
    normal=NormalDist()
    benchmark=0.
    if trials>1:
        benchmark=sharpe_dispersion*((1-np.euler_gamma)*normal.inv_cdf(1-1/trials)
                    +np.euler_gamma*normal.inv_cdf(1-1/(trials*np.e)))
    sr=x.mean()/sd
    z=(x-x.mean())/x.std()
    variance=1-np.mean(z**3)*sr+(np.mean(z**4)-1)*sr**2/4
    if variance<=0:
        return None
    return normal.cdf((sr-benchmark)*np.sqrt((n-1)/variance))


def pbo(x,blocks=8):
    """Combinatorially symmetric cross-validation, one column per candidate."""
    if blocks<4 or blocks%2 or blocks>14 or len(x)<2*blocks:
        raise ValueError("Need 4–14 even blocks with at least two rows each")
    if x.shape[1]<2:
        return None
    splits=np.array_split(np.arange(len(x)),blocks)
    def score(y):
        sd=y.std(0,ddof=1)
        return np.divide(y.mean(0),sd,out=np.zeros_like(sd),where=sd>1e-14)
    rates=[]
    for group in combinations(range(blocks),blocks//2):
        mask=np.zeros(len(x),bool)
        mask[np.concatenate([splits[i] for i in group])]=True
        train,test=score(x[mask]),score(x[~mask])
        winners=np.flatnonzero(train==train.max())
        mid=np.median(test)
        rates.append(np.mean((test[winners]<mid)+.5*(test[winners]==mid)))
    return float(np.mean(rates))


def indices(rng,n,width,count):
    """Stationary bootstrap with circular continuation and geometric block lengths."""
    fresh=rng.random((count,n))<1/width
    fresh[:,0]=True
    offset=np.arange(n)
    origin=np.maximum.accumulate(np.where(fresh,offset,0),axis=1)
    start=rng.integers(n,size=(count,n))
    return (np.take_along_axis(start,origin,axis=1)+offset-origin)%n


def validate(paths,benchmark=None,*,reps=999,block=5,blocks=8,seed=42,trial_count=None):
    """Common time rows, fixed family. No automatic promotion from these diagnostics."""
    x=np.asarray(paths,dtype=float)
    if x.ndim!=2 or x.shape[1]<1 or not np.isfinite(x).all() or (x<=-1).any():
        raise ValueError("Require finite synchronous simple returns > -1")
    n,k=x.shape
    if reps<99 or not 1<=block<n or not 2*blocks<=n:
        raise ValueError("Insufficient observations, replications or invalid block length")
    benchmark=np.zeros(n) if benchmark is None else np.asarray(benchmark,float)
    if benchmark.shape!=(n,) or not np.isfinite(benchmark).all():
        raise ValueError("Benchmark must cover every date")
    count=k if trial_count is None else trial_count
    if count<k:
        raise ValueError("Never undercount attempted candidates")
    d=x-benchmark[:,None]
    avg=d.mean(0)
    # Reuse the same resampled dates for every rule. Only retain bootstrap means.
    if reps*k>12_000_000 or n*k>12_000_000:
        raise ValueError("Aggregate to a registered candidate family before inference")
    rng=np.random.default_rng(seed)
    means=np.empty((reps,k))
    best=int(avg.argmax())
    drawdowns=np.empty(reps)
    terminal=np.empty(reps)
    chunk=min(128,max(1,1_000_000//n))
    for start in range(0,reps,chunk):
        idx=indices(rng,n,block,min(reps-start,chunk))
        sl=slice(start,start+len(idx))
        weights=np.stack([np.bincount(ii,minlength=n) for ii in idx])
        means[sl]=(weights@d)/n
        wealth=np.cumprod(1+x[idx,best],axis=1)
        drawdowns[sl]=(1-wealth/np.maximum.accumulate(wealth,axis=1).clip(min=1)).max(1)
        terminal[sl]=wealth[:,-1]-1
    null=(means-avg)*np.sqrt(n)
    observed=avg*np.sqrt(n)
    omega=null.std(0,ddof=1)
    active=omega>1e-12
    raw=(1+(null>=observed-1e-13).sum(0))/(reps+1)
    raw[~active]=1.
    # White's least-favourable null and Hansen's consistent recentering.
    rc=float((1+np.sum(null.max(1)>=observed.max()-1e-13))/(reps+1))
    spa=None
    if active.any():
        z=observed[active]/omega[active]
        recenter=np.where(z < -np.sqrt(2*np.log(np.log(n))),z,0.)
        simulated=np.maximum(0,(null[:,active]/omega[active]+recenter).max(1))
        spa=float((1+np.sum(simulated>=max(0.,z.max())-1e-13))/(reps+1))
    sd=d.std(axis=0,ddof=1)
    sr=np.divide(avg,sd,out=np.zeros_like(avg),where=sd>1e-14)
    dispersion=float(sr.std(ddof=1)) if k>1 else 0.
    adjusted=fdr(raw)
    # Include any logged attempts without retained paths as p=1 for FDR only.
    if count>k:
        harmonic=lambda m:sum(1/i for i in range(1,m+1))
        adjusted=(adjusted*(count/k)*harmonic(count)/harmonic(k)).clip(max=1)
    return dict(observations=n,columns=k,attempts=count,replications=reps,block=block,seed=seed,
        global_white_p=rc,global_spa_p=spa,pbo=pbo(d,blocks),
        mean_excess=avg.tolist(),raw_p=raw.tolist(),by_q=adjusted.tolist(),
        dsr=[deflated(col,dispersion,count) for col in d.T],
        mean_excess_ci95=np.quantile(means,[.025,.975],axis=0).T.tolist(),
        bootstrap_winner=best,drawdown_p95=float(np.quantile(drawdowns,.95)),
        terminal_ci95=np.quantile(terminal,[.025,.975]).tolist(),
        loss_probability=float((terminal<0).mean()),coverage_complete=count==k,
        scope="fixed supplied return paths only, conditional on earlier search")
