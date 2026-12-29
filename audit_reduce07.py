"""Audit stored reduction products without selecting or ranking by profit."""
import csv,json
from collections import Counter
import numpy as np
from reduce07 import (DEST,base,ROOT,BATCH,Tape,states,probes,read,sha,plan,Engine,similar,
                      exposure,COLUMNS,table,dump,SAMPLE,FRAMES,SYMBOLS,IDS,NAMES)

def records(p):
    with p.open() as fp:return list(csv.DictReader(fp))

def summary(rows,label):
    def median(k):
        a=np.array([float(r[k]) for r in rows])
        return float(np.median(a[np.isfinite(a)])) if np.isfinite(a).any() else None
    return dict(group=label,n=len(rows),**{k:median(k) for k in ('net','sharpe','drawdown','trades','pf','cash',
                'fees','tick_cost')},flagged=sum(float(r['suspect_trades'])+float(r['exit_size_failures'])>0 for r in rows))

def audit():
    spec,policies=plan()
    assert spec==json.loads((DEST/'plan.json').read_text())
    np.testing.assert_array_equal(policies,np.load(DEST/'policies.npy'))
    totals=json.loads((DEST/'totals.json').read_text())
    cells=records(DEST/'counts.csv')
    assert len(cells)==23
    for field in ('attempted','available','predicates','signed','intents','histories','active','combined'):
        assert sum(int(x[field]) for x in cells)==totals[field]
    full=[]
    chosen=[]
    detailed=[]
    summary_rows=[]
    checked=0
    probes_seen=set()
    for key,s,f in spec['cells']:
        root=DEST/key
        info=json.loads((root/'complete.json').read_text())
        for file,h in info['hashes'].items():assert sha(root/file)==h
        paths={r['rule']:r for r in records(root/'paths.csv')}
        aliases=records(root/'aliases.csv')
        assert len(aliases)==1+2*len(IDS)+SAMPLE
        active=[r for r in paths.values() if float(r['trades'])>0]
        all_paths=list(paths.values())
        representatives=[r for r in active if r['joint']==r['rule']]
        assert len(representatives)==info['info']['combined']
        daily=np.load(root/'daily_returns.npy',allow_pickle=False)
        np.testing.assert_allclose(np.prod(1+daily,axis=1)-1,[float(r['net']) for r in all_paths],rtol=0,atol=1e-10)
        counts=Counter(r['path'] for r in aliases if r['status']=='available')
        assert set(counts)==set(paths)
        index={n:i for i,n in enumerate(paths)}
        for path in active:
            h=path['dependency']
            if h:
                corr=np.corrcoef(daily[index[path['rule']]],daily[index[h]])[0,1]
                assert abs(corr)>=.90-1e-12 and abs(corr-float(path['anchor_corr']))<1e-10
            assert paths[path['joint']]['joint']==path['joint']
            detailed.append(dict(cell=key,aliases=counts[path['rule']],**path))
        full.extend(active)
        chosen.extend(representatives)
        summary_rows.append(summary(active,key))
        # Independently replay all original signed probes. Trade-identical
        # paths can have different idle-bar rejection reasons.
        a,v=read(s,f,spec['dependencies'])
        t=Tape.load(BATCH/'grid'/key)
        engine=Engine(t)
        st=states(t.bars,a['eligible'],t.regimes)
        np.testing.assert_array_equal(st,np.load(root/'states.npy'))
        assert np.bincount(st[a['eligible']],minlength=37).tolist()==info['states']
        seen_signal={}
        seen_intent={}
        counters=[]
        batch=[]
        batch_rows=[]
        def verify_batch():
            if not batch:return
            scores=engine.execute(np.stack(batch))
            for r,values in zip(batch_rows,scores,strict=True):
                result=dict(zip(COLUMNS,values))
                assert result['short_unavailable']==int(r['blocked_short'])
                assert result['drawdown_reject']==int(r['halt_reject'])
                record={'rule':r['rule'],'path':r['path']}
                path=paths[r['path']]
                for col,val in result.items():
                    if col in ('short_unavailable','drawdown_reject','order_minimum','risk_limit'):
                        record[col]=int(val)
                    else:
                        expected=float(path[col])
                        assert val==expected or (np.isnan(val) and np.isnan(expected)),(key,r['rule'],col)
                counters.append(record)
            batch.clear()
            batch_rows.clear()
        for i,(r,(name,valid,action)) in enumerate(zip(aliases,probes(a['values'],v,a['eligible'],st,policies),strict=True)):
            assert name==r['rule'] and int(r['observed'])==int(valid.sum())
            if not valid.any():
                assert r['status']=='unsupported'
                continue
            if name[-1] in '+-':probes_seen.add(name[:-1])
            assert r['signed']==seen_signal.setdefault(action.tobytes(),name)
            intent=action if s=='EURUSD' else np.maximum(action,0)
            assert r['intent']==seen_intent.setdefault(intent.tobytes(),name)
            batch_rows.append(r)
            batch.append(action)
            if len(batch)==64:verify_batch()
            if i%32 and i!=len(aliases)-1:continue
            checked+=1
            out,trace=engine.execute(action,True)
            path=paths[r['path']]
            from hashlib import sha256
            assert sha256(exposure(trace,action)[0]).hexdigest()==path['path_sha']
        verify_batch()
        assert len(counters)==info['info']['available']
        table(root/'rejections.csv',counters)
        print('checked',key,flush=True)
    table(DEST/'active_paths.csv',detailed)
    summary_rows.extend([summary(full,'distinct_active'),summary(chosen,'combined_anchors')])
    table(DEST/'summary.csv',summary_rows)
    report=dict(verified_cells=len(cells),signed_replays_checked=totals['available'],trace_checks=checked,feature_probes_with_support=len(probes_seen),
                missing=sorted(set(IDS)-probes_seen),summaries=summary_rows[-2:])
    dump(DEST/'audit.json',report)
    print(report)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    audit()
