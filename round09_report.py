"""Verify the complete Round 9 archive without modifying any checkpoint."""
import json
from unittest.mock import patch
from round09 import HOME, SEAL, prepare, np, N, digest, family, memory_job
import round07_report as archive
from reconciled07 import OUT


def signals(cell):
    with np.load(OUT/(cell+'.npz')) as tape:
        x = tape['values'].T.copy()
        eligible = tape['eligible']
    finite = np.isfinite(x)
    valid = np.zeros_like(finite)
    valid[:,1:] = finite[:,1:] & finite[:,:-1] & eligible[1:]
    change = np.zeros_like(x,dtype='i1')
    change[:,1:] = np.where(x[:,1:]>x[:,:-1],1,np.where(x[:,1:]<x[:,:-1],-1,0))
    return valid, change


def audit():
    if not __debug__:
        raise RuntimeError('Assertions required')
    job = memory_job(3<<30)
    rules, parts = prepare(False)
    key = SEAL.read_text().strip()
    root = HOME/'execution'/key
    clock = json.loads((root/'clock.json').read_bytes())
    assert clock['identity']==key and clock['charged']<=86400

    def read(name):
        with patch.object(archive,'ROOT',root):
            return archive.read(name,key)

    result, checksum = read('family')
    assert result['lengths'].tolist()==[14,7,28]
    assert result['adjusted'].shape==(3,3*N)
    assert result['veto'].all() and not result['favorable'].any()
    maxima = np.full((3,9999),-np.inf)
    cells, schedules, paths = set(), set(), set()
    fields = result['metric_names'].tolist()
    cols = [family.COLUMNS.index(f) for f in fields]
    metrics = np.empty((N,2,len(fields)))
    for j,p in enumerate(parts):
        cell = p['cell']
        if cell not in cells:
            valid, change = signals(cell)
            cells.add(cell)
        data, h = read(f'replay_{j}')
        base, ref = read('passive_'+cell)
        assert json.loads(base['metadata'].item())['flags']
        assert result['sources'][j]==digest((h+ref).encode())
        ids = family.ids(p)
        np.testing.assert_array_equal(data['trial'],ids)
        assert data['cell'].item()==cell
        assert data['rule'].tolist()==[rules[i]['rule'] for i in ids]
        for row,i in enumerate(ids):
            rule = rules[i]
            a,b,c = rule['left'],rule['middle'],rule['right']
            ok = valid[a] & valid[b] & valid[c]
            sig = np.where(ok & (change[a]==change[b]) & (change[a]==change[c]),change[a],0).astype('i1')
            sig *= rule['direction']
            assert ok.sum()==data['valid'][row]
            assert digest(ok.tobytes()+sig.tobytes())==data['schedule'][row]
        assert data['columns'].tolist()==family.COLUMNS
        m = data['metrics']
        assert not m[:,:,family.COLUMNS.index('exit_size_failures')].any()
        np.testing.assert_allclose(np.prod(1+data['daily'],axis=2)-1,m[:,:,0],atol=1e-10,rtol=0)
        metrics[ids] = m[:,:,cols]
        schedules.update((cell,s) for s in data['schedule'])
        paths.update((cell,s) for s in data['paths'][m[:,0,3]>0,0])
        sl = slice(3*p['trial_start'],3*p['trial_stop'])
        for i,length in enumerate(result['lengths']):
            z,_ = read(f'null_{length}_{j}')
            assert z['source'].item()==result['sources'][j] and z['length']==length
            np.testing.assert_array_equal(z['trial'],ids)
            for name in ('status','observed'):
                np.testing.assert_array_equal(z[name],result[name][i,sl])
            np.maximum(maxima[i],z['maximum'],out=maxima[i])
    assert len(cells)==23 and len(list(root.glob('*.ok')))==4*len(parts)+24
    np.testing.assert_array_equal(maxima,result['maximum'])
    for i,z in enumerate(maxima):
        valid = result['status'][i]==0
        raw = result['observed'][i,valid]
        expected = (1+np.searchsorted(np.sort(-z),-raw,side='right'))/10000
        np.testing.assert_array_equal(expected,result['adjusted'][i,valid])
        assert (result['adjusted'][i,~valid]==1).all()
    passed = (result['adjusted'].reshape(3,N,3)<=.05).all(axis=(0,2))
    report = dict(run=key, family=checksum, seconds=clock['charged'], trials=N,
                  distinct_cell_schedules=len(schedules), distinct_active_neural_paths=len(paths),
                  all_nine=int(passed.sum()), vetoes=int(result['veto'].sum()),
                  eligible=result['eligible_counts'].tolist(),
                  bytes=sum(f.stat().st_size for f in root.iterdir()))
    assert len(parts) == 3910
    fields = result['metric_names'].tolist()
    for i,mode in enumerate(('neural','fixed')):
        x = metrics[:,i,:]
        active = x[:,fields.index('trades')]>0
        med = np.nanmedian(x,axis=0)
        np.testing.assert_allclose(med,result['medians'][i])
        report[mode] = dict(active=int(active.sum()), all_median=dict(zip(fields,med.tolist())),
            active_median=dict(zip(fields,np.nanmedian(x[active],axis=0).tolist())),
            defined_pf=int((~np.isnan(x[active,fields.index('pf')])).sum()),
            flagged=int((x[:,fields.index('suspect_trades')]>0).sum()),
            trades=int(x[:,fields.index('trades')].sum()))
    return report


if __name__=='__main__':
    print(json.dumps(audit(),allow_nan=False))
