"""Exact projection of the declared 37-state family through blocked shorts and sparse FX.
Never infer trade-path uniqueness from the resulting upper bound.
"""
import math
from reduce07 import *

def partition(engine,state):
    # At a given partial history, replay EVERY open with the maximal
    # non-long choice (short). A first short splits that history into
    # short and cash branches for the corresponding state.
    ids=np.unique(state[state>=0])
    if len(ids)>15:raise ValueError('Sparse FX proof budget exceeded')
    groups=[]
    calls=0
    histories=set()
    for word in range(1<<len(ids)):
        longs=sum(1<<int(k) for j,k in enumerate(ids) if word>>j&1)
        pending=[(0,0)]
        while pending:
            force_short,force_cash=pending.pop()
            rule=np.array([1 if longs>>k&1 else 0 if force_cash>>k&1 else -1 for k in range(37)],dtype=np.int8)
            action=np.where(state>=0,rule[state],0).astype(np.int8)
            _,tr=engine.execute(action,True)
            calls+=1
            entered=np.flatnonzero((tr[:,1]>0)&(action<0))
            split=next((1<<int(state[j]) for j in entered if not (force_short>>int(state[j])&1)),0)
            if split:
                pending.extend([(force_short|split,force_cash),(force_short,force_cash|split)])
                continue
            # Every optional short failed to enter. A subset cannot alter
            # holdings, equity or neural history before its first different fill.
            identity=exposure(tr,action)[0]
            histories.add(identity)
            count=1<<(len(ids)-(longs|force_short|force_cash).bit_count())
            groups.append(dict(long=longs,short=force_short,cash=force_cash,fx_aliases=count,
                               path_sha=digest(identity)))
    assert sum(g['fx_aliases'] for g in groups)==3**len(ids)
    return groups,len(histories),calls

def representative(i,groups,free):
    """Return one signed policy for a projected class, in fixed structural order."""
    if not 0<=i<len(groups)*(1<<len(free)):raise IndexError(i)
    ix,word=divmod(i,1<<len(free))
    g=groups[ix]
    longs=int(g['long'])|sum(1<<k for j,k in enumerate(free) if word>>j&1)
    shorts=int(g['short'])
    return np.array([((longs>>j)&1)-((shorts>>j)&1) for j in range(37)],dtype=np.int8)

def main():
    spec,_=plan()
    assert spec==json.loads((DEST/'plan.json').read_text())
    fx=[]
    binary=set()
    for key,s,f in spec['cells']:
        folder=DEST/key
        info=json.loads((folder/'complete.json').read_text())
        assert info['hashes']['states.npy']==sha(folder/'states.npy')
        state=np.load(folder/'states.npy')
        if info['info']['all_cash']:continue
        if s=='EURUSD':fx.append((key,state))
        else:binary.update(map(int,state[state>=0]))
    assert len(fx)==1
    key,state=fx[0]
    fx_ids=set(map(int,state[state>=0]))
    assert fx_ids.issubset(binary)
    free=sorted(binary-fx_ids)
    tape=Tape.load(BATCH/'grid'/key)
    groups,histories,calls=partition(Engine(tape),state)
    count=len(groups)*(1<<len(free))
    total=sum(g['fx_aliases'] for g in groups)*3**(37-len(fx_ids))
    assert total==3**37
    report=dict(theoretical=str(total),fx_cell=key,fx_states=sorted(fx_ids),
                binary_states=free,unused=sorted(set(range(37))-binary),
                fx_signed=3**len(fx_ids),fx_calls=calls,fx_histories=histories,
                fx_groups=len(groups),classes=count,removed=str(total-count),
                caveat='Exact projected classes. Further trading duplicates may remain. Excludes short-rejection counters.')
    table(DEST/'fx_classes.csv',groups)
    dump(DEST/'projection.json',report)
    print(report)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()
