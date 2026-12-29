"""One-cell audit and passive reference for the frozen Round 7 design."""
import json
from batch_replay import COLUMNS, Engine
from dependence07 import daily, exposure, DAYS, np, OUT, ROOT, pd
from interruptions07 import attribute
from replay_reconciled07 import ReconciledReplay07
from round07_generator import schedule
from round07_guard import digest


def lot(q,g):
    if g==0:
        return q
    if g<0:
        return np.floor(q/-g)*-g
    n = np.floor(q*g)
    return (n-1)/g if n/g>q else ((n+1)/g if (n+1)/g<=q else n/g)


def legal(q,price,r,g):
    return price>0 and q>0 and r[7]<=q<=r[8] and q*price>=r[6] and lot(q,g)==q


def returns(b,marks,net):
    if not np.isfinite(marks).all() or (marks<=0).any():
        raise ValueError('Broken marks')
    y = daily(b[:,16],marks,10000.)
    if not np.isclose(np.prod(1+y)-1,net,rtol=0,atol=1e-10):
        raise ValueError('Unreconciled daily equity')
    return y


def passive(t,causes):
    b,r = t.bars,t.terms[0]
    tick,fee = r[:2]
    opens = np.flatnonzero(b[:,0]==0)
    if not len(opens):
        return None,dict(status='no_open')
    i = int(opens[0])
    entry = b[i,7]+tick
    q = lot(min(r[8],2000/(entry*(1+fee))),b[i,12])
    if not legal(q,entry,r,b[i,12]) or q*entry*(1+fee)>2000+1e-10:
        return None,dict(status='invalid_entry')
    # The corrected tape contains executable bar closes even during warmup.
    exit_price = b[-1,6]-tick
    if not legal(q,exit_price,r,b[-1,13]):
        raise ValueError('Invalid passive exit')
    prices = b[i:,6]-tick
    marks = np.full(len(b),10000.)
    marks[i:] += q*(prices-entry-fee*(entry+prices))
    fees = q*fee*(entry+exit_price)
    net = (q*(exit_price-entry)-fees)/10000
    flags = {int(j):causes[j] for j in np.flatnonzero(b[:,2]) if j>=i}
    return returns(b,marks,net),dict(status='available',start=i,end=len(b)-1,
        quantity=q,entry=entry,exit=exit_price,fees=fees,tick_cost=2*q*tick,net=net,flags=flags)


def audited(engine,signal,causes):
    out,tr = engine.execute(signal,True)
    b,r = engine.tape.bars,engine.tape.terms[0]
    tick,fee = r[:2]
    identity,mask = exposure(tr,signal)
    ex = np.flatnonzero(tr[:,3])
    en = tr[ex,7].astype(int)
    q = tr[en,1]
    entry,price = tr[en,2],tr[ex,4]
    side = signal[en]
    if (out['exit_size_failures'] or out['trades']!=mask[2] or (side==0).any()
            or (b[en,0]!=0).any() or (q<=0).any() or (price<=0).any()):
        raise ValueError('Invalid trade')
    np.testing.assert_array_equal(entry,np.where(side>0,b[en,7]+tick,b[en,3]-tick))
    # Independently price the exit reason at the executable side. Trailing
    # stops use completed bars only, excluding the bar that crosses the stop.
    reason = tr[ex,3]
    dist = entry*b[en,11]
    stop = side*entry-r[2]*dist
    trailing = np.flatnonzero(reason==5)
    if trailing.size:
        for offset in range(int(r[5])-1):
            k = trailing[en[trailing]+offset<ex[trailing]]
            mark = b[en[k]+offset,np.where(side[k]>0,6,10)]
            stop[k] = np.maximum(stop[k],side[k]*mark-r[4]*dist[k])
    expected = np.select([reason<=3,reason<=5,reason==6,reason<=8],
        [np.where(side>0,b[ex,3],b[ex,7]),side*stop,entry+side*r[3]*dist,
         np.where(side>0,b[ex,6],b[ex,10])],default=np.nan)
    np.testing.assert_allclose(price,expected-side*tick,rtol=1e-13,atol=1e-12)
    decisions = np.bincount(tr[:,0].astype(int),minlength=10)
    np.testing.assert_array_equal([decisions[0],decisions[1:8].sum(),decisions[9],*decisions[4:8]],
        [out[k] for k in ('trades','cash','occupied','drawdown_reject','short_unavailable',
                          'risk_limit','order_minimum')])
    fees = q*fee*(entry+price)
    pnl = q*side*(price-entry)-fees
    np.testing.assert_allclose(pnl,tr[ex,5],rtol=1e-10,atol=1e-9)
    np.testing.assert_allclose([fees.sum(),2*tick*q.sum(),pnl.sum()/10000],
        [out['fees'],out['tick_cost'],out['net']],rtol=1e-10,atol=1e-10)
    review = attribute(tr,b[:,2],causes)
    if sum(review.values())!=out['suspect_trades']:
        raise ValueError('Flag mismatch')
    return (returns(b,tr[:,6],out['net']), [out[k] for k in COLUMNS],
            digest(identity),json.dumps(review,sort_keys=True),decisions)


def load_cell(key):
    runner = ReconciledReplay07(key,workers=1)
    t = runner.tape
    issues = pd.read_csv(OUT/'bar_causes.csv')
    causes = {int(a.index):a.causes.split('+') for a in issues[issues.key==key].itertuples(index=False)}
    if set(causes)!=set(np.flatnonzero(t.bars[:,2])):
        raise ValueError('Review clock mismatch')
    return (runner,Engine(t,mode='fixed',workers=1),causes,np.load(ROOT/(key+'_states.npy')))


def replay(cell,rules):
    runner,fixed,causes,st = cell
    counts,signatures,results = [],[],[]
    for rule in rules:
        valid,sig = schedule(rule,st,runner.eligible,runner.tape.regimes,runner.values)
        counts.append(valid.sum())
        signatures.append(digest(valid.tobytes()+sig.tobytes()))
        results.extend([audited(e,sig,causes) for e in (runner.engine,fixed)])
    y,metrics,paths,flags,decisions = zip(*results)
    n = len(rules)
    return dict(valid=np.array(counts),schedule=np.array(signatures),
        daily=np.array(y).reshape(n,2,DAYS),metrics=np.array(metrics).reshape(n,2,len(COLUMNS)),
        paths=np.array(paths).reshape(n,2),flags=np.array(flags).reshape(n,2),
        decisions=np.array(decisions).reshape(n,2,10))
