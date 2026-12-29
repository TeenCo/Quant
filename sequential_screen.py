"""Opt-in sequential screening. One specified strategy per symbol, no parameter search."""
from dataclasses import dataclass,asdict
from collections import Counter,deque
from pathlib import Path
import csv,hashlib,json,math
from datetime import datetime,timezone
import numpy as np
from payoff_network import PayoffNetwork,losses
from screen_context import Series,context,FAMILIES,load_series,book_data,ACTIVE_MINUTES
from screen_risk import Position,Portfolio,Limits,ExitPolicy,Venue,screening_venue


@dataclass
class Rule:
    symbol: str
    family: str
    venue: Venue
    exits: ExitPolicy=ExitPolicy()
    peer: str=None
    higher: str=None
    regime: str='any'

    def __post_init__(self):
        if self.family not in FAMILIES or self.regime not in ('any','volatile','trending','ranging'):
            raise ValueError('Unknown rule')
        if self.family in ('relative','spread') and not self.peer:
            raise ValueError('Peer required')


class Forecaster:
    """Track both directions for every eligible origin independently of portfolio decisions."""
    def __init__(self,rule):
        self.rule=rule
        self.pending=[]
        self.completed=deque()
        self.models={}
        self.excluded=0

    def start(self,ctx,b):
        while self.completed and self.completed[0][0]<=ctx['clock']:
            _,side,x,y=self.completed.popleft()
            self.models[side].observe(x,y['net_bps'],y['adverse'])
        for side in (-1,1):
            if side not in self.models:
                self.models[side]=PayoffNetwork(len(ctx['x']))
            p=Position(self.rule.symbol,side,b,ctx['risk'],self.rule.exits,self.rule.venue)
            if min(p.stop,p.target)>p.tick:
                self.pending.append((p,ctx['x']))

    def close(self,b,issues):
        held=[]
        for p,x in self.pending:
            outcome=p.step(b,issues)
            if outcome is None:
                held.append((p,x))
            elif outcome['suspect']:
                self.excluded+=1
            else:
                self.completed.append((b.end,p.side,x,outcome))
        self.pending=held


def annual_bars(sym,frame):
    if frame=='1w':
        return 52
    annual=365 if sym.endswith('USDT') else 252
    return annual*max(1,(390 if sym=='AAPL' else 1440)//ACTIVE_MINUTES[frame])


def report(trades,curve,limits,decisions,frame,syms):
    eq=np.array([limits.capital]+[v for t,v in curve])
    pnl=np.array([t['pnl'] for t in trades])
    wins=pnl[pnl>0]
    losses=-pnl[pnl<0]
    # Daily last marks, carrying cash and unchanged positions over inactive UTC days.
    days={}
    for t,v in curve:
        days[(t-1)//86400]=v
    values=[limits.capital]
    for day in range(min(days),max(days)+1):
        values.append(days.get(day,values[-1]))
    r=np.diff(values)/np.array(values[:-1])
    sr=float(np.mean(r)/np.std(r,ddof=1)*math.sqrt(365)) if len(r)>1 and r.std()>0 else None
    good=[t for t in trades if 'scores' in t]
    scores={name:{k:float(np.mean([t['scores'][name][k] for t in good]))
                  for k in good[0]['scores'][name]} for name in ('neural','frequency')} if good else {}
    return dict(frame=frame,symbols=syms,net=float(eq[-1]/limits.capital-1),
        sharpe=sr,drawdown=float(max(1-eq/np.maximum.accumulate(eq))),trades=len(trades),
        pf=float(wins.sum()/losses.sum()) if len(losses) else None,
        rr=float(wins.mean()/losses.mean()) if len(wins) and len(losses) else None,
        fees=sum(t['fees'] for t in trades),tick_cost=sum(t['tick_cost'] for t in trades),
        suspect_trades=sum(t['suspect'] for t in trades),decisions=dict(decisions),
        cash=sum(n for k,n in decisions.items() if k not in ('occupied','entered')),
        scored=len(good),scores=scores)


def replay(series,rules,higher=None,book=None,limits=Limits(),mode='neural'):
    higher=higher or {}
    by={r.symbol:r for r in rules}
    if not rules or len(by)!=len(rules) or mode not in ('fixed','capped','frequency','neural'):
        raise ValueError('Need one rule per traded symbol and a known sizing control')
    frame=series[rules[0].symbol].frame
    if any(v.frame!=frame or v.symbol!=k for k,v in series.items()):
        raise ValueError('Use one execution timeframe per portfolio')
    events=[]
    forecast={}
    quality={}
    for sym,rule in by.items():
        data=series[sym]
        if rule.peer and (rule.peer==sym or rule.peer not in series):
            raise ValueError('Missing or invalid peer')
        if rule.higher and (sym not in higher or higher[sym].frame!=rule.higher):
            raise ValueError('Missing confirmation series')
        if rule.family=='microstructure' and not all(f'{sym}.{k}.5' in (book or {}) for k in ('flow','imbalance')):
            raise ValueError('Timestamped order-book imbalance and flow required')
        forecast[sym]=Forecaster(rule)
        quality[sym]=dict(Counter(flag for flags in data.issues for flag in flags))
        for i,b in enumerate(data.bars):
            events.extend([(b.start,1,sym,i),(b.end,0,sym,i)])
    remaining=Counter(t for t,opening,_,_ in events if not opening)
    account=Portfolio(limits)
    decisions=Counter()
    curve,trades,signals=[],[],[]
    active,force={},{}
    peak_gross=peak_risk=0.
    regimes=Counter()
    for clock,opening,sym,i in sorted(events):
        rule=by[sym]
        if rule.venue.profile and rule.venue.profile!=sym:
            raise ValueError('Venue mismatch')
        data=series[sym]
        b=data.bars[i]
        model=forecast[sym]
        if not opening:
            model.close(b,data.issues[i])
            if sym in account.open:
                pos=account.open[sym]
                trade=pos.step(b,data.issues[i],i==len(data.bars)-1,force.get(sym,False) and b.available)
                if trade:
                    record=active.pop(sym)
                    trade['signal_index']=record['index']
                    if (trade['exit_size_ok'] and not trade['suspect'] and trade['reason'] not in ('end','risk_exit')
                            and record['neural']['history']>=30):
                        trade['scores']={key:losses(record[key],trade['net_bps'],trade['adverse'])
                                         for key in ('neural','frequency')}
                    trades.append(trade)
                    account.balance+=trade['pnl']
                    del account.open[sym]
            # Revalue simultaneous closes together, before orders at the same timestamp.
            if remaining[clock]==1:
                account.update()
                curve.append((clock,account.equity))
            remaining[clock]-=1
            continue
        force[sym]=account.halted
        ctx=context(data,i,higher.get(sym) if rule.higher else None,series.get(rule.peer),book)
        occupied=sym in account.open
        if not b.available or ctx is None:
            decisions['occupied' if occupied else ('no_open' if not b.available else 'history_quality')]+=1
            continue
        model.start(ctx,b)
        regimes[ctx['regime']]+=1
        side=ctx['signals'][rule.family]
        if occupied:
            decisions['occupied']+=1
            continue
        if not side or rule.regime not in ('any',ctx['regime']):
            decisions['no_signal']+=1
            continue
        nn=model.models[side]
        record=dict(index=len(signals),symbol=sym,family=rule.family,side=side,start=clock,
                    cutoff=ctx['clock'],book_cutoff=clock-1 if book else None,
                    regime=ctx['regime'],higher_move=ctx['higher_move'],
                    neural=nn.predict(ctx['x']),frequency=nn.predict(ctx['x'],True))
        p=Position(sym,side,b,ctx['risk'],rule.exits,rule.venue)
        status=account.allocate(p,series,record['frequency' if mode=='frequency' else 'neural'],
                                mode,annual_bars(sym,frame))
        record.update(status=status,notional=p.units*p.entry if status=='entered' else 0.)
        signals.append(record)
        decisions[status]+=1
        if status=='entered':
            active[sym]=record
            peak_gross=max(peak_gross,sum(a.exposure for a in account.open.values())/account.equity)
            peak_risk=max(peak_risk,sum(a.stop_risk for a in account.open.values())/account.equity)
    assert not account.open and decisions['entered']==len(trades)
    summary=report(trades,curve,limits,decisions,frame,sorted(by))
    summary.update(regimes=dict(regimes),quality=quality,halted=bool(account.halted),mode=mode,
                   peak_entry_gross=peak_gross,peak_entry_risk=peak_risk,
                   exit_size_failures=sum(not t['exit_size_ok'] for t in trades),
                   simulated_lots=[s for s,r in by.items() if not r.venue.step or not (r.venue.min_order or r.venue.min_units)],
                   excluded_labels={s:m.excluded for s,m in forecast.items()})
    return dict(summary=summary,trades=trades,signals=signals,equity=curve)


def run(plan,output):
    if set(plan)-{'frame','rules','limits','mode','book','start','until'}:
        raise ValueError('Unknown screen plan fields')
    rules=[]
    for spec in plan['rules']:
        r=dict(spec)
        r['venue']=screening_venue(r['symbol']) if r.get('venue','screen')=='screen' else Venue(**r['venue'])
        r['exits']=ExitPolicy(**r.get('exits',{}))
        rules.append(Rule(**r))
    def read(sym,frame):
        return Series(sym,frame,load_series(sym,frame,plan.get('start'),plan.get('until')))
    syms={r.symbol for r in rules}|{r.peer for r in rules if r.peer}
    series={sym:read(sym,plan['frame']) for sym in sorted(syms)}
    higher={r.symbol:read(r.symbol,r.higher) for r in rules if r.higher}
    book=book_data(plan['book']) if plan.get('book') else {}
    limits=Limits(**plan.get('limits',{}))
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    def save(name,obj):
        (output/name).write_text(json.dumps(obj,allow_nan=False,default=lambda v:v.item()),encoding='utf8')
    def fingerprint(rows):
        return hashlib.sha256(repr(rows).encode()).hexdigest()
    sources=['sequential_screen.py','screen_context.py','screen_risk.py','payoff_network.py',
             'history_reader.py','parameter_engine.py','research_engine.py','timeframes.py']
    save('plan.json',dict(plan=plan,limits=asdict(limits),rules=[asdict(r) for r in rules],
        code={f:hashlib.sha256(Path(__file__).with_name(f).read_bytes()).hexdigest() for f in sources},
        created=datetime.now(timezone.utc).isoformat(),
        data={s.symbol+'_'+s.frame:fingerprint(s.bars) for s in [*series.values(),*higher.values()]},
        book_digest=fingerprint(book)))
    result=replay(series,rules,higher,book,limits,plan.get('mode','neural'))
    for k,v in result.items():
        save(k+'.json',v)
    with (output/'forecasts.csv').open('x',newline='') as file:
        keys=['index','symbol','family','side','start','cutoff','book_cutoff','regime','status','notional']
        fields=['history','p_win','p_loss','p_flat','win_bps','loss_bps','rr','ev_bps',
                'uncertainty_bps','p_adverse','q05_bps','q50_bps','q95_bps']
        writer=csv.writer(file)
        writer.writerow(keys+fields+['frequency_'+k for k in fields])
        for row in result['signals']:
            writer.writerow([row[k] for k in keys]+[row[m][k] for m in ('neural','frequency') for k in fields])
    return result['summary']


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('plan',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    print(run(json.loads(args.plan.read_text()),args.output))
