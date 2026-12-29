"""Seal or verify Round 7 methods and shared draws. No replay entry point."""
from datetime import datetime, timezone
import sys
from cross_cell07 import load_cells, DEST, ROOT, OUT, DAYS, Path, np, pd, json, sha
from reduce07 import plan, DEST as BASE

NOTE = Path('Research/Research/Round 7 inference registration.md')
LOCK = OUT.parent/'inference_v1'
LENGTHS = (14,7,28)
B = 9999


def starts(length):
    rng = np.random.Generator(np.random.PCG64(707000+length))
    return rng.integers(DAYS, size=(B,(DAYS+length-1)//length), dtype=np.int32)


def weights(blocks, length):
    """Replicate counts in original UTC date order, shared across shards."""
    idx = (blocks[:,:,None]+np.arange(length)).reshape(len(blocks),-1)[:,:DAYS] % DAYS
    return np.array([np.bincount(row,minlength=DAYS) for row in idx],float)


def statistics(x, length, counts):
    """Rows are prechecked paired contrasts. Return observed and null statistics."""
    x = np.asarray(x,float)
    if x.ndim!=2 or x.shape[1]!=DAYS or not np.isfinite(x).all():
        raise ValueError('Incomplete contrasts')
    if (np.ptp(x,axis=1)==0).any():
        raise ValueError('Degenerate contrast')
    mean = x.mean(axis=1)
    z = x-mean[:,None]
    cs = np.cumsum(np.column_stack((np.zeros(len(z)),z,z[:,:length])),axis=1)
    q,r = divmod(DAYS,length)
    var = sum(n*(cs[:,k:k+DAYS]-cs[:,:DAYS]).var(axis=1)
              for k,n in ((length,q),(r,1)))
    scale = np.sqrt(var)/DAYS
    if not (np.isfinite(scale)&(scale>0)).all():
        raise ValueError('Invalid scale')
    return mean/scale, (z@counts.T)/(DAYS*scale[:,None])


def adjusted(observed, maxima):
    if maxima.shape!=(B,) or not np.isfinite(maxima).all() or not np.isfinite(observed).all():
        raise ValueError('Incomplete family')
    return (1+B-np.searchsorted(np.sort(maxima),observed,side='left'))/(1+B)


def specification():
    if not __debug__ or DAYS!=395:
        raise RuntimeError('Require assertions and registered calendar')
    load_cells()
    spec,_ = plan()
    assert spec==json.loads((BASE/'plan.json').read_text())
    cross = json.loads((DEST/'report.json').read_text())
    assert cross['inputs']==sha(ROOT/'report.json')
    for m,h in cross['hashes'].items():
        assert sha(DEST/(m+'.csv'))==h
    paths = [NOTE,Path(__file__),Path('cross_cell07.py'),Path('replay_reconciled07.py'),
             BASE/'plan.json',OUT/'attribution.json',ROOT/'report.json',DEST/'report.json']
    assert cross['script']==sha(Path('cross_cell07.py'))
    meta = pd.read_csv(OUT/'features.csv').set_index('key')
    for key,_,_ in spec['cells']:
        assert sha(OUT/(key+'.npz'))==meta.loc[key,'sha256']
        paths.append(OUT/(key+'.npz'))
    return dict(version=1, scope='methods_only', launch=False, days=DAYS,
                cells=spec['cells'], numpy=np.__version__, replicates=B,
                lengths=list(LENGTHS), seed_base=707000, primary=14,
                benchmarks=['cash','passive_long','fixed'], alpha=.05,
                correction='single_step_maxT', hashes={str(p):sha(p) for p in paths})


def register(create=False):
    expected = specification()
    file = LOCK/'registration.json'
    receipt = Path('inference07.sha256')
    if create:
        if receipt.exists():
            raise FileExistsError(receipt)
        LOCK.mkdir(exist_ok=False)
        spec = expected.copy()
        spec['created_utc'] = datetime.now(timezone.utc).isoformat()
        spec['draws'] = {}
        for length in LENGTHS:
            p = LOCK/f'starts_{length}.npy'
            np.save(p,starts(length),allow_pickle=False)
            spec['draws'][p.name] = sha(p)
        with file.open('x') as f:
            json.dump(spec,f,sort_keys=True,indent=2)
        with receipt.open('x') as f:
            f.write(sha(file)+'\n')
    if sha(file)!=receipt.read_text().strip():
        raise ValueError('Registration digest mismatch')
    saved = json.loads(file.read_text())
    saved.pop('created_utc')
    draws = saved.pop('draws')
    if saved!=expected:
        raise ValueError('Changed registration inputs')
    for length in LENGTHS:
        p = LOCK/f'starts_{length}.npy'
        assert sha(p)==draws[p.name]
        np.testing.assert_array_equal(np.load(p,allow_pickle=False),starts(length))
    print(sha(file))


if __name__=='__main__':
    if sys.argv[1:] not in (['create'],['verify']):
        raise SystemExit('Specify create or verify')
    register(sys.argv[1]=='create')
