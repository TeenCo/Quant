"""Lossless aliases and descriptive similarity groups. No score-driven selection."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import csv,json,hashlib,gc
from datetime import datetime
from pathlib import Path
import numpy as np
from features07_flow import read,base,ROOT,IDS,NAMES,FRAMES,SYMBOLS
from prepare07 import HOME,sha,LO,HI
from batch_replay import Engine,Tape,DLL,ROOT as BATCH,COLUMNS,Limits

DEST=HOME/'reduction'
SEED=707
SAMPLE=256
DAYS=(HI-LO)//86400
PLAN=dict(window_utc=[LO,HI],state_count=37,assignments=3**37,
    states='0 unchanged latest completed close. Otherwise 1 + 12*(regime-1) + 6*up + positive count in preceding five returns',
    sample=SAMPLE,seed=SEED,probes='Per feature: direction of change versus previous decision row and its inverse. Missing and ties abstain.',
    eligibility='Original clean history and open availability. Block EURUSD weekly.',
    intent='Single instrument. Long-only short orders have zero exposure. Track their separate rejection counts.',
    behaviour='First canonical path with signed entry AND occupied-bar Jaccard >=0.90',
    dependence='Greedy first anchor with absolute daily marked-return Pearson >=0.90. Require >=30 trades and >=30 nonzero days. Sparse series ungrouped.',
    representative_order='Cash, feature catalogue ID order (direct then inverse), then fixed random policy order. No return ranking.',
    risk=vars(Limits()),mode='neural',scope='Within cell only. No independence claims or screen.')

def digest(x):
    return hashlib.sha256(x).hexdigest()

def dump(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,indent=2,allow_nan=False))
    tmp.replace(path)

def table(path,rows):
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)

def states(b,eligible,regime):
    state=np.full(len(b),-1,dtype=np.int8)
    i=np.flatnonzero(eligible)
    assert (i>=14).all()
    c=b[:,6]
    j=i-2
    up=c[j]>c[j-1]
    count=sum((c[j-k]>c[j-k-1]).astype(np.int8) for k in range(1,6))
    v=1+12*(regime[i].astype(int)-1)+6*up+count
    state[i]=np.where(c[j]==c[j-1],0,v)
    assert ((state[i]>=0)&(state[i]<37)).all()
    return state

def probes(a,v,eligible,state,policies):
    yield 'cash',eligible,np.zeros(len(eligible),dtype=np.int8)
    for code,x in zip(IDS,[*a.T,*v.T],strict=True):
        ok=np.isfinite(x)
        valid=eligible&ok&np.r_[False,ok[:-1]]
        signal=np.zeros(len(x),dtype=np.int8)
        j=np.flatnonzero(valid)
        signal[j]=(x[j]>x[j-1]).astype(np.int8)-(x[j]<x[j-1]).astype(np.int8)
        yield code+'+',valid,signal
        yield code+'-',valid,-signal
    for i,actions in enumerate(policies):
        yield f'S{i:03}',eligible,np.where(eligible,actions[state],0).astype(np.int8)

def packed(mask):
    return int.from_bytes(np.packbits(mask,bitorder='little').tobytes(),'little')

def exposure(tr,signal):
    exits=np.flatnonzero(tr[:,3])
    entries=tr[exits,7].astype(int)
    assert np.array_equal(entries,np.flatnonzero(tr[:,1]))
    q=tr[entries,1]*signal[entries]
    # The tape fixes every intermediate mark and the execution environment.
    identity=np.column_stack((entries,exits,q,tr[entries,2],tr[exits,4],tr[exits,3])).tobytes()
    begin=np.zeros(len(signal)+1,dtype=np.int16)
    begin[entries]+=signal[entries]
    begin[exits+1]-=signal[entries]
    held=begin[:-1].cumsum()
    assert np.max(abs(held))<=1
    entry=packed(tr[:,1]>0)
    longs=packed(held>0)
    shorts=packed(held<0)<<len(held)
    occupied=longs|shorts
    signed_entries=occupied&(entry|(entry<<len(held)))
    return identity,(signed_entries,occupied,len(entries),occupied.bit_count())

def similar(a,b):
    # 10 * intersection >= 9 * union, separately for both signed masks.
    for i in range(2):
        m,n=a[i+2],b[i+2]
        if 10*min(m,n)<9*max(m,n) or 19*(a[i]&b[i]).bit_count()<9*(m+n):
            return False
    return True

def groups(paths,masks,returns):
    active=[k for k in paths if masks[k][2]]
    anchors=[]
    for k in active:
        anchor=next((x for x in anchors if similar(masks[k],masks[x])),None)
        if anchor is None:
            anchors.append(k)
            anchor=k
        paths[k]['behaviour']=anchor
    # Compute correlations for every supported exact path, including members
    # of behaviour clusters. Similarity is never used to delete observations.
    valid=[k for k in active if masks[k][2]>=30 and np.count_nonzero(returns[k])>=30
           and np.std(returns[k])>0]
    reps=[]
    rank=0.
    if valid:
        y=np.stack([returns[k] for k in valid])
        y-=y.mean(axis=1,keepdims=True)
        y/=np.linalg.norm(y,axis=1,keepdims=True)
        corr=y@y.T
        rank=len(valid)**2/float((corr**2).sum())
        for i,k in enumerate(valid):
            j=next((h for h in reps if abs(corr[i,h])>=.90),None)
            if j is None:
                reps.append(i)
                j=i
            paths[k]['dependency']=valid[j]
            paths[k]['anchor_corr']=float(corr[i,j])
    # Nested workload suggestion keeps every sparse behavioural anchor.
    index={k:i for i,k in enumerate(valid)}
    selected=[]
    for k in anchors:
        if paths[k]['dependency']=='':
            selected.append(k)
            continue
        i=index[k]
        match=next((h for h in selected if paths[h]['dependency']!='' and abs(corr[i,index[h]])>=.90),None)
        if match is None:selected.append(k)
        else:paths[k]['joint']=match
    for k in active:
        h=paths[k]['behaviour']
        paths[k]['joint']=paths[h]['joint'] or h
    return dict(active=len(active),behaviour=len(anchors),supported=len(valid),sparse=len(active)-len(valid),
                dependency=len(reps),participation_ratio=rank,combined=len(selected))

def run_cell(key,s,f,policies,folder,dep):
    t=Tape.load(BATCH/'grid'/key)
    a,v=read(s,f,dep)
    ready=a['eligible']
    assert np.array_equal(t.bars[:,14],a['start_s']) and np.array_equal(ready,t.bars[:,0]==0)
    assert (t.bars[:,14]>=LO).all() and (t.bars[:,16]<=HI).all()
    assert (t.terms[0,9]!=0)==(s!='EURUSD')
    assert np.all(t.events[1::2,2]==0) and np.array_equal(t.events[1::2,0],np.arange(len(ready)))
    state=states(t.bars,ready,t.regimes)
    hist=np.bincount(state[ready],minlength=37)
    seen=np.count_nonzero(hist)
    np.save(folder/'states.npy',state,allow_pickle=False)
    first,idx=np.unique((t.bars[::-1,16].astype('i8')-1-LO)//86400,return_index=True)
    day_index=len(ready)-1-idx
    engine=Engine(t)
    # A first trade must be affordable at starting equity. If neither constant
    # direction ever enters, induction proves all paths stay in cash.
    constant=[engine.execute(np.full(len(ready),side,dtype=np.int8),True) for side in (-1,1)]
    frozen=all(out['trades']==0 for out,tr in constant)
    structural={}
    signed={}
    intents={}
    histories={}
    paths={}
    masks={}
    returns={}
    rows=[]
    for name,valid,signal in probes(a['values'],v,ready,state,policies):
        if not valid.any():
            rows.append(dict(rule=name,status='unsupported',observed=0,signals=0,structural='',signed='',intent='',path='',blocked_short=0,halt_reject=0))
            continue
        raw=signal.tobytes()
        masked=(np.packbits(valid).tobytes(),raw)
        # Exact within-sample predicate equality including valid masks.
        rule=structural.setdefault(masked,name)
        sig=signed.setdefault(raw,name)
        intent=np.maximum(signal,0) if t.terms[0,9] else signal
        ref=intent.tobytes()
        if ref not in intents and frozen and intents:
            intents[ref]=(name,'cash',intents[bytes(len(ready))][2])
        if ref not in intents:
            out,tr=engine.execute(intent,True)
            identity,mask=exposure(tr,intent)
            assert mask[2]==out['trades']
            k=histories.setdefault(identity,name)
            if k==name:
                path=dict(rule=k,behaviour='',dependency='',anchor_corr='',joint='',path_sha=digest(identity),**out)
                paths[k]=path
                masks[k]=mask
                equity=np.full(DAYS,np.nan)
                equity[first]=tr[day_index,6]
                ind=np.maximum.accumulate(np.where(np.isnan(equity),0,np.arange(1,DAYS+1)))
                levels=np.r_[engine.limits.capital,equity][ind]
                returns[k]=levels/np.r_[engine.limits.capital,levels[:-1]]-1
                assert np.isclose(levels[-1]/engine.limits.capital-1,out['net'],atol=1e-12)
            else:
                for col in ('net','trades','fees','drawdown','cash','occupied','tick_cost'):
                    assert paths[k][col]==out[col]
            intents[ref]=(name,k,packed(tr[:,0]==3))
        representative,k,free=intents[ref]
        # Only idle slots with no other rejection could have rejected a short.
        shorts=(packed(signal<0)&free).bit_count() if t.terms[0,9] else 0
        halt=0
        if paths[k]['halted'] and shorts:
            # Venue checks follow the drawdown gate on a halted path.
            exact=engine.execute(signal)[0]
            shorts=int(exact[COLUMNS.index('short_unavailable')])
            halt=int(exact[COLUMNS.index('drawdown_reject')])
        else:halt=int(paths[k]['drawdown_reject'])
        if frozen:
            shorts=int(np.sum((signal<0)&(constant[0][1][:,0]==5)))
        rows.append(dict(rule=name,status='available',observed=int(valid.sum()),signals=int(np.count_nonzero(signal)),
                         structural=rule,signed=sig,intent=representative,path=k,blocked_short=shorts,halt_reject=halt))
    size=groups(paths,masks,returns)
    table(folder/'aliases.csv',rows)
    table(folder/'paths.csv',list(paths.values()))
    np.save(folder/'daily_returns.npy',np.stack(list(returns.values())),allow_pickle=False)
    info=dict(cell=key,eligible=int(ready.sum()),attempted=len(rows),available=sum(bool(r['path']) for r in rows),
              predicates=len(structural),signed=len(signed),intents=len(intents),histories=len(paths),all_cash=int(frozen),intent_replays=1 if frozen else len(intents),**size,
              reachable=int(seen),ternary=str(3**int(seen)),venue_intents=str((3 if s=='EURUSD' else 2)**int(seen)))
    dump(folder/'complete.json',dict(info=info,states=hist.tolist(),hashes={p.name:sha(p) for p in folder.iterdir()
         if p.suffix in ('.csv','.npy')}))
    return info

def plan():
    policies=np.random.default_rng(SEED).integers(-1,2,(SAMPLE,37),dtype=np.int8)
    assert len(set(map(bytes,policies)))==SAMPLE
    cells=[]
    for i,(f,s) in enumerate((f,s) for f in FRAMES for s in SYMBOLS):
        if (s,f)==('EURUSD','1w'):continue
        cells.append((f'{i:02}_{s}_{f}',s,f))
    files=[Path(__file__),Path('batch_replay.py'),Path('screen_tape.py'),Path('features07_flow.py'),DLL,ROOT/'coverage.csv']
    for key,s,f in cells:
        files+=[ROOT/f'{s}_{f}'/'manifest.json',BATCH/'grid'/key/'manifest.json']
    return dict(design=PLAN,inputs={str(file):sha(file) for file in files},cells=[list(x) for x in cells],
                policy_sha=digest(policies.tobytes()),dependencies=base.dependencies()),policies

def execute(dest=DEST):
    if not __debug__:raise RuntimeError('Assertions required')
    spec,policies=plan()
    dest.mkdir(exist_ok=True,parents=True)
    file=dest/'plan.json'
    if file.exists():
        if json.loads(file.read_text())!=spec:raise ValueError('Changed plan or artifacts')
        np.testing.assert_array_equal(np.load(dest/'policies.npy'),policies)
    else:
        np.save(dest/'policies.npy',policies,allow_pickle=False)
        dump(file,spec)
    results=[]
    all_states=set()
    tradable_states=set()
    tradable_fx=set()
    fx_states=set()
    for key,s,f in spec['cells']:
        folder=dest/key
        folder.mkdir(exist_ok=True)
        marker=folder/'complete.json'
        if not marker.exists():
            run_cell(key,s,f,policies,folder,spec['dependencies'])
            gc.collect()
        check=json.loads(marker.read_text())
        for name,h in check['hashes'].items():
            if sha(folder/name)!=h:raise ValueError('Corrupt cell '+key)
        reached={i for i,n in enumerate(check['states']) if n}
        all_states.update(reached)
        if not check['info']['all_cash']:
            tradable_states.update(reached)
            if s=='EURUSD':tradable_fx.update(reached)
        if s=='EURUSD':fx_states.update(reached)
        results.append(check['info'])
        table(dest/'counts.csv',results)
        print(key,check['info']['intents'],check['info']['active'],check['info']['combined'],flush=True)
    totals={k:sum(r[k] for r in results) for k in ('attempted','available','predicates','signed','intents',
            'histories','all_cash','intent_replays','active','behaviour','supported','sparse','dependency','combined')}
    totals.update(global_after_cash_bound=str(3**len(tradable_fx)*2**len(tradable_states-tradable_fx)),
                  global_reachable=len(all_states),fx_reachable=len(fx_states),
        global_signed=str(3**len(all_states)),global_venue_intents=str(3**len(fx_states)*2**len(all_states-fx_states)))
    dump(dest/'totals.json',totals)
    print(totals)

if __name__=='__main__':execute()
