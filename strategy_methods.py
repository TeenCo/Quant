"""Causal transformations and conditional path scenarios for candidate preparation."""
from functools import lru_cache
import numpy as np

FILTERS = ("raw","ema","median","kalman","wavelet","fourier","savgol","pca")
MODELS = ("none","monte_carlo","bootstrap","garch","markov","bayesian","jump_diffusion","copula","hawkes")
BOOK = ("imbalance","wall","flow","withdrawal","absorption","spread_change")


def book_features(bids, asks, previous_bids, previous_asks, buys, sells, depth):
    """Price/quantity ladders, best first. Trades must be aggressor classified."""
    if depth < 1 or min(len(bids),len(asks),len(previous_bids),len(previous_asks)) < depth:
        raise ValueError("Insufficient order-book depth")
    b,a,p,q = [np.asarray(levels[:depth],float) for levels in
               (bids,asks,previous_bids,previous_asks)]
    for x,sign in ((b,-1),(a,1),(p,-1),(q,1)):
        if x.shape!=(depth,2) or not np.isfinite(x).all() or (x<=0).any() or (sign*np.diff(x[:,0])<=0).any():
            raise ValueError("Invalid book")
    if a[0,0]<=b[0,0] or q[0,0]<=p[0,0] or min(buys,sells)<0:
        raise ValueError("Crossed book or negative trade flow")
    def ratio(u,v):
        return (u-v)/max(u+v,1e-12)
    def removed(old,new):
        sizes=dict(new)
        return sum(max(0,size-sizes.get(price,0)) for price,size in old)
    flow=ratio(buys,sells)
    move=abs((a[0,0]+b[0,0])-(p[0,0]+q[0,0]))/2
    spread=a[0,0]-b[0,0]
    return dict(imbalance=ratio(b[:,1].sum(),a[:,1].sum()),
                wall=ratio(b[:,1].max(),a[:,1].max()), flow=flow,
                withdrawal=ratio(removed(q,a),removed(p,b)),
                absorption=-flow/(1+move/spread),
                spread_change=spread/(q[0,0]-p[0,0])-1)


@lru_cache(None)
def endpoint(n):
    x=np.arange(1-n,1,dtype=float)
    return np.linalg.pinv(np.column_stack((x**0,x,x*x)))[0]


def smooth(x,kind,n,other=None):
    if kind=="raw":
        return x
    import native_v4 as native
    if native.LIB.exists() and kind!="pca":
        if kind=="fourier":
            impulse=np.zeros(n)
            impulse[-1]=1.
            weights=np.fft.rfft(impulse)
            weights[max(2,n//6):]=0
            return native.smooth(x,n,4,np.fft.irfft(weights,n=n))
        if kind=="savgol":
            return native.smooth(x,n,4,endpoint(n))
        return native.smooth(x,n,("ema","kalman","median","wavelet").index(kind))
    y=np.full(len(x),np.nan)
    if kind in ("ema","kalman"):
        value=x[0]
        variance=1.
        for i,v in enumerate(x):
            variance+=1/n**2
            gain=2/(n+1) if kind=="ema" else variance/(variance+1)
            value+=gain*(v-value)
            variance*=1-gain
            y[i]=value
        return y
    for i in range(n-1,len(x)):
        s=slice(i+1-n,i+1)
        z=x[s]
        if kind=="median":
            y[i]=np.median(z)
        elif kind=="savgol":
            y[i]=endpoint(n)@z
        elif kind=="fourier":
            freq=np.fft.rfft(z)
            freq[max(2,n//6):]=0
            y[i]=np.fft.irfft(freq,n=n)[-1]
        elif kind=="wavelet":
            # Single-level Haar soft threshold on the last completed pair.
            diff=np.diff(z[::-1])[::2]
            threshold=np.median(abs(diff))*np.sqrt(2*np.log(n))/0.67449
            y[i]=z[-1]+np.clip(z[-2]-z[-1],-threshold,threshold)/2
        elif kind=="pca":
            window=np.column_stack([z]+[a[s] for a in other])
            if not np.isfinite(window).all():
                continue
            mu,sd=window.mean(0),window.std(0).clip(1e-12)
            normalized=(window-mu)/sd
            axis=np.linalg.svd(normalized,full_matrices=False)[2][0]
            y[i]=mu[0]+sd[0]*axis[0]*(normalized[-1]@axis)
        else:
            raise ValueError(kind)
    return y


def scenarios(r,model,paths,horizon,rng,side,stop,target,peer=None):
    """Return log-path diagnostics. Inputs end at the decision close."""
    mu,vol=r.mean(),max(r.std(ddof=1),1e-10)
    std=(r-mu)/vol
    n=len(r)
    price=np.zeros(paths)
    hit=np.zeros(paths,dtype=np.int8)
    state=np.full(paths,r[-1]>0)
    var=np.full(paths,vol**2)
    last=np.full(paths,r[-1])
    intensity=np.full(paths,np.exp(-np.arange(n)/3)@(abs(std[::-1])>1.5))
    if model=="bayesian":
        # Normal returns with unknown drift and scale, Jeffreys prior.
        vol=vol*np.sqrt((n-1)/rng.chisquare(n-1,paths))
        mu=mu+vol*rng.normal(size=paths)/np.sqrt(n)
    if model=="copula":
        # Gaussian rank copula conditioned on the latest observed leader return.
        from statistics import NormalDist
        norm=NormalDist()
        def gaussian(v):
            rank=v.argsort().argsort()
            return np.array([norm.inv_cdf((i+0.5)/len(v)) for i in rank])
        a,b=gaussian(r[1:]),gaussian(peer[:-1])
        rho=np.clip(np.corrcoef(a,b)[0,1],-.99,.99)
        leader=gaussian(peer)[-1]
    if model=="markov":
        signs=r>0
        prob=[(1+signs[1:][signs[:-1]==s].sum())/(2+(signs[:-1]==s).sum()) for s in (False,True)]
    for step in range(horizon):
        z=rng.normal(size=paths)
        if model=="bootstrap":
            inc=rng.choice(r,paths)
        elif model=="garch":
            var=.05*vol**2+.10*(last-mu)**2+.85*var
            inc=mu+np.sqrt(var)*z
        elif model=="markov":
            state=rng.random(paths)<np.where(state,prob[1],prob[0])
            inc=np.where(state,1,-1)*rng.choice(abs(r),paths)
        elif model=="jump_diffusion":
            jumps=rng.poisson(max(.01,np.mean(abs(std)>2)),paths)
            inc=mu+vol*(z+2*np.sqrt(jumps)*rng.normal(size=paths))
        elif model=="hawkes":
            count=rng.poisson(.03+.18*intensity)
            intensity=np.exp(-1/3)*intensity+count
            inc=mu+vol*z*np.sqrt(1+count)
        elif model=="copula":
            g=rho*leader+np.sqrt(1-rho*rho)*z
            inc=np.quantile(r,[norm.cdf(v) for v in g])
            leader=rng.normal(size=paths)
        elif model in ("bayesian","monte_carlo"):
            inc=mu+vol*z
        else:
            raise ValueError(model)
        price+=inc
        last=inc
        move=side*np.expm1(price)
        if stop:
            hit[(hit==0)&(move<=-stop)]=-1
        if target:
            hit[(hit==0)&(move>=target)]=1
    ret=np.expm1(price)
    p=float(np.mean(side*ret>0))
    return dict(confidence=p,up=float(np.mean(ret>0)),down=float(np.mean(ret<0)),
                expected=float(ret.mean()),magnitude=float(abs(ret).mean()),volatility=float(ret.std()),
                uncertainty=float(np.sqrt(p*(1-p)/paths)),stop_first=float(np.mean(hit<0)),
                target_first=float(np.mean(hit>0)),neither=float(np.mean(hit==0)))
