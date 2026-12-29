"""Lower bound for distinguishable binary decisions from guaranteed-flat origins."""
from reduce07 import *
from dataclasses import replace

def check_cell(key,found,*,t=None,state=None):
    if t is None:t=Tape.load(BATCH/'grid'/key)
    if state is None:state=np.load(DEST/key/'states.npy')
    assert len(state)==len(t.bars)
    assert t.terms.shape==(1,11) and t.terms[0,9] and t.terms[0,5]==4
    assert np.all(t.events[::2,2]==1) and np.all(t.events[1::2,2]==0)
    assert np.array_equal(t.events[:,0],np.repeat(np.arange(len(state)),2))
    assert Limits().capital==10000 and Limits().drawdown==.1
    # The size function for a flat account is nondecreasing. Over the certified
    # equity interval, matching rounded sizes at both endpoints fix the path.
    variation=0.
    possible=[]
    for j in np.flatnonzero(state>=0):
        k=int(state[j])
        possible=[row for row in possible if row[1]>=j]
        end=min(j+4,len(state))
        ev=t.events[2*j:2*end].copy()
        ev[:,0]-=j
        sub=replace(t,events=ev,bars=t.bars[j:end],forecasts=t.forecasts[j:end])
        a=np.zeros(end-j,dtype=np.int8)
        a[0]=1
        traces=[]
        for capital in (9000.,11000.):
            out,tr=Engine(sub,Limits(capital=capital)).execute(a,True)
            if out['halted']:return
            traces.append(tr)
        left,right=traces
        # A non-entry caused by a minimum at the upper end implies no entry
        # throughout. The venue caps quantity at max_units before validation.
        if left[0,1]!=right[0,1]:return
        if not left[0,1]:continue
        assert np.array_equal(left[:,:6],right[:,:6])
        # Every possible position has a standalone path. Adding absolute
        # variation even for mutually exclusive starts is conservative.
        movement=np.abs(np.diff(np.r_[9000.,left[:,6]])).sum()+1e-6
        if variation+movement>=999.:return
        if k not in found and all(prev==k for prev,exit_bar in possible):
            # For two equal histories differing on k, no prior position
            # initiated by k could be common (one policy never enters on k).
            found[k]=dict(state=k,cell=key,bar=int(j),prior_variation_bound=variation,
                          quantity=float(left[0,1]),prior_possible=len(possible))
        possible.append((k,int(j+np.flatnonzero(left[:,3])[0])))
        variation+=movement
        if len(found)==35:return

def main():
    spec,_=plan()
    assert json.loads((DEST/'plan.json').read_text())==spec
    upper=json.loads((DEST/'projection.json').read_text())
    assert upper['classes']==2**35
    found={}
    for key,s,f in spec['cells']:
        if s.endswith('USDT') and f in ('30m','1h','4h','1d'):
            check_cell(key,found)
            print(key,len(found),flush=True)
            if len(found)==35:break
    assert set(found).isdisjoint(upper['unused'])
    table(DEST/'witness.csv',list(found.values()))
    print('unproven',sorted(set(range(37))-set(found)-set(upper['unused'])))
    print('lower bound',2**len(found))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()
