"""Read-only Round 10 reconciliation and active medians, bounded by cell."""
from round10 import (prepare, memory_job, np, json, family as f, SEAL, HOME, N,
                     groups, digest, patch)
from round09_report import signals
import round07_report as archive


def audit():
    if not __debug__:
        raise RuntimeError('Assertions required')
    job = memory_job(3<<30)
    rules,parts = prepare(False)
    key = SEAL.read_text().strip()
    root = HOME/'execution'/key
    clock = json.loads((root/'clock.json').read_bytes())
    assert clock['identity']==key and clock['charged']<=86400

    def read(name):
        with patch.object(archive,'ROOT',root):
            return archive.read(name,key)

    result,checksum = read('family')
    assert result['lengths'].tolist()==[14,7,28]
    assert result['vetoes']==N and result['favorable']==0
    maxima = np.full((3,9999),-np.inf)
    eligible = np.zeros(3,'i8')
    passes = distinct = histories = 0
    cells,schedules,paths = set(),set(),set()
    fields = ['net','sharpe','drawdown','trades','pf','cash','fees','tick_cost','suspect_trades']
    cols = [f.COLUMNS.index(k) for k in fields]
    metrics = [[],[]]
    nets = np.empty((2,N))
    for j,batch in groups(parts):
        if j%100==0:
            print('Auditing group',j,flush=True)
        sources = []
        gains = []
        for p in batch:
            cell = p['cell']
            if cell not in cells:
                distinct += len(schedules)
                histories += len(paths)
                schedules.clear()
                paths.clear()
                valid,change = signals(cell)
                cells.add(cell)
                base,ref = read('passive_'+cell)
                meta = json.loads(base['metadata'].item())
                assert meta['flags'] and meta['status']=='available'
                np.testing.assert_allclose(np.prod(1+base['daily'])-1,meta['net'],atol=1e-10,rtol=0)
            data,h = read(f"replay_{p['shard']}")
            sources.append(digest((h+ref).encode()))
            assert result['sources'][p['shard']]==sources[-1]
            ids = f.ids(p)
            np.testing.assert_array_equal(data['trial'],ids)
            assert data['cell'].item()==cell and data['columns'].tolist()==f.COLUMNS
            assert data['rule'].tolist()==[rules[i]['rule'] for i in ids]
            for row,i in enumerate(ids[::2]):
                a,b,c = rules.triples[i//2]
                ok = valid[a] & valid[b] & valid[c]
                sig = np.where(ok & (change[a]==change[b]) & (change[a]==change[c]),change[a],0).astype('i1')
                count,mask = ok.sum(),ok.tobytes()
                for k,s in enumerate((sig,-sig)):
                    assert count==data['valid'][2*row+k]
                    assert digest(mask+s.tobytes())==data['schedule'][2*row+k]
            m = data['metrics']
            assert not m[:,:,f.COLUMNS.index('exit_size_failures')].any()
            net = np.prod(1+data['daily'],axis=2)-1
            np.testing.assert_allclose(net,m[:,:,0],atol=1e-10,rtol=0)
            gains.append(np.column_stack((net[:,0],net[:,0]-meta['net'],net[:,0]-net[:,1])))
            nets[:,ids] = m[:,:,0].T
            for mode in (0,1):
                active = m[:,mode,3]>0
                if active.any():
                    metrics[mode].append(m[active,mode][:,cols].copy())
            schedules.update(data['schedule'].astype('S64'))
            paths.update(data['paths'][m[:,0,3]>0,0].astype('S64'))
        z,zh = read(f'null_{j}')
        assert zh==result['nulls'][j] and z['sources'].tolist()==sources
        assert z['veto'].all() and z['lengths'].tolist()==[14,7,28]
        np.testing.assert_array_equal(z['gains'],np.concatenate(gains))
        np.maximum(maxima,z['maximum'],out=maxima)
        out,oh = read(f'adjusted_{j}')
        assert oh==result['outputs'][j] and out['source'].item()==zh
        assert not out['favorable'].any()
        pv = out['adjusted']
        assert pv.shape==z['status'].shape==z['observed'].shape==(3,len(z['gains'])*3)
        for i,mx in enumerate(result['maximum']):
            ok = z['status'][i]==0
            eligible[i] += ok.sum()
            assert np.array_equal(ok,np.isfinite(z['observed'][i]))
            expected = (1+np.searchsorted(np.sort(-mx),-z['observed'][i,ok],side='right'))/10000
            np.testing.assert_array_equal(expected,pv[i,ok])
            assert (pv[i,~ok]==1).all()
        passes += int((pv.reshape(3,-1,3)<=.05).all(axis=(0,2)).sum())
    assert len(cells)==23 and passes==result['all_nine']
    assert sum(1 for _ in root.glob('*.ok'))==len(parts)+24+2*(j+1)
    np.testing.assert_array_equal(maxima,result['maximum'])
    np.testing.assert_array_equal(eligible,result['eligible'])
    report = dict(run=key,family=checksum,seconds=clock['charged'],trials=N,
                  distinct_cell_schedules=distinct+len(schedules),
                  distinct_active_neural_paths=histories+len(paths),
                  all_nine=passes,vetoes=N,eligible=eligible.tolist(),
                  bytes=sum(p.stat().st_size for p in root.iterdir()))
    for i,mode in enumerate(('neural','fixed')):
        x = np.concatenate(metrics[i])
        metrics[i].clear()
        report[mode] = dict(active=len(x),median_net=float(np.median(nets[i])),
            active_median={k:float(np.nanmedian(x[:,j])) for j,k in enumerate(fields)},
            defined_pf=int((~np.isnan(x[:,4])).sum()),flagged=int((x[:,8]>0).sum()),
            trades=int(x[:,3].sum()))
        del x
    return report


if __name__=='__main__':
    print(json.dumps(audit(),allow_nan=False))
