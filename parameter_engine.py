"""V4 candidate compiler for the Rust parameters executor."""
import csv
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
import operator
from pathlib import Path
import subprocess
from collections import OrderedDict
from dataclasses import replace
import native_v4 as native
import sys
import numpy as np

from research_engine import TICKS, FEE_RATES, check_window, START, STOP
from strategy_methods import FILTERS, MODELS, smooth, scenarios
from timeframes import load_bars, ACTIVE_MINUTES

FRAMES=tuple(ACTIVE_MINUTES)
REGIMES=("any","trending","ranging","volatile","quiet")
OPS={">":operator.gt,"<":operator.lt,">=":operator.ge,"<=":operator.le,"==":operator.eq}
EXTERNAL=("macro","rates","options","book","volume","derivatives")
SIGNALS=("formula","momentum","reversal","breakout","ma","sma_gap","rsi","volatility",
         "vol_percentile","compression","expansion","seasonality","lead_lag",
         "relative_value","stat_arb","decay","interaction","liquidity","surprise",
         "change","acceleration","atr","price")+EXTERNAL


@dataclass(frozen=True)
class Condition:
    signal:str
    op:str
    threshold:float
    lookback:int=14
    scale:str="raw"
    source:str=""
    delay:int=0
    fast:int=3
    half_life:float=5.
    lag_seconds:int=0
    formula:str=""

    def __post_init__(self):
        if self.signal not in SIGNALS or self.op not in OPS or self.scale not in ("raw","z","percentile"):
            raise ValueError("Invalid signal, comparison or threshold scale")
        if (self.lookback<2 or min(self.delay,self.lag_seconds)<0 or self.half_life<=0
            or not np.isfinite([self.half_life,self.threshold]).all()
            or (self.signal=="ma" and not 1<=self.fast<self.lookback)):
            raise ValueError("Invalid signal parameters")
        if self.signal in EXTERNAL+("liquidity","change","surprise") and not self.source:
            raise ValueError("Specify a point-in-time feature source")


@dataclass(frozen=True)
class Strategy:
    symbol:str
    direction:str
    entry:tuple
    frame:str="1d"
    leaders:tuple=()
    combine:str="all"
    regime:str="any"
    regime_window:int=20
    regime_threshold:float=.65
    noise:str="raw"
    filter_window:int=7
    holding:int=1
    exit:tuple=()
    stop:float=0.
    target:float=0.
    unit:str="bps"
    atr_window:int=14
    trailing:bool=False
    simulation:str="none"
    paths:int=1000
    horizon:int=1
    history:int=30
    confidence:float=0.
    min_expected_bps:float|None=None
    min_magnitude_bps:float=0.
    max_volatility_bps:float|None=None
    max_uncertainty:float=1.
    min_target_probability:float=0.
    seed:int=42
    max_age_seconds:int=86400*4

    def __post_init__(self):
        if self.symbol not in TICKS or self.symbol=="MOCK" or self.frame not in FRAMES:
            raise ValueError("Unsupported instrument or timeframe")
        if self.direction not in ("long","short") or self.combine not in ("all","any") or not self.entry:
            raise ValueError("Specify direction and conditions")
        if self.noise not in FILTERS or self.simulation not in MODELS or self.regime not in REGIMES:
            raise ValueError("Unknown transformation")
        if self.unit not in ("bps","atr") or min(self.stop,self.target)<0 or (self.trailing and not self.stop):
            raise ValueError("Invalid risk settings")
        if (min(self.holding,self.horizon,self.max_age_seconds)<1 or min(self.filter_window,self.atr_window,self.regime_window,self.history)<3
            or not 2<=self.paths<=100000 or not 0<=self.confidence<=1 or not 0<=self.regime_threshold<=1
            or self.seed<0 or not np.isfinite([self.stop,self.target,self.min_expected_bps or 0]).all()):
            raise ValueError("Invalid window, probability or simulation inputs")
        if (not 0<=self.min_target_probability<=1 or not 0<=self.max_uncertainty<=1
            or self.min_magnitude_bps<0 or (self.max_volatility_bps is not None and self.max_volatility_bps<0)
            or (self.min_target_probability and not self.target)):
            raise ValueError("Invalid forecast threshold")
        if self.simulation=="none" and (self.confidence or self.min_expected_bps is not None
            or self.min_magnitude_bps or self.max_volatility_bps is not None or self.max_uncertainty!=1
            or self.min_target_probability):
            raise ValueError("Forecast thresholds require a simulation")
        if len(set(self.leaders))!=len(self.leaders) or self.symbol in self.leaders or any(s not in TICKS or s=="MOCK" for s in self.leaders):
            raise ValueError("Invalid leaders")
        if not self.leaders and (self.noise=="pca" or self.simulation=="copula" or
            any(c.signal in ("lead_lag","relative_value","stat_arb","interaction") for c in self.entry+self.exit)):
            raise ValueError("At least one distinct leader required")

    @classmethod
    def parse(cls,obj):
        obj=dict(obj)
        for k in ("entry","exit"):
            obj[k]=tuple(Condition(**x) for x in obj.get(k,[]))
        obj["leaders"]=tuple(obj.get("leaders",[]))
        return cls(**obj)

    def uid(self):
        return hashlib.sha256(json.dumps(asdict(self),sort_keys=True,allow_nan=False).encode()).hexdigest()


def seconds(s):
    t=datetime.fromisoformat(s)
    if t.tzinfo is None or not START<=t<=STOP:
        raise ValueError("Require timezone and approved development dates")
    return t.timestamp()


def asof(clock,times,values,max_age):
    times=np.asarray(times,float)
    if not len(times) or np.any(np.diff(times)<=0) or not np.isfinite(times).all():
        raise ValueError("Need strictly ordered arrival timestamps")
    idx=np.searchsorted(times,clock,side="right")-1
    return np.where((idx>=0)&(clock-times[idx]<=max_age),np.asarray(values,float)[idx],np.nan)


def external_csv(path):
    """Each row is a point-in-time feature snapshot or release, never backfilled."""
    out={}
    with Path(path).open(newline="") as file:
        for r in csv.DictReader(file):
            observed,available=seconds(r["observed"]),seconds(r["available"])
            v=float(r["value"])
            if observed>available or not np.isfinite(v):
                raise ValueError("Invalid point-in-time value")
            out.setdefault(r["source"],[]).append((available,v))
    return out


def book_stream(events,depths=(1,5,10,20,50)):
    """Convert ordered, complete ladders to as-of feature rows without retaining ticks."""
    from strategy_methods import book_features
    previous={}
    for event in events:
        sym=event["symbol"]
        when=seconds(event["available"])
        if sym not in TICKS or seconds(event["observed"])>when:
            raise ValueError("Invalid book observation")
        prev=previous.get(sym)
        if prev is not None and when<=seconds(prev["available"]):
            raise ValueError("Out-of-order book arrival")
        if prev is not None and not event.get("reset"):
            for depth in depths:
                metrics=book_features(event["bids"],event["asks"],prev["bids"],prev["asks"],
                                      event["buy_volume"],event["sell_volume"],depth)
                for k,v in metrics.items():
                    yield dict(source=f"{sym}.{k}.{depth}",value=float(v),
                               observed=event["observed"],available=event["available"])
        previous[sym]=event


def load(symbol,frame):
    if symbol not in TICKS or frame not in FRAMES:
        raise ValueError("Invalid market")
    if frame!="1d":
        return load_bars(Path("market_data/history")/symbol/"in_sample"/(frame+".parquet"))
    rows=[]
    path=Path("market_data/rust_v3/input")/(symbol+".txt")
    digests={name:digest for digest,name in (line.split() for line in (path.parent/"sha256").read_text().splitlines())}
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=digests[path.name]:
        raise ValueError("Prepared daily input checksum mismatch")
    for line in data.decode().splitlines():
        t,end,o,h,l,c,ok=line.split()
        def stamp(v):
            return datetime.fromtimestamp(int(v)*60,timezone.utc).isoformat()
        rows.append(dict(timestamp=stamp(t),end_exclusive=stamp(end),symbol=symbol,frame=frame,
                         open=float(o),high=float(h),low=float(l),close=float(c),open_available=bool(int(ok))))
    return rows


def lag(x,n):
    if not n:
        return x
    y=np.full(len(x),np.nan)
    y[n:]=x[:-n]
    return y


def rolling(x,n,fn):
    if native.LIB.exists() and fn in (np.mean,np.std,np.max,np.min,np.sum):
        return native.roll(x,n,(np.mean,np.std,np.max,np.min,np.sum).index(fn))
    y=np.full(len(x),np.nan)
    if len(x)>=n:
        w=np.lib.stride_tricks.sliding_window_view(x,n)
        for i in range(0,len(w),4096):
            y[n-1+i:n-1+i+4096]=fn(w[i:i+4096],axis=1)
    return y


def normalize(x,n,mode):
    if mode=="raw":
        return x
    if mode=="z":
        sd=rolling(x,n,np.std)
        return (x-rolling(x,n,np.mean))/np.where(sd>0,sd,np.nan)
    if native.LIB.exists():
        return native.roll(x,n,5)
    def pct(w,axis):
        return np.where(np.isfinite(w).all(axis),100*(w<=w[:,-1:]).mean(axis),np.nan)
    return rolling(x,n,pct)


class Panel:
    def __init__(self,markets,external=None):
        self.cache=OrderedDict()
        self.cache_bytes=0
        self.markets=markets
        self.external=external or {}
        for observations in self.external.values():
            if any(not START.timestamp()<=t<=STOP.timestamp() or not np.isfinite(v) for t,v in observations):
                raise ValueError("Invalid external observations")
        self.clocks={}
        for symbol,rows in markets.items():
            check_window(rows)
            if any(r["symbol"]!=symbol for r in rows):
                raise ValueError("Symbol mismatch")
            t=np.array([seconds(r["timestamp"]) for r in rows])
            end=np.array([seconds(r["end_exclusive"]) for r in rows])
            if (t>=end).any() or (end[:-1]>t[1:]).any():
                raise ValueError("Overlapping bars")
            self.clocks[symbol]=(t,end)

    def cached(self,key,make):
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        arr=make()
        if arr.nbytes<=64*1024**2:
            while self.cache_bytes+arr.nbytes>64*1024**2:
                self.cache_bytes-=self.cache.popitem(last=False)[1].nbytes
            self.cache[key]=arr
            self.cache_bytes+=arr.nbytes
        return arr

    def field(self,symbol,name):
        return self.cached((symbol,name),lambda:np.array([r[name] for r in self.markets[symbol]],float))

    def prepare(self,s):
        rows=self.markets[s.symbol]
        if any(r.get("frame")!=s.frame for k in (s.symbol,*s.leaders) for r in self.markets[k]):
            raise ValueError("Frame mismatch")
        t,end=self.clocks[s.symbol]
        peers=[asof(end,self.clocks[p][1],self.field(p,"close"),s.max_age_seconds) for p in s.leaders]
        close,high,low=(self.field(s.symbol,k) for k in ("close","high","low"))
        fkey=(s.symbol,s.noise,s.filter_window,s.leaders,s.max_age_seconds)
        price=self.cached(("smooth",fkey),lambda:smooth(close,s.noise,s.filter_window,peers))
        if np.any(price<=0):
            raise ValueError("Nonpositive filtered price")
        ret=np.log(price/lag(price,1))
        prev=lag(close,1)
        tr=np.maximum(high-low,np.maximum(abs(high-prev),abs(low-prev)))
        atr=self.cached(("atr",s.symbol,s.atr_window),lambda:rolling(tr,s.atr_window,np.mean))
        def compute(c):
            n=c.lookback
            k=c.signal
            mom=price/lag(price,n)-1
            mean=rolling(price,n,np.mean)
            if k in EXTERNAL+("change","surprise","liquidity"):
                if c.source not in self.external:
                    raise ValueError("Missing point-in-time input: "+c.source)
                times,values=zip(*self.external[c.source])
                x=asof(end-c.lag_seconds,times,values,s.max_age_seconds)
                if k=="change":
                    x=x-lag(x,n)
                elif k=="liquidity":
                    x=normalize(x,n,"z")*np.sign(ret)
            elif k in ("lead_lag","relative_value","stat_arb","interaction"):
                chosen=s.leaders if not c.source else (c.source,)
                aligned=[asof(end-c.lag_seconds,self.clocks[p][1],self.field(p,"close"),s.max_age_seconds)
                         for p in chosen if p in s.leaders]
                if not aligned:
                    raise ValueError("Unknown leader")
                basket=np.exp(np.mean(np.log(aligned),axis=0))
                lead=basket/lag(basket,n)-1
                if k=="lead_lag": x=lead
                elif k=="relative_value": x=mom-lead
                elif k=="interaction": x=mom*lead
                else: x=-normalize(np.log(price/basket),n,"z")
            elif k=="formula":
                from adaptive_discovery import expression
                x=expression(c.formula,dict(momentum=mom,trend=price/mean-1,
                             volatility=rolling(ret,n,np.std),ret=ret,spread=(high-low)/close))
            elif k=="momentum": x=mom
            elif k=="reversal": x=-mom
            elif k=="price": x=price
            elif k=="ma": x=rolling(price,c.fast,np.mean)/mean-1
            elif k=="sma_gap": x=price/mean-1
            elif k=="breakout":
                hi=lag(rolling(high,n,np.max),1)
                lo=lag(rolling(low,n,np.min),1)
                x=np.maximum(price/hi-1,0)+np.minimum(price/lo-1,0)
            elif k=="rsi":
                delta=price-lag(price,1)
                mag=rolling(abs(delta),n,np.mean)
                x=100*rolling(np.maximum(delta,0),n,np.mean)/np.where(mag>0,mag,np.nan)
            elif k=="seasonality": x=((t//86400+3)%7)
            elif k=="decay": x=mom*np.exp2(-c.delay/c.half_life)
            elif k=="acceleration": x=mom-lag(mom,n)
            elif k=="atr": x=rolling(tr,n,np.mean)
            elif k=="volatility": x=rolling(ret,n,np.std)
            elif k=="vol_percentile": x=normalize(rolling(ret,5,np.std),n,"percentile")
            elif k in ("compression","expansion"):
                base=rolling(ret,n,np.std)
                x=(rolling(ret,max(2,n//3),np.std)/np.where(base>0,base,np.nan)-1)*(1 if k=="expansion" else -1)
            else: raise ValueError(k)
            if c.lag_seconds and k not in EXTERNAL+("change","surprise","liquidity","lead_lag","relative_value","stat_arb","interaction"):
                x=asof(end-c.lag_seconds,end,x,s.max_age_seconds)
            x=lag(normalize(x,n,c.scale),c.delay)
            if not np.isfinite(x).any():
                raise ValueError("No usable history for "+(c.source or k))
            return x
        def feature(c):
            key=("feature",fkey,replace(c,threshold=0.,op=">"))
            x=self.cached(key,lambda:compute(c))
            return OPS[c.op](x,c.threshold)&np.isfinite(x)
        enter=(np.all if s.combine=="all" else np.any)([feature(c) for c in s.entry],axis=0)
        leave=np.any([feature(c) for c in s.exit],axis=0) if s.exit else np.zeros(len(rows),bool)
        n=s.regime_window
        if s.regime!="any":
            if s.regime in ("trending","ranging"):
                v=abs(price-lag(price,n))/np.maximum(rolling(abs(price-lag(price,1)),n,np.sum),1e-12)
            else:
                v=normalize(rolling(ret,5,np.std),n,"percentile")/100
            enter &= v>=s.regime_threshold if s.regime in ("trending","volatile") else v<s.regime_threshold
        if s.unit=="atr":
            enter &= np.isfinite(atr)&(atr>0)
        forecast={}
        if s.simulation!="none":
            had_signal=enter.any()
            side=1 if s.direction=="long" else -1
            peer=np.log(peers[0]/lag(peers[0],1)) if peers else None
            for i in np.flatnonzero(enter):
                sl=slice(i+1-s.history,i+1)
                if i<s.history or not np.isfinite(ret[sl]).all() or (s.simulation=="copula" and not np.isfinite(peer[sl]).all()):
                    enter[i]=False
                    continue
                scale=atr[i]/close[i] if s.unit=="atr" else .0001
                f=scenarios(ret[sl],s.simulation,s.paths,s.horizon,np.random.default_rng([s.seed,int(end[i])]),
                            side,s.stop*scale,s.target*scale,None if peer is None else peer[sl])
                f["net_bps"]=10000*(side*f["expected"]-2*FEE_RATES[s.symbol]-2*TICKS[s.symbol]/close[i])
                forecast[int(i)]=f
                enter[i]=(f["confidence"]>=s.confidence and (s.min_expected_bps is None or f["net_bps"]>=s.min_expected_bps)
                          and f["magnitude"]*10000>=s.min_magnitude_bps and f["uncertainty"]<=s.max_uncertainty
                          and (s.max_volatility_bps is None or f["volatility"]*10000<=s.max_volatility_bps)
                          and f["target_first"]>=s.min_target_probability)
            if had_signal and not forecast:
                raise ValueError("No complete simulation history")
        return enter,leave,atr,forecast


    def _inputs(self,specs,first,until):
        """Share decisions across variants of stops, targets and holding rules."""
        s=specs[0]
        rows=self.markets[s.symbol]
        until=len(rows) if until is None else until
        if not 1<=first<until<=len(rows):
            raise ValueError("Invalid execution window")
        if any(decision_key(v)!=decision_key(s) for v in specs):
            raise ValueError("Candidates do not share decisions")
        enter,leave,atr,forecast=self.prepare(s)
        t,end=self.clocks[s.symbol]
        def make():
            quoted=any("ask" in b for b in rows)
            if quoted and not all("ask" in b for b in rows):
                raise ValueError("Incomplete ask coverage")
            raw=np.column_stack([self.field(s.symbol,k) for k in ("open","high","low","close")])
            ask=np.asarray([r["ask"] for r in rows]) if quoted else raw
            if (ask<raw).any():
                raise ValueError("Crossed quotes")
            px=ask if s.direction=="short" else raw
            entry=(raw if s.direction=="short" else ask)[:,0]
            return np.column_stack([t//60,end//60,px,
                    [int(b.get("open_available",True) and not b.get("gap_before",False)) for b in rows],
                    entry-px[:,0]])
        data=self.cached(("bars",s.symbol,s.direction),make)[first:until]
        bars=data[:,:7]
        decisions=np.column_stack([enter[first-1:until-1],leave[first-1:until-1],
                                   np.nan_to_num(atr[first-1:until-1]),data[:,7]])
        return native.floats(bars),native.floats(decisions),forecast

    def screen(self,s,variants,first=50,until=None,workers=4):
        """variants columns are holding, trailing, stop, target. Return a compact metric matrix."""
        variants=native.floats(variants)
        k=len(variants)
        if variants.shape!=(k,4) or not 1<=k<=100000 or not np.isfinite(variants).all():
            raise ValueError("Invalid execution grid")
        if ((variants[:,0]<1).any() or (variants[:,0]%1!=0).any() or
            not np.isin(variants[:,1],[0.,1.]).all() or (variants[:,2:]<0).any()
            or ((variants[:,1]==1)&(variants[:,2]==0)).any()):
            raise ValueError("Invalid holding, trailing or distance")
        if s.simulation!="none" and np.any(variants[:,2:]!=[s.stop,s.target]):
            raise ValueError("Barrier-dependent scenarios cannot share decisions across barriers")
        bars,decisions,_=self._inputs([s],first,until)
        terms=np.empty((k,8))
        terms[:,:3]=[1 if s.direction=="long" else -1,TICKS[s.symbol],FEE_RATES[s.symbol]]
        terms[:,5]=int(s.unit=="atr")
        terms[:,[3,4,6,7]]=variants
        out=np.empty((k,10))
        if native.library().quant_screen(len(bars),k,workers,bars,decisions,terms,out):
            raise ValueError("Invalid screen")
        if s.frame=="1d":
            out[:,1]*=np.sqrt(365 if s.symbol.endswith("USDT") else 252)
        return out

    def batches(self,specs,first=50,until=None,workers=4):
        bars,decisions,forecast=self._inputs(specs,first,until)
        terms=np.array([[1 if v.direction=="long" else -1,TICKS[v.symbol],FEE_RATES[v.symbol],
                         v.holding,v.trailing,v.unit=="atr",v.stop,v.target] for v in specs],float)
        step=min(4096,max(1,1_000_000//len(bars)))
        for j in range(0,len(specs),step):
            paths=native.execute(bars,decisions,terms[j:j+step],workers)
            for v,path in zip(specs[j:j+step],paths,strict=True):
                yield v,path,forecast

    def execute(self,s,first=50,until=None,executable=None):
        if executable is not None or not native.LIB.exists():
            if any("ask" in b for b in self.markets[s.symbol]):
                raise ValueError("Quoted fills require the V5 native library")
            return self.reference(s,first,until,executable)
        _,path,forecast=next(self.batches([s],first,until))
        rows=self.markets[s.symbol]
        ledger=[]
        correct=0
        side=1 if s.direction=="long" else -1
        for i,(entry,exit_price,pnl,fees,slip,equity,code) in enumerate(path.tolist(),first):
            correct+=int(entry!=0 and side*(rows[i]["close"]-rows[i]["open"])>0)
            ledger.append(dict(timestamp=rows[i]["timestamp"],entry=entry,exit=exit_price,pnl=pnl,
                               fees=fees,slippage=slip,equity=equity,reason=native.REASONS[int(code)],
                               forecast=forecast.get(i-1)))
        return summarize(ledger,s,int(np.count_nonzero(path[:,0])),correct),ledger

    def reference(self,s,first=50,until=None,executable=None):
        rows=self.markets[s.symbol]
        until=len(rows) if until is None else until
        if not 1<=first<until<=len(rows):
            raise ValueError("Invalid execution window")
        enter,leave,atr,forecast=self.prepare(s)
        t,end=self.clocks[s.symbol]
        side=1 if s.direction=="long" else -1
        executable=executable or Path("engine_rs/target/release")/("engine_rs.exe" if sys.platform=="win32" else "engine_rs")
        # Bound Python memory by using a temporary stream instead of a giant string.
        import tempfile
        with tempfile.TemporaryFile(mode="w+t") as src,tempfile.TemporaryFile(mode="w+t") as dst:
            print(s.symbol,side,s.holding,int(s.trailing),until-first,file=src)
            for i in range(first,until):
                b=rows[i]
                j=i-1
                ok=b.get("open_available",True) and not b.get("gap_before",False)
                unit=1. if s.unit=="bps" else (atr[j] if np.isfinite(atr[j]) else 0.)
                print(int(t[i]//60),int(end[i]//60),b["open"],b["high"],b["low"],b["close"],int(ok),
                      int(enter[j]),int(leave[j]),s.stop*unit,s.target*unit,int(s.unit=="atr"),file=src)
            src.seek(0)
            subprocess.run([executable,"parameters"],stdin=src,stdout=dst,check=True)
            dst.seek(0)
            ledger=[]
            calls=correct=0
            for i,line in enumerate(dst,first):
                *values,reason=line.split()
                entry,exit_price,pnl,fees,slip,equity=map(float,values)
                if entry:
                    calls+=1
                    correct+=int(side*(rows[i]["close"]-rows[i]["open"])>0)
                ledger.append(dict(timestamp=rows[i]["timestamp"],entry=entry,exit=exit_price,
                                   pnl=pnl,fees=fees,slippage=slip,equity=equity,reason=reason,
                                   forecast=forecast.get(i-1)))
        assert len(ledger)==until-first
        result=summarize(ledger,s,calls,correct)
        return result,ledger


def decision_key(s):
    if s.simulation!="none":
        return replace(s,holding=1,trailing=False)
    return replace(s,holding=1,trailing=False,stop=0.,target=0.)


def summarize(ledger,s,calls,correct):
    pnl=np.array([r["pnl"] for r in ledger if r["exit"]])
    eq=np.array([10000.]+[r["equity"] for r in ledger])
    if len(pnl)!=calls or not np.isclose(pnl.sum(),eq[-1]-10000,atol=1e-8):
        raise ValueError("Ledger mismatch")
    ret=np.diff(eq)/eq[:-1]
    sigma=ret.std(ddof=1) if len(ret)>1 else 0.
    sr=float(ret.mean()/sigma) if sigma else None
    periods=np.diff(eq[::20])
    fees=sum(r["fees"] for r in ledger)
    wins=float(pnl[pnl>0].sum())
    losses=float(-pnl[pnl<0].sum())
    best=float(pnl.max(initial=0))
    net=float(pnl.sum()/10000)
    dd=float((1-eq/np.maximum.accumulate(eq)).max())
    eligible=calls>=20 and len(periods)>=5 and sr is not None
    return dict(uid=s.uid(),profit=net,risk=dd,trades=calls,calls=calls,correct=correct,
                accuracy=correct/calls if calls else None,coverage=calls/len(ret),
                consistency=float((periods>0).mean()) if len(periods) else None,
                sharpe_per_bar=sr,sharpe=float(sr*np.sqrt(365 if s.symbol.endswith("USDT") else 252))
                if sr is not None and s.frame=="1d" else None,
                profit_factor=wins/losses if losses else None,winning_pnl=wins,losing_pnl=losses,
                win_share=wins/(wins+losses) if wins+losses else 0.,best_trade=best,
                fees=fees,slippage=sum(r["slippage"] for r in ledger),double_fee_net=net-fees/10000,
                without_best=net-best/10000,expectancy=float(pnl.mean()) if calls else None,
                eligible=eligible,rule=s.uid())


def grid(template,axes):
    """Lazy dotted JSON parameter axes, e.g. entry.0.threshold or holding."""
    from itertools import product
    from copy import deepcopy
    seen=set()
    for values in product(*axes.values()):
        data=deepcopy(template)
        for key,value in zip(axes,values,strict=True):
            obj=data
            parts=key.split(".")
            for p in parts[:-1]:
                obj=obj[int(p) if p.isdigit() else p]
            obj[parts[-1]]=value
        s=Strategy.parse(data)
        uid=s.uid()
        if uid not in seen:
            seen.add(uid)
            yield s


def quotes(rows):
    path=Path("market_data/pre_seed_02/eurusd_ask.json")
    ask=json.loads(path.read_text())
    if any(b["symbol"]!="EURUSD" or b["frame"]!="1d" for b in rows):
        raise ValueError("Only audited daily EURUSD quotes supported")
    return [dict(b,ask=ask[b["timestamp"]]) for b in rows]


def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("plan",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--features",type=Path)
    parser.add_argument("--check",action="store_true",help="Validate configuration only")
    args=parser.parse_args()
    plan=json.loads(args.plan.read_text(encoding="utf8"))
    if set(plan)-{"strategy","axes","first","until","ledger","walk_forward","quoted"}:
        raise ValueError("Unknown plan field")
    candidates=grid(plan["strategy"],plan.get("axes",{}))
    if args.check:
        print(sum(1 for _ in candidates),"distinct specifications")
        return
    external=external_csv(args.features) if args.features else {}
    def inputs(symbol,frame):
        rows=load(symbol,frame)
        if plan.get("quoted") and symbol==plan["strategy"]["symbol"]:
            return quotes(rows)
        return rows
    def checked(items):
        for s in items:
            for c in s.entry+s.exit:
                if c.signal in EXTERNAL+("change","surprise","liquidity") and c.source not in external:
                    raise ValueError("Missing point-in-time input: "+c.source)
            yield s
    candidates=checked(candidates)
    if "walk_forward" in plan:
        from parameter_search import walk_forward
        candidates=list(candidates)
        if len({(s.symbol,s.frame,s.direction) for s in candidates})!=1:
            raise ValueError("Run one instrument, timeframe and side per search")
        symbols={k for s in candidates for k in (s.symbol,*s.leaders)}
        panel=Panel({k:inputs(k,candidates[0].frame) for k in symbols},external)
        walk_forward(panel,candidates,args.output,**plan["walk_forward"])
        return
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"plan.json").write_text(json.dumps(plan,indent=2))
    with (args.output/"trials.jsonl").open("x") as out:
        cached=None
        for s in candidates:
            key=(s.symbol,s.frame,s.leaders)
            if key!=cached:
                panel=Panel({k:inputs(k,s.frame) for k in (s.symbol,*s.leaders)},external)
                cached=key
            result,ledger=panel.execute(s,first=plan.get("first",50),until=plan.get("until"))
            print(json.dumps(dict(parameters=asdict(s),metrics=result),allow_nan=False),file=out,flush=True)
            if plan.get("ledger",False):
                (args.output/(s.uid()+".json")).write_text(json.dumps(ledger,allow_nan=False))


if __name__=="__main__":
    main()
