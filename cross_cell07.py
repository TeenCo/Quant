"""Descriptive cross-cell dependence on corrected, frozen daily returns."""
from itertools import combinations
from dependence07 import ROOT, OUT, DAYS, LO, Path, np, pd, json, sha, dump, table

DEST = ROOT / 'cross_cell'


def load_cells():
    report = json.loads((ROOT/'report.json').read_text())
    assert report['script'] == sha(Path('dependence07.py'))
    assert report['attribution'] == sha(OUT/'attribution.json')
    for base, filename in ((OUT,'attribution.json'), (OUT,'replay.json'), (ROOT,'report.json')):
        for p,h in json.loads((base/filename).read_text())['hashes'].items():
            assert sha(p if filename=='replay.json' else base/p) == h
    g = pd.read_csv(ROOT/'groups.csv')
    cols = ['key','rule','path_sha','category']
    pd.testing.assert_frame_equal(g[cols], pd.read_csv(OUT/'path_causes.csv')[cols])
    aliases = pd.read_csv(OUT/'aliases.csv')
    assert not aliases.duplicated(['key','rule']).any()
    cells = {}
    for c in pd.read_csv(ROOT/'counts.csv').itertuples():
        rows = g[g.key==c.key]
        y = np.load(ROOT/(c.key+'.npy'), allow_pickle=False)
        assert y.shape == (len(rows),DAYS) and np.isfinite(y).all()
        keep = (rows.trades.to_numpy()>=30) & ((y!=0).sum(1)>=30) & (y.std(1)>0)
        np.testing.assert_array_equal(keep, rows.dependency.notna())
        assert keep.sum()==c.supported
        if not keep.any():
            continue
        rows = rows[keep]
        ids = dict(zip(rows.rule, range(len(rows))))
        links = {a.rule:ids[a.path] for a in aliases[aliases.key==c.key].itertuples()
                 if a.path in ids}
        assert set(links.values())==set(ids.values())
        cells[c.key] = y[keep], (rows.category=='clear').to_numpy(), links
    assert len(cells)==11 and sum(len(v[0]) for v in cells.values())==9010
    return cells


def unit(y):
    z = y-y.mean(1,keepdims=True)
    return z/np.linalg.norm(z,axis=1,keepdims=True)


def relation(a,b):
    _,s,f = a.split('_')
    _,t,h = b.split('_')
    if s==t:
        return 'same_instrument'
    return ('equity_crypto' if 'AAPL' in (s,t) else 'btc_eth') + (
        '_same_frame' if f==h else '_different_frame')


def describe(x):
    return dict(pairs=x.size, sum_sq=float(np.square(x).sum()),
                mean=float(x.mean()), rms=float(np.sqrt(np.square(x).mean())),
                median_abs=float(np.median(abs(x))), p95_abs=float(np.quantile(abs(x),.95)),
                positive90=int((x>=.9).sum()), negative90=int((x<=-.9).sum()))


def analyze(cells, mode):
    data = {}
    if mode=='unflagged_dates':
        bars = pd.read_csv(OUT/'bar_causes.csv')
        flags = bars[bars.key.isin(cells)]
        excluded = (flags.end.to_numpy()*60-1-LO)//86400
        dates = ~np.isin(np.arange(DAYS), excluded)
    for key,(y,clear,links) in cells.items():
        keep = np.ones(len(y),bool)
        if mode=='unflagged_dates':
            y = y[:,dates]
            assert (y.std(1)>0).all()
        if mode=='clear':
            keep = clear
        if mode in ('early','late'):
            # Same subset in both halves. Trade minimum remains full-window.
            halves = np.array_split(y,2,axis=1)
            for x in halves:
                keep &= ((x!=0).sum(1)>=30) & (x.std(1)>0)
            y = halves[mode=='late']
        if keep.any():
            data[key] = unit(y[keep])
    n = sum(len(z) for z in data.values())
    within = sum(float(np.square(z.T@z).sum()) for z in data.values())
    rows = []
    for a,b in combinations(data,2):
        x = data[a] @ data[b].T
        row = dict(sample=mode, left=a, right=b, relation=relation(a,b), **describe(x))
        if mode=='full':
            u,v = cells[a][2],cells[b][2]
            shared = sorted(u.keys() & v.keys())
            match = np.array([x[u[k],v[k]] for k in shared])
            row.update(shared_rules=len(shared), matched_median_abs=float(np.median(abs(match))),
                       matched_mean=float(match.mean()))
        rows.append(row)
    cross = 2*sum(r['sum_sq'] for r in rows)
    stats = dict(cells=len(data), days=y.shape[1], paths=n, pairs=sum(r['pairs'] for r in rows),
                 block_ratio=n*n/within, pooled_ratio=n*n/(within+cross),
                 cross_fraction=cross/(within+cross))
    return rows, stats


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    cells = load_cells()
    DEST.mkdir(exist_ok=True)
    summary = {}
    for mode in ('full','clear','early','late','unflagged_dates'):
        rows, summary[mode] = analyze(cells,mode)
        table(DEST/(mode+'.csv'), rows)
        print(mode,summary[mode])
    dump(DEST/'report.json',dict(samples=summary, inputs=sha(ROOT/'report.json'),
         script=sha(Path(__file__)), hashes={m:sha(DEST/(m+'.csv')) for m in summary}))


if __name__=='__main__':
    main()
