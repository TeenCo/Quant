"""Freeze causal, entry-independent work for repeated sequential replays."""
from dataclasses import asdict,dataclass
from pathlib import Path
import hashlib,json,itertools
import numpy as np
from sequential_screen import Rule,Forecaster,annual_bars,Limits,screening_venue
from screen_context import context,Series,FAMILIES,load_series,TICKS
from screen_risk import correlation,FEE_RATES

ROOT=Path('market_data/pre_seed_06/batch')
KEYS=('history','p_win','p_loss','p_flat','win_bps','loss_bps','rr','ev_bps',
      'uncertainty_bps','p_adverse','q05_bps','q50_bps','q95_bps')
REGIMES=('any','volatile','trending','ranging')
SOURCES=('screen_tape.py','screen_context.py','screen_risk.py','sequential_screen.py',
         'payoff_network.py','parameter_engine.py','research_engine.py','timeframes.py')


def digest(value):
    return hashlib.sha256(value).hexdigest()


def code():
    return {f:digest(Path(__file__).with_name(f).read_bytes()) for f in SOURCES}


def vector(p):
    return [p[k] for k in KEYS]+p['probabilities']+p['conditional_bps']


def lot(step):
    # Decimal grids matching the current venue profiles. Positive means reciprocal.
    if step==0:
        return 0
    if step>=1 and step==int(step):
        return -int(step)
    inv=round(1/step)
    if inv>10**8 or not inv or 1/inv!=step or 10**8%inv:
        raise ValueError('Unsupported grid. Use sequential_screen for this venue.')
    return inv


@dataclass
class Tape:
    meta: dict
    events: np.ndarray
    bars: np.ndarray
    terms: np.ndarray
    forecasts: np.ndarray
    signals: np.ndarray
    regimes: np.ndarray

    def save(self,path):
        path=Path(path)
        path.mkdir(parents=True,exist_ok=False)
        files={}
        for name,a in vars(self).items():
            if name=='meta':continue
            f=path/(name+'.npy')
            np.save(f,a,allow_pickle=False)
            with f.open('rb') as stream:
                files[name]=hashlib.file_digest(stream,'sha256').hexdigest()
        (path/'manifest.json').write_text(json.dumps(dict(metadata=self.meta,files=files),indent=2))

    @classmethod
    def load(cls,path):
        path=Path(path)
        reg=json.loads((path/'manifest.json').read_text())
        if reg['metadata']['code']!=code():
            raise ValueError('Rebuild after code changes')
        arrays={}
        for k,h in reg['files'].items():
            f=path/(k+'.npy')
            with f.open('rb') as stream:
                if hashlib.file_digest(stream,'sha256').hexdigest()!=h:
                    raise ValueError('Damaged tape')
            arrays[k]=np.load(f,mmap_mode='r',allow_pickle=False)
        return cls(reg['metadata'],**arrays)

    def actions(self,choices):
        # Each supplied (family,regime) applies to one traded instrument.
        if set(choices)!=set(self.meta['symbols']):
            raise ValueError('Specify every traded symbol exactly once')
        result=np.zeros(len(self.bars),np.int8)
        for k,sym in enumerate(self.meta['symbols']):
            family,regime=choices[sym]
            if family in ('relative','spread') and not self.meta['rules'][k]['peer']:
                raise ValueError('Peer not compiled')
            if family=='microstructure' and sym not in self.meta['book_symbols']:
                raise ValueError('Book not compiled')
            mask=self.bars[:,15]==k
            if regime!='any':mask &= self.regimes==REGIMES.index(regime)
            result[mask]=self.signals[mask,FAMILIES.index(family)]
        return result


def compile_tape(series,rules,higher=None,book=None):
    higher=higher or {}
    book=book or {}
    rules=sorted(rules,key=lambda r:r.symbol)
    symbols=[r.symbol for r in rules]
    if not 1<=len(set(symbols))==len(rules)<=4:
        raise ValueError('One to four distinct symbols required')
    frame=series[symbols[0]].frame
    if any(v.frame!=frame or v.symbol!=k for k,v in series.items()):
        raise ValueError('Mismatched symbol or frame')
    openings=sorted((b.start,k,i) for k,s in enumerate(symbols) for i,b in enumerate(series[s].bars))
    n=len(openings)
    idx={(k,i):j for j,(_,k,i) in enumerate(openings)}
    bars=np.zeros((n,18))
    signals=np.zeros((n,len(FAMILIES)),np.int8)
    regimes=np.zeros(n,np.uint8)
    forecasts=np.zeros((n,2,2,43))
    terms=[]
    events=[]
    excluded={}
    books=[]
    for k,r in enumerate(rules):
        s=r.symbol
        data=series[s]
        model=Forecaster(r)
        v=r.venue
        if v.profile and v.profile!=s:raise ValueError('Venue mismatch')
        if r.peer and (r.peer==s or r.peer not in series):raise ValueError('Missing peer')
        if r.higher and (s not in higher or higher[s].frame!=r.higher):raise ValueError('Higher frame missing')
        if all(f'{s}.{name}.5' in book for name in ('flow','imbalance')):books.append(s)
        terms.append([TICKS[s],FEE_RATES[s],r.exits.stop,r.exits.target,r.exits.trail,r.exits.bars,
                      v.min_order,v.min_units,v.max_units,v.long_only,500000./annual_bars(s,frame)])
        for i,b in enumerate(data.bars):
            j=idx[k,i]
            events.extend([(b.start,1,k,j),(b.end,0,k,j)])
            ctx=context(data,i,higher.get(s) if r.higher else None,series.get(r.peer),book)
            status=1 if not b.available else (2 if ctx is None else 0)
            bid=(b.o,b.h,b.l,b.c)
            if b.ask:
                sell,buy=bid,b.ask
            else:
                spread=v.spread_bps/10000
                sell=tuple(p*(1 if s=='EURUSD' else 1-spread/2) for p in bid)
                buy=tuple(p*(1+(spread if s=='EURUSD' else spread/2)) for p in bid)
            bars[j]=[status,i+1==len(data.bars),bool(data.issues[i]),*sell,*buy,
                     0 if ctx is None else ctx['risk'],lot(v.increment(b.start)),lot(v.increment(b.end-1)),
                     b.start,k,b.end,i]
            if not status:
                model.start(ctx,b)
                signals[j]=[ctx['signals'][f] for f in FAMILIES]
                regimes[j]=REGIMES.index(ctx['regime'])
                for side in (-1,1):
                    net=model.models[side]
                    for baseline in (0,1):
                        forecasts[j,int(side==1),baseline]=vector(net.predict(ctx['x'],bool(baseline)))
            model.close(b,data.issues[i])
        excluded[s]=model.excluded
    # Correlation is a function of the completed price history, independent of holdings.
    events.sort()
    points=np.zeros((2*n,10))
    for clock,group in itertools.groupby(enumerate(events),lambda t:t[1][0]):
        group=list(group)
        close=[z for z,e in group if not e[1]]
        corr=[1.]*6
        if any(e[1] and not bars[e[3],0] for _,e in group):
            for m,(a,b) in enumerate(itertools.combinations(symbols,2)):
                corr[m]=correlation(series[a],series[b],clock)
        for z,(_,opening,k,j) in group:
            day=(clock-1)//86400 if close and z==close[-1] else -1
            points[z]=[j,k,opening,day,*corr]
    meta=dict(symbols=symbols,frame=frame,rules=[asdict(r) for r in rules],excluded=excluded,
              book_symbols=books,code=code(),book=digest(repr(book).encode()),
              inputs={s.symbol+'_'+s.frame:digest(repr(s.bars).encode())
                      for s in [*series.values(),*higher.values()]})
    return Tape(meta,points,bars,np.array(terms,float),forecasts,signals,regimes)


def fixture(name,syms,frame):
    from time import perf_counter
    start=perf_counter()
    data={s:Series(s,frame,load_series(s,frame)) for s in syms}
    tape=compile_tape(data,[Rule(s,'momentum',screening_venue(s)) for s in syms])
    tape.save(ROOT/name)
    print(name,len(tape.bars),perf_counter()-start,flush=True)


if __name__=='__main__':
    fixture('daily',['BTCUSDT'],'1d')
    fixture('hourly',['BTCUSDT'],'1h')
    fixture('portfolio',['AAPL','EURUSD','BTCUSDT','ETHUSDT'],'1h')
