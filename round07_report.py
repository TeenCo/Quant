"""Read-only, post-completion ledger audit. No ranking or strategy selection."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
import csv
import json
import io
import numpy as np
from round07_driver import RUN,build_id,SEAL,digest

BASE = Path('market_data/pre_seed_07')
ROOT = BASE/'execution'/RUN


def read(name,identity):
    data = (ROOT/name).read_bytes()
    marker = json.loads((ROOT/(name+'.ok')).read_bytes())
    if marker!=dict(name=name,identity=identity,size=len(data),sha=digest(data)):
        raise ValueError('Bad checkpoint '+name)
    with np.load(io.BytesIO(data),allow_pickle=False) as f:
        return {k:f[k] for k in f.files},digest(data)


def audit():
    if not __debug__:
        raise RuntimeError('Assertions required')
    build = build_id()
    assert SEAL.read_text().strip()==build
    clock = json.loads((ROOT/'clock.json').read_text())
    assert clock['identity']==build and clock['charged']<=86400
    run = BASE/'run_v1'
    assert digest((run/'manifest.json').read_bytes())==RUN
    spec = json.loads((run/'manifest.json').read_bytes())
    for name,h in spec['tables'].items():
        assert digest((run/name).read_bytes())==h
    result,checksum = read('family',build)
    n = spec['trials']
    assert result['adjusted'].shape==(3,3*n)
    assert result['lengths'].tolist()==[14,7,28]
    assert result['veto'].all() and not result['favorable'].any()
    maxima = np.full((3,9999),-np.inf)
    with (run/'rules.csv').open() as f:
        rules = [r['rule'] for r in csv.DictReader(f)]
    with (run/'shards.csv').open() as f:
        parts = list(csv.DictReader(f))
    assert len(parts)==621
    seen = set()
    totals = []
    flags = {}
    trial = 0
    for j,p in enumerate(parts):
        key = p['cell']
        start,end = int(p['trial_start']),int(p['trial_stop'])
        assert start==trial and j==int(p['shard'])
        trial = end
        data,rhash = read(f'replay_{j}',build)
        base,bhash = read('passive_'+key,build)
        assert result['sources'][j]==digest((rhash+bhash).encode())
        meta = json.loads(base['metadata'].item())
        flags[key] = (meta['status'],len(meta.get('flags',{})))
        assert data['cell'].item()==key
        np.testing.assert_array_equal(data['trial'],np.arange(start,end))
        assert data['rule'].tolist()==rules[int(p['rule_start']):int(p['rule_stop'])]
        m = data['metrics']
        cols = data['columns'].tolist()
        assert not m[:,:,cols.index('exit_size_failures')].any()
        np.testing.assert_allclose(np.prod(1+data['daily'],axis=2)-1,m[:,:,0],atol=1e-10,rtol=0)
        totals.append(m)
        for k in np.flatnonzero(m[:,0,3]>0):
            seen.add((key,data['paths'][k,0]))
        sl = slice(3*start,3*end)
        for h,length in enumerate(result['lengths']):
            z,_ = read(f'null_{length}_{j}',build)
            assert z['source'].item()==result['sources'][j]
            np.testing.assert_array_equal(z['trial'],data['trial'])
            np.testing.assert_array_equal(z['status'],result['status'][h,sl])
            np.testing.assert_array_equal(z['observed'],result['observed'][h,sl])
            np.maximum(maxima[h],z['maximum'],out=maxima[h])
    assert trial==n and len(flags)==23
    np.testing.assert_array_equal(maxima,result['maximum'])
    for i,z in enumerate(maxima):
        valid = result['status'][i]==0
        raw = result['observed'][i,valid]
        # Count values >= each statistic via insertion after negated ties.
        expect = (1+np.searchsorted(np.sort(-z),-raw,side='right'))/10000
        np.testing.assert_array_equal(expect,result['adjusted'][i,valid])
        assert (result['adjusted'][i,~valid]==1).all()
    m = np.concatenate(totals)
    fields = result['metric_names'].tolist()
    report = dict(run=RUN, family=checksum, seconds=clock['charged'],
        bytes=sum(f.stat().st_size for f in ROOT.iterdir()),trials=n,
        distinct_active_neural_cell_paths=len(seen),passive=flags,
        primary_status=dict(zip(result['status_names'].tolist(),
            np.bincount(result['status'][0],minlength=6).tolist())),
        all_vetoed=True, eligible=result['eligible_counts'].tolist())
    for i,mode in enumerate(('neural','fixed')):
        x = m[:,i]
        active = x[:,cols.index('trades')]>0
        stats = np.nanmedian(x[:,[cols.index(f) for f in fields]],axis=0)
        np.testing.assert_allclose(stats,result['medians'][i])
        report[mode] = dict(active=int(active.sum()),flagged=int((x[:,cols.index('suspect_trades')]>0).sum()),
            all_median=dict(zip(fields,stats.tolist())),
            active_median={f:float(np.nanmedian(x[active,cols.index(f)])) for f in fields},
            trade_occurrences=int(x[:,cols.index('trades')].sum()))
    return report


if __name__=='__main__':
    print(json.dumps(audit(),allow_nan=False))
