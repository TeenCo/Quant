"""Diagnostic attribution using Seed 5 trade frequencies. No rule selection or fitting."""
import csv
import numpy as np
from seed05_features import KEYS,ROOT,WIDTHS,SIDE,library,size,TICKS,FEE_RATES,digest
import json

OUT=ROOT.parent/'pre_seed_06'


def weights(d):
    # Uniformly averaging the grid gives each state rule equal weight within its state.
    w=np.zeros(len(d['ok']))
    for state,choices in enumerate(np.split(library(),np.cumsum(WIDTHS)[:-1])):
        idx=np.flatnonzero((d['state']==state)&d['ok'])
        v=d['votes'][idx].T
        hits=np.zeros(len(idx),int)
        for rule in choices:
            a,b,c=[v[abs(i)-1] if i>0 else ~v[-i-1] for i in rule]
            hits+=(a&b)|((a|b)&c)
        w[idx]=hits/len(choices)
    return w


def audit():
    OUT.mkdir(exist_ok=True)
    hashes=json.loads((ROOT/'checksums.json').read_text())
    rows=[]
    for sym,f in KEYS:
        name=sym+'_'+f
        for ext in ('.npz','.npy'):
            assert digest(ROOT/(name+ext))==hashes[name+ext]
        with np.load(ROOT/(name+'.npz')) as file:
            d=dict(file)
        bars=np.load(ROOT/(name+'.npy'))
        w=weights(d)
        baseline=size(d['base'],d['risk'],d['annual'])
        # Current-bar completeness is an after-the-fact quality diagnostic only.
        mask=d['ok'] & (d['hist']>=30)
        for s,side in enumerate(SIDE):
            prior=json.loads((ROOT/(name+'_'+side+'.json')).read_text())
            np.testing.assert_allclose(w.sum(),prior['mean_trades'])
            np.testing.assert_allclose((w*d['pnl'][:,s]).sum()/1e10,prior['mean_net'],atol=1e-10)
            sign=1-2*s
            entry=bars[8:,2]+sign*TICKS[sym]
            exit_price=bars[8:,5]-sign*TICKS[sym]
            ret=(sign*(exit_price-entry)-FEE_RATES[sym]*(entry+exit_price))/entry
            y=ret[mask]>0
            def bps(notional):
                return np.average(ret,weights=w*notional)*10000
            def loss(p):
                return ((p[mask,s]-y)**2).mean()
            neural=d['notional'][:,s]
            rows.append(dict(symbol=sym,frame=f,side=side,mean_trades=w.sum(),
                neural_bps=bps(neural),frequency_bps=bps(baseline[:,s]),constant_bps=bps(1.),
                cap_only_bps=bps(neural/(.25+.75*d['p'][:,s])),
                neural_brier=loss(d['p']),frequency_brier=loss(d['base']),scored=mask.sum(),
                incomplete_share=np.average(1-bars[8:,7],weights=w) if f!='1d' else None))
    assert len(rows)==48
    with (OUT/'sizing.csv').open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print('frame neural frequency constant cap-only Brier difference, equal weight by side and market')
    for f in dict.fromkeys(r['frame'] for r in rows):
        sub=[r for r in rows if r['frame']==f]
        scores=np.mean([[r[k] for k in ('neural_bps','frequency_bps','constant_bps','cap_only_bps','neural_brier','frequency_brier')] for r in sub],axis=0)
        print(f,*np.round(scores[:4],5),round(scores[4]-scores[5],7))
    print('neural lower Brier',sum(r['neural_brier']<r['frequency_brier'] for r in rows))
    print('neural higher bps than frequency',sum(r['neural_bps']>r['frequency_bps'] for r in rows))


if __name__=='__main__':
    audit()
