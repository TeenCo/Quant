"""Path-dependent order handling for research only. No broker interaction."""
from dataclasses import dataclass
import math
import numpy as np
from parameter_engine import TICKS,FEE_RATES


@dataclass(frozen=True)
class ExitPolicy:
    stop: float=1.
    target: float=2.
    trail: float=1.
    bars: int=4

    def __post_init__(self):
        if (type(self.bars)!=int or self.bars<1 or min(self.stop,self.target)<=0 or
                self.trail<0 or not np.isfinite([self.stop,self.target,self.trail]).all()):
            raise ValueError('Invalid exit terms')


@dataclass(frozen=True)
class Limits:
    capital: float=10000.
    single: float=.20
    gross: float=.60
    cluster: float=.30
    risk: float=.0025
    book_risk: float=.0075
    drawdown: float=.10
    correlation: float=.75

    def __post_init__(self):
        if not (math.isfinite(self.capital) and self.capital>0 and
                0<self.single<=self.cluster<=self.gross<=1 and
                0<self.risk<=self.book_risk<=1 and 0<self.drawdown<1 and 0<=self.correlation<=1):
            raise ValueError('Invalid portfolio limits')


@dataclass(frozen=True)
class Venue:
    min_order: float
    step: float
    spread_bps: float=0.
    min_units: float=0.
    max_units: float=1e12
    long_only: bool=False
    profile: str=''

    def __post_init__(self):
        if not 0<=self.min_units<=self.max_units or not np.isfinite([self.min_order,self.step,self.spread_bps,self.max_units]).all() or (
                min(self.min_order,self.step,self.spread_bps)<0 or self.spread_bps>=10000):
            raise ValueError('Invalid execution limits')

    def increment(self,when):
        # 26 August 2021 at 06:00 UTC. Entry and exit increments are checked separately.
        if self.profile in ('BTCUSDT','ETHUSDT') and when<1629957600:
            return 1e-6 if self.profile=='BTCUSDT' else 1e-5
        return self.step

    def allowed(self,units,price,when):
        from decimal import Decimal
        step=self.increment(when)
        return (self.min_units<=units<=self.max_units and
                (not step or Decimal(str(units))%Decimal(str(step))==0) and
                Decimal(str(units))*Decimal(str(price))>=Decimal(str(self.min_order)))


def screening_venue(sym):
    # Historical sizing scenarios only. No account or real-time order checks.
    return {'AAPL':Venue(0,1,min_units=1,long_only=True,profile='AAPL'),
            'EURUSD':Venue(0,1000,min_units=1000,profile='EURUSD'),
            'BTCUSDT':Venue(10,1e-5,max_units=259.36164308,long_only=True,profile='BTCUSDT'),
            'ETHUSDT':Venue(10,1e-4,max_units=6209.51142208,long_only=True,profile='ETHUSDT')}[sym]


def correlation(a,b,t):
    # Only use changes between identical consecutive observation intervals.
    def moves(s):
        from bisect import bisect_right
        end=bisect_right(s.ends,t)
        return {(s.ends[j-1],s.ends[j]):math.log(s.bars[j].c/s.bars[j-1].c)
                for j in range(max(1,end-32),end) if not s.issues[j] and not s.issues[j-1]}
    x,y=moves(a),moves(b)
    keys=sorted(x.keys() & y.keys())
    if len(keys)<12:
        return 1.
    u,v=np.array([[x[k],y[k]] for k in keys]).T
    return abs(float(np.corrcoef(u,v)[0,1])) if u.std() and v.std() else 1.


class Position:
    """One unit initially. Stop/target distances use lagged range, fixed at entry."""
    def __init__(self,sym,side,bar,risk,policy,venue):
        if side not in (-1,1) or not bar.available or not 0<risk<1:
            raise ValueError('Invalid entry')
        self.sym,self.side,self.policy,self.venue=sym,side,policy,venue
        self.tick,self.fee=TICKS[sym],FEE_RATES[sym]
        self.start=bar.start
        self.entry=self.prices(bar,side)[0]+side*self.tick
        self.distance=self.entry*risk
        self.initial=self.entry-side*policy.stop*self.distance
        self.stop=self.initial
        self.target=self.entry+side*policy.target*self.distance
        self.mark=self.entry
        self.units=1.
        self.age=0
        self.adverse=self.suspect=False

    def prices(self,b,order):
        if b.ask:
            return b.ask if order==1 else (b.o,b.h,b.l,b.c)
        # FX candles are bids. Other unquoted candles use symmetric spread assumptions.
        adjustment=(int(order==1) if self.sym=='EURUSD' else order/2)*self.venue.spread_bps/10000
        return tuple(v*(1+adjustment) for v in (b.o,b.h,b.l,b.c))

    def net(self,fill):
        return self.units*(self.side*(fill-self.entry)-self.fee*(self.entry+fill))

    @property
    def exposure(self):
        return self.units*self.mark

    @property
    def stop_risk(self):
        # Potential decline from the current mark, with exit costs and adverse tick.
        return self.units*max(0.,self.side*(self.mark-self.stop)+self.tick+
                              self.fee*(self.entry+abs(self.stop)))

    def step(self,bar,issues,terminal=False,force=False):
        s=self.side
        o,h,l,c=self.prices(bar,-s)
        bad,good=(l,h) if s==1 else (h,l)
        self.suspect |= bool(issues)
        self.age+=1
        self.mark=c
        # A gap is priced at the first observed open. Stop precedes target on ambiguous bars.
        if force or s*(o-self.stop)<=0 or s*(o-self.target)>=0:
            reason='risk_exit' if force else ('gap_stop' if s*(o-self.stop)<=0 else 'gap_target')
            price=o
            bad=o
        elif s*(bad-self.stop)<=0:
            reason='stop' if self.stop==self.initial else 'trailing'
            price=self.stop
        elif s*(good-self.target)>=0:
            reason,price='target',self.target
        elif self.age>=self.policy.bars or terminal:
            reason,price=('time' if self.age>=self.policy.bars else 'end'),c
        else:
            reason=None
        self.adverse |= s*(bad-self.entry)<=-.5*abs(self.entry-self.initial)
        if reason is None:
            if self.policy.trail:
                self.stop=s*max(s*self.stop,s*c-self.policy.trail*self.distance)
            return None
        fill=price-s*self.tick
        if fill<=0:
            raise ValueError('Invalid exit')
        return dict(symbol=self.sym,side=s,start=self.start,end=bar.end,entry=self.entry,exit=fill,
                    exit_size_ok=self.venue.allowed(self.units,fill,bar.end-1),
                    units=self.units,pnl=self.net(fill),fees=self.units*self.fee*(self.entry+fill),
                    tick_cost=2*self.tick*self.units,net_bps=self.net(fill)*1e4/(self.entry*self.units),
                    reason=reason,adverse=bool(self.adverse),suspect=bool(self.suspect),bars=self.age)


class Portfolio:
    def __init__(self,limits):
        self.limits=limits
        self.balance=self.peak=self.equity=limits.capital
        self.open={}
        self.halted=False

    def update(self):
        self.equity=self.balance+sum(p.net(p.mark-p.side*p.tick) for p in self.open.values())
        self.peak=max(self.peak,self.equity)
        self.halted |= self.equity<=self.peak*(1-self.limits.drawdown)

    def allocate(self,p,series,forecast,mode,annual):
        lim=self.limits
        if self.halted:
            return 'drawdown'
        if p.venue.long_only and p.side<0:
            return 'short_unavailable'
        if p.sym in self.open:
            return 'occupied'
        risk=sum(a.stop_risk for a in self.open.values())
        gross=sum(a.exposure for a in self.open.values())
        neighbors=[s for s in self.open if
                   correlation(series[p.sym],series[s],p.start)>=lim.correlation]
        linked=sum(self.open[s].exposure for s in neighbors)
        # A new position can also breach a cluster centered on an existing holding.
        for center in neighbors:
            linked=max(linked,sum(a.exposure for s,a in self.open.items()
                                  if s==center or correlation(series[center],series[s],p.start)>=lim.correlation))
        ceiling=min(lim.single*self.equity,lim.gross*self.equity-gross,
                    lim.cluster*self.equity-linked,500000./annual)
        budget=min(lim.risk*self.equity,lim.book_risk*self.equity-risk)
        if ceiling<=0 or budget<=0 or min(p.target,p.stop)<=p.tick:
            return 'risk_limit'
        units=min(ceiling/p.entry,budget/p.stop_risk)
        if mode=='fixed':
            units=min(units,500./p.entry)
        elif mode in ('neural','frequency'):
            # The forecast can reduce exposure but cannot create an entry.
            units*=.25+.75*forecast['p_win']*(1-.5*forecast['p_adverse'])
        elif mode!='capped':
            raise ValueError('Unknown sizing mode')
        step=p.venue.increment(p.start)
        units=min(units,p.venue.max_units)
        if step:
            from decimal import Decimal
            lot=Decimal(str(step))
            units=float((Decimal(str(units))//lot)*lot)
        if units<=0 or not p.venue.allowed(units,p.entry,p.start):
            return 'order_minimum'
        p.units=units
        self.open[p.sym]=p
        return 'entered'
