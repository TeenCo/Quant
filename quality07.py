"""Audit every old path and rebuild Round 7 intent traces with compatible order lots."""
from dataclasses import replace
from collections import Counter
import json
from pathlib import Path
from reduce07 import (np, BATCH, DEST, HOME, Tape, Engine, plan, probes, sha,
                      digest, exposure, table, dump, read, groups, DAYS, LO)
from audit_reduce07 import records, summary
from screen_context import Series, load_series
from prepare07 import checked, BASE
from functools import lru_cache

OUT=HOME/'quality'
GRIDS={'BTCUSDT':100000,'ETHUSDT':10000}

@lru_cache(None)
def empty_minutes(s):
    import pandas as pd
    files=json.loads((BASE/(s+'.json')).read_text())['inputs']
    pieces=[]
    for path,h in files.items():
        if sha(path)!=h:raise ValueError(path)
        d=pd.read_csv(path,header=None)
        d=d[d[6]==d[0]+899999]
        assert ((d[8]==0)==(d[5]==0)).all()
        pieces.extend((d.loc[d[8]==0,0]//60000).tolist())
    return np.array(sorted(pieces))

def guarded(t):
    """Fixed order precision. Keep historical exit checks and neural predictions."""
    s,=t.meta['symbols']
    if s not in GRIDS:
        return t
    g=GRIDS[s]
    b=t.bars.copy()
    if not np.isin(b[:,12:14],[g,10*g]).all():
        raise ValueError('Unreviewed lot schedule')
    b[:,12]=g
    # A zero-print child cannot execute orders. Only the execution clock
    # changes. Forecasts and candidate schedules stay on the original clock.
    minutes=empty_minutes(s)
    left,right=np.searchsorted(minutes,b[:,14]//60),np.searchsorted(minutes,b[:,16]//60)
    affected=right>left
    data=checked(s,t.meta['frame'])
    assert np.array_equal(data.start*60,b[:,14])
    skip=affected & (right-left==data.observed.to_numpy())
    if np.any(affected & ~skip & np.isin(data['first'],minutes)):
        raise ValueError('Rebuild partial opens from trades')
    b[affected,2]=1
    if skip[-1]:raise ValueError('Missing liquidation price')
    b[1:,2]=np.maximum(b[1:,2],skip[:-1])
    # Same 13 completed bars through i-2 as screen_context.context.
    for k in np.flatnonzero(affected):
        x=b[k+2:k+15,0]
        x[x==0]=2
    keep=np.flatnonzero(~skip)
    assert np.array_equal(t.events[:,0],np.repeat(np.arange(len(b)),2))
    events=t.events[np.repeat(~skip,2)].copy()
    events[:,0]=np.repeat(np.arange(len(keep)),2)
    return replace(t,bars=b[keep],events=events,signals=t.signals[keep],
        regimes=t.regimes[keep],forecasts=t.forecasts[keep],
        meta=dict(t.meta,order_increment=1/g,skipped=np.flatnonzero(skip).tolist(),
                  zero_print_parents=np.flatnonzero(affected).tolist()))

def classify(tr,b,flags):
    ends=np.flatnonzero(tr[:,3])
    starts=tr[ends,7].astype(int)
    cum=np.r_[0,np.cumsum(b[:,2])]
    suspect=cum[ends+1]!=cum[starts]
    q=tr[starts,1]
    g=b[ends,13]
    wrong=np.where(g>0,np.rint(q*g)/g,np.rint(q/(-g))*(-g))!=q
    low=q*tr[ends,4]<10 if (g>0).any() else np.zeros(len(q),bool)
    reasons=Counter()
    for i,j in zip(starts[suspect],ends[suspect]):
        tags=set()
        for k in range(i,j+1):
            for flag in flags[k]:
                tags.add(('prior_gap' if k==i else 'held_gap') if flag=='gap' else flag)
        reasons['+'.join(sorted(tags))]+=1
    return reasons,starts[wrong|low],ends[wrong|low],int(low.sum())

def review(key,s,f,pol,dep):
    root=DEST/key
    info=json.loads((root/'complete.json').read_text())
    for name,h in info['hashes'].items():
        assert sha(root/name)==h
    t=Tape.load(BATCH/'grid'/key)
    fixed=guarded(t)
    old,new=Engine(t),Engine(fixed)
    flags=Series(s,f,load_series(s,f)).issues
    assert np.array_equal(t.bars[:,2],list(map(bool,flags)))
    bars=checked(s,f)
    assert np.array_equal(bars.start*60,t.bars[:,14])
    zero=set(fixed.meta.get('zero_print_parents',[]))
    issues=[dict(cell=key,index=i,issues='+'.join(tags),zero_print=i in zero,
                 skipped=i in fixed.meta.get('skipped',[]),**bars.iloc[i].to_dict())
            for i,tags in enumerate(flags) if tags or i in zero]
    keep=fixed.bars[:,17].astype(int)
    assert np.array_equal(t.bars[keep,14],fixed.bars[:,14])
    orig={r['rule']:r for r in records(root/'paths.csv')}
    a,v=read(s,f,dep)
    st=np.load(root/'states.npy')
    aliases=records(root/'aliases.csv')
    audit=[]
    failures=[]
    paths={}
    masks={}
    returns={}
    identities={}
    mapping={}
    links=[]
    days,idx=np.unique((fixed.bars[::-1,16].astype('i8')-1-LO)//86400,return_index=True)
    daily=len(keep)-1-idx
    for alias,(name,valid,x) in zip(aliases,probes(a['values'],v,a['eligible'],st,pol),strict=True):
        assert alias['rule']==name
        if not alias['path']: continue
        intent=x if s=='EURUSD' else np.maximum(x,0)
        if name in orig:
            out,tr=old.execute(intent,True)
            r=orig[name]
            assert digest(exposure(tr,intent)[0])==r['path_sha']
            reasons,start,end,low=classify(tr,t.bars,flags)
            assert sum(reasons.values())==out['suspect_trades']==float(r['suspect_trades'])
            assert len(end)==out['exit_size_failures']==float(r['exit_size_failures'])
            assert low==0
            for i,j in zip(start,end):
                assert t.bars[i,12]==10*t.bars[j,13]
                failures.append(dict(cell=key,rule=name,i=i,j=j,quantity=tr[i,1],
                                     entry_lot=1/t.bars[i,12],exit_lot=1/t.bars[j,13],
                                     exit_value=tr[i,1]*tr[j,4]))
            if out['trades']:
                audit.append(dict(cell=key,rule=name,trades=int(out['trades']),suspect=sum(reasons.values()),
                    exit_errors=len(end),causes=json.dumps(reasons,sort_keys=True)))
        if alias['intent']==name:
            if fixed is not t:
                intent=intent[keep]
                out,tr=new.execute(intent,True)
                if out['exit_size_failures']:raise ValueError((key,name,'Invalid exit'))
            elif name not in orig:
                mapping[name]=alias['path']
            if name not in mapping:
                identity,mask=exposure(tr,intent)
                h=digest(identity)
                rep=identities.setdefault(h,name)
                mapping[name]=rep
                if rep==name:
                    paths[name]=dict(rule=name,behaviour='',dependency='',anchor_corr='',joint='',path_sha=h,
                        quality='review' if out['suspect_trades'] else 'clear',**out)
                    masks[name]=mask
                    eq=np.full(DAYS,np.nan)
                    eq[days]=tr[daily,6]
                    index=np.maximum.accumulate(np.where(np.isnan(eq),0,np.arange(1,DAYS+1)))
                    levels=np.r_[new.limits.capital,eq][index]
                    returns[name]=levels/np.r_[new.limits.capital,levels[:-1]]-1
                    assert abs(levels[-1]/new.limits.capital-1-out['net'])<1e-10
        links.append(dict(cell=key,rule=name,original=alias['path'],guarded=mapping[alias['intent']]))
    assert len(audit)==info['info']['active']
    assert {x['guarded'] for x in links}==set(paths)
    groups(paths,masks,returns)
    active=[dict(cell=key,**p) for p in paths.values() if p['trades']]
    return audit,failures,issues,links,active

def main():
    if not __debug__: raise RuntimeError('Assertions required')
    spec,pol=plan()
    assert spec==json.loads((DEST/'plan.json').read_text())
    OUT.mkdir(exist_ok=True)
    names=['original','incompatible','issues','links','guarded']
    rows={k:[] for k in names}
    for key,s,f in spec['cells']:
        result=review(key,s,f,pol,spec['dependencies'])
        for k,data in zip(names,result):rows[k].extend(data)
        print(key,len(result[0]),len(result[-1]),flush=True)
    orig=rows['original']
    oldflag=sum(bool(r['suspect'] or r['exit_errors']) for r in orig)
    assert len(orig)==10104 and oldflag==9234
    causes=Counter()
    for row in orig:causes.update(json.loads(row['causes']))
    active=rows['guarded']
    assert not any(r['exit_size_failures'] for r in active)
    assert len(rows['links'])==22905
    cols=dict.fromkeys(k for row in rows['issues'] for k in row)
    rows['issues']=[cols|row for row in rows['issues']]
    for k,data in rows.items():table(OUT/(k+'.csv'),data)
    report=dict(original_paths=len(orig),original_flags=oldflag,original_trades=sum(r['trades'] for r in orig),
        original_suspect=sum(causes.values()),original_exit_errors=len(rows['incompatible']),causes=causes,
        original_suspect_paths=sum(bool(r['suspect']) for r in orig),
        guarded=summary(active,'guarded'),guarded_suspect=int(sum(r['suspect_trades'] for r in active)),
        guarded_exit_errors=0,guarded_trades=int(sum(r['trades'] for r in active)),
        inputs=sha(DEST/'plan.json'),script=sha(Path(__file__)),grids=GRIDS,
        hashes={k:sha(OUT/(k+'.csv')) for k in names})
    dump(OUT/'report.json',report)
    print(report)

if __name__=='__main__':main()
