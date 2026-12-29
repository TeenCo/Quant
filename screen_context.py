"""Closed-bar features and independent hypotheses for the sequential screen."""
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from parameter_engine import FRAMES, TICKS, START, STOP, seconds, quotes
from history_reader import training_history
from timeframes import ACTIVE_MINUTES

FAMILIES = ('momentum','reversion','breakout','expansion','relative','spread','microstructure')
SYMBOLS = ('AAPL','EURUSD','BTCUSDT','ETHUSDT')


@dataclass(frozen=True)
class Bar:
    start: int
    end: int
    o: float
    h: float
    l: float
    c: float
    available: bool = True
    complete: bool = True
    gap: bool = False
    ask: tuple = ()
    missing_close: bool = False


def load_series(symbol, frame, start=None, until=None, *, source='checked'):
    if symbol not in SYMBOLS or frame not in FRAMES:
        raise ValueError('Inactive market or timeframe')
    if source=='checked':
        import csv,hashlib,json
        from datetime import date,datetime,timezone
        def stamp(day,default):
            return datetime.combine(date.fromisoformat(day),datetime.min.time(),timezone.utc).timestamp() if day else default.timestamp()
        lo,hi=stamp(start,START),stamp(until,STOP)
        if not START.timestamp()<=lo<hi<=STOP.timestamp():
            raise ValueError('Outside the development window')
        root=Path('market_data/pre_seed_06/checked_bars')
        file=root/f'{symbol}_{frame}.csv'
        info=json.loads((root/f'{symbol}.json').read_text())['frames'][frame]
        content=file.read_bytes()
        if hashlib.sha256(content).hexdigest()!=info['sha256']:
            raise ValueError('Reconciled input checksum mismatch')
        rows=[]
        for r in csv.DictReader(content.decode().splitlines()):
            a,b=int(r['start'])*60,int(r['end'])*60
            if a>=lo and b<=hi:
                ask=tuple(float(r['a'+k]) for k in 'ohlc') if symbol=='EURUSD' else ()
                rows.append(Bar(a,b,*(float(r[k]) for k in 'ohlc'),r['available']=='True',
                                r['complete']=='True',r['gap']=='True',ask,r['missing_close']=='True'))
        return rows
    if source!='legacy':
        raise ValueError('Unknown source')
    # Original Seed 5 source is available for historical audits.
    rows = training_history(Path('market_data/history')/symbol/'in_sample'/(frame+'.parquet'),
                            start,until,close_quality=True)
    if symbol=='EURUSD' and frame=='1d':
        rows = quotes(rows)
    return [Bar(int(seconds(r['timestamp'])),int(seconds(r['end_exclusive'])),
                r['open'],r['high'],r['low'],r['close'],r['open_available'],
                r['complete'],r['gap_before'],tuple(r.get('ask',())),r['missing_close']) for r in rows]


class Series:
    def __init__(self, symbol, frame, bars):
        if symbol not in SYMBOLS or frame not in FRAMES or not bars:
            raise ValueError('Empty or unsupported series')
        self.symbol,self.frame,self.bars = symbol,frame,bars
        self.ends = [b.end for b in bars]
        self.issues = []
        prev = START.timestamp()
        for i,b in enumerate(bars):
            if not prev <= b.start < b.end <= STOP.timestamp():
                raise ValueError('Overlapping, unordered or out-of-window bars')
            bid = (b.o,b.h,b.l,b.c)
            for x in (bid,b.ask):
                if not x:
                    continue
                o,h,l,c = x
                if not np.isfinite(x).all() or not TICKS[symbol]<l<=min(o,c)<=max(o,c)<=h:
                    raise ValueError('Invalid OHLC')
            if b.ask and any(a<v for a,v in zip(b.ask,bid)):
                raise ValueError('Crossed bid/ask')
            flags = []
            if not b.complete:
                flags.append('partial')
            if b.missing_close:
                flags.append('missing_close')
            if not b.available:
                flags.append('no_open')
            if b.gap or (i and b.start>prev and symbol.endswith('USDT')):
                flags.append('gap')
            if i>=2 and b.c==bars[i-1].c==bars[i-2].c:
                flags.append('repeated_close')
            self.issues.append(flags)
            prev=b.end

    def window(self, clock, length):
        j=bisect_right(self.ends,clock)
        age=ACTIVE_MINUTES[self.frame]*60
        if j<length or clock-self.ends[j-1]>age or any(self.issues[j-length:j]):
            return None
        return np.array([b.c for b in self.bars[j-length:j]])


def book_data(path):
    import csv
    data={}
    with Path(path).open(newline='') as file:
        for r in csv.DictReader(file):
            obs,t=seconds(r['observed']),seconds(r['available'])
            if not START.timestamp()<=obs<=t<STOP.timestamp():
                raise ValueError('Book data outside window or arriving before observation')
            data.setdefault(r['source'],[]).append((t,float(r['value']),obs))
    for name,pairs in data.items():
        if any(not -1<=v<=1 for t,v,obs in pairs):
            raise ValueError('Invalid book feature or arrival')
        if any(a[0]>=b[0] for a,b in zip(pairs,pairs[1:])):
            raise ValueError('Unordered book arrival')
    return data


def book_signal(book,sym,t):
    values=[]
    for field in ('imbalance','flow'):
        pairs=book.get(f'{sym}.{field}.5',[])
        j=bisect_right(pairs,(t,float('inf')))-1
        if j<0 or t-pairs[j][-1]>60:
            return 0
        values.append(pairs[j][1])
    return int(np.sign(values[0])) if values[0]*values[1]>0 else 0


def context(series,i,higher=None,peer=None,book=None):
    # At open i, signal inputs end at i-2. No use of the entry bar's eventual quality.
    if i<14 or any(series.issues[i-14:i-1]):
        return None
    bars=series.bars[i-14:i-1]
    t=bars[-1].end
    c=np.array([b.c for b in bars])
    r=np.diff(np.log(c))
    ranges=np.array([(b.h-b.l)/b.o for b in bars])
    risk=max(float(ranges[-6:].mean()), 2*TICKS[series.symbol]/c[-1])
    trend=float(r[-6:].sum())
    efficiency=abs(trend)/max(np.abs(r[-6:]).sum(),1e-12)
    high_vol=ranges[-3:].mean()>1.5*ranges[:-3].mean()
    regime='volatile' if high_vol else 'trending' if efficiency>=.6 else 'ranging'
    direction=int(np.sign(trend))
    high=max(b.h for b in bars[:-1])
    low=min(b.l for b in bars[:-1])
    z=(c[-1]-c[:-1].mean())/max(c[:-1].std(),TICKS[series.symbol])
    rel=spread=ht=0.
    aligned=True
    if higher is not None:
        if higher.symbol!=series.symbol or ACTIVE_MINUTES[higher.frame]<=ACTIVE_MINUTES[series.frame]:
            raise ValueError('Invalid higher frame')
        h=higher.window(t,4)
        aligned=h is not None
        if aligned:
            ht=float(np.log(h[-1]/h[0]))
    if peer is not None:
        if peer.frame!=series.frame or peer.symbol==series.symbol:
            raise ValueError('Invalid peer')
        p=peer.window(t,len(c))
        j=bisect_right(peer.ends,t)
        if p is not None and peer.ends[j-len(c):j]==[b.end for b in bars]:
            ratio=np.log(c/p)
            rel=ratio[-1]-ratio[-7]
            spread=(ratio[-1]-ratio[:-1].mean())/max(ratio[:-1].std(),1e-8)
    # Unlike candle signals, book observations must still be fresh at order submission.
    micro=book_signal(book or {},series.symbol,series.bars[i].start-1)
    signals=dict(momentum=direction if regime=='trending' else 0,
                 reversion=-int(np.sign(z)) if regime=='ranging' and abs(z)>=1 else 0,
                 breakout=int(c[-1]>high)-int(c[-1]<low),
                 expansion=int(np.sign(r[-1])) if high_vol else 0,
                 relative=int(np.sign(rel)),spread=-int(np.sign(spread)) if abs(spread)>=1 else 0,
                 microstructure=micro)
    if higher is not None:
        signals={k:v if aligned and v*ht>0 else 0 for k,v in signals.items()}
    x=np.tanh(np.r_[r/risk,trend/risk,efficiency,z,ranges[-1]/risk,ht/risk,rel/risk,
                    spread,micro,float(high_vol)])
    return dict(clock=t,risk=risk,regime=regime,signals=signals,x=x,
                higher_ready=aligned,higher_move=ht)
