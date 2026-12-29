"""Rebuild cross-asset features and expose a separate verified replay grid."""
from reduce07 import (np,Path,sha,dump,table,plan,DEST,BATCH,Engine,Tape,COLUMNS,
                      read,probes,states,exposure,digest,IDS,json,base)
from gap_sources07 import OUT
from functools import lru_cache
import features07_context as context
import features07_flow as flow
from unittest.mock import patch
from contextlib import ExitStack
from audit_reduce07 import summary
from witness07 import check_cell
from rebuild_spot07 import rebuild,pd,spot_dir

original=context.source
@lru_cache(None)
def source(s,f):
    if not s.endswith('USDT'):return original(s,f)
    b=rebuild(s,f)[0]
    b['clean']=b.valid
    b.loc[~b.clean,['o','h','l','c']]=np.nan
    return b

def tape(key,s,f):
    if not s.endswith('USDT'):return Tape.load(BATCH/'grid'/key)
    root=spot_dir(s,f)
    t=Tape.load(root/'tape')
    if sha(root/'bars.csv')!=t.meta['reconciled']:raise ValueError('Changed spot data')
    return t

def build():
    spec,_=plan()
    assert spec==json.loads((DEST/'plan.json').read_text())
    rows=[]
    # Restrict the replacement source to this offline build process. Leave
    # every pinned original function and cache intact for historical replays.
    with ExitStack() as stack:
        for module in (context,base,flow):stack.enter_context(patch.object(module,'source',source))
        for key,s,f in reversed(spec['cells']):
            b=source(s,f)
            a,valid=base.decision_matrix(s,f,b)
            if s.endswith('USDT'):
                raw=pd.read_csv(spot_dir(s,f)/'bars.csv',float_precision='round_trip')
                np.testing.assert_array_equal(raw.start,b.start)
                obs=flow.volume(s,f,raw,b)
                v=obs.reindex(columns=flow.V).shift(2).to_numpy(dtype=float,copy=True)
                v[~valid|~raw.valid.shift(2,fill_value=False).to_numpy()]=np.nan
            else:
                _,v=read(s,f,spec['dependencies'])
            values=np.column_stack([a,v])
            eligible=valid&b.available.to_numpy()
            assert values.shape==(len(b),437) and not np.isinf(values).any()
            file=OUT/(key+'.npz')
            np.savez(file,values=values,eligible=eligible,start=b.start.to_numpy()*60)
            rows.append(dict(key=key,rows=len(b),eligible=int(sum(eligible)),sha256=sha(file)))
            print(key,len(b),flush=True)
    table(OUT/'features.csv',rows)

def audit():
    spec,pol=plan()
    assert spec==json.loads((DEST/'plan.json').read_text())
    meta=pd.read_csv(OUT/'features.csv').set_index('key')
    found={}
    paths=[]
    links=[]
    coverage=np.zeros(437,dtype=int)
    observed=set()
    for key,s,f in spec['cells']:
        t=tape(key,s,f)
        file=OUT/(key+'.npz')
        assert sha(file)==meta.loc[key,'sha256']
        with np.load(file) as data:
            x,ready=data['values'],data['eligible']
            np.testing.assert_array_equal(data['start'],t.bars[:,14])
        np.testing.assert_array_equal(ready,t.bars[:,0]==0)
        for code,name in enumerate(base.GROUPS['P20'][:3],1):
            np.testing.assert_array_equal(x[ready,base.NAMES.index(name)],t.regimes[ready]==code)
        st=states(t.bars,ready,t.regimes)
        observed.update(map(int,st[ready]))
        coverage+=np.isfinite(x[ready]).sum(axis=0)
        if s.endswith('USDT') and f in ('30m','1h','4h','1d') and len(found)<35:
            check_cell(key,found,t=t,state=st)
        engine=Engine(t)
        seen={}
        for name,valid,sig in probes(x[:,:366],x[:,366:],ready,st,pol):
            if not valid.any():continue
            out,tr=engine.execute(sig,True)
            h=digest(exposure(tr,sig)[0])
            assert not out['exit_size_failures']
            if h not in seen and out['trades']:
                paths.append(dict(key=key,rule=name,path_sha=h,**out))
            links.append(dict(key=key,rule=name,path=seen.setdefault(h,name)))
        print(key,len(seen),flush=True)
    assert set(found)==observed==set(range(37))-{25,36}
    assert coverage.min()>0
    table(OUT/'replayed.csv',paths)
    table(OUT/'aliases.csv',links)
    table(OUT/'witness.csv',list(found.values()))
    report=dict(summary=summary(paths,'reconciled'),trades=int(sum(p['trades'] for p in paths)),
        suspect=int(sum(p['suspect_trades'] for p in paths)),signed=len(links),observed_states=len(found),
        eligible=int(meta.eligible.sum()),features=len(coverage),exit_errors=0,original_plan=sha(DEST/'plan.json'),
        hashes={str(p):sha(p) for p in [OUT/'features.csv',OUT/'replayed.csv',OUT/'aliases.csv',OUT/'witness.csv',
        OUT/'spot_proof.json',Path(__file__),Path('rebuild_spot07.py'),*OUT.glob('*USDT_*/tape/manifest.json')]})
    dump(OUT/'replay.json',report)
    print(report['summary'],report['suspect'],flush=True)

if __name__=='__main__':
    import sys
    if not __debug__:raise RuntimeError('Assertions required')
    if sys.argv[1:]==['audit']:audit()
    elif not sys.argv[1:]:build()
    else:raise ValueError('Use no arguments or audit')
