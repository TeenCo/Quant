"""Ten million new signed triples. Stream family inference in bounded groups."""
import round09 as prior
from round09 import (np, json, io, sys, Path, comb, patch, fast, account, family,
                     digest, freeze, DIR, RECEIPT, RUN, IDS, METHODS, encode,
                     round07_stream, memory_job, Guard, Single, Reducer, replay_all)

HOME = Path('market_data/pre_seed_10')
PLAN = HOME/'design_v1'
SEAL = Path('round10.sha256')
N = 10_000_000
SEED = 1010437
GROUP = 16
BUDGET = dict(prior.BUDGET,max_output_bytes=16<<30)
OLD = 'e4eb2652ca9ee600c6898781d177527453465c164f0648baf221fc50e30ca424'


def ranks(triples):
    a,b,c = triples.T.astype('i8')
    return a+b*(b-1)//2+c*(c-1)*(c-2)//6


class Rules:
    def __init__(self):
        manifest = (prior.PLAN/'manifest.json').read_bytes()
        assert prior.SEAL.read_text().strip()==digest(manifest)==OLD
        path = prior.PLAN/'triples.npy'
        assert digest(path.read_bytes())==json.loads(manifest)['tables'][path.name]
        available = np.ones(comb(len(IDS),3),bool)
        available[ranks(np.load(path,allow_pickle=False))] = False
        assert (~available).sum()==500000
        rng = np.random.Generator(np.random.PCG64(SEED))
        chosen = rng.choice(np.flatnonzero(available),N//2,replace=False)
        available[chosen] = False
        assert (~available).sum()==5500000
        self.triples = np.empty((N//2,3),'u2')
        rem = chosen.copy()
        for k in (3,2,1):
            offsets = np.array([comb(i,k) for i in range(len(IDS))])
            index = np.searchsorted(offsets,rem,side='right')-1
            self.triples[:,k-1] = index
            rem -= offsets[index]
        assert not rem.any() and (self.triples[:,1:]>self.triples[:,:-1]).all()
        assert np.array_equal(ranks(self.triples),chosen)

    def __getitem__(self,i):
        if isinstance(i,slice):
            return [self[j] for j in range(*i.indices(N))]
        if not 0<=i<N:
            raise IndexError(i)
        a,b,c = self.triples[i//2]
        return dict(rule=f'R10_{i:07}',left=int(a),middle=int(b),right=int(c),direction=1-2*(i%2))


def design(cells):
    assert len(cells)==23 and len(IDS)==437
    parts = []
    start = 0
    for i,(cell,_,_) in enumerate(cells):
        stop = start+2*((N//2)//len(cells)+(i<(N//2)%len(cells)))
        for j in range(start,stop,256):
            end = min(j+256,stop)
            parts.append(dict(shard=len(parts),cell=cell,rule_start=j,rule_stop=end,
                              trial_start=j,trial_stop=end,contrasts=3*(end-j)))
        start = stop
    family.check_plan(parts,N)
    return Rules(),parts


def prepare(create):
    assert RECEIPT.read_text().strip()==RUN
    freeze()
    cells = json.loads((DIR/'manifest.json').read_bytes())['cells']
    rules,parts = design(cells)
    buf = io.BytesIO()
    np.save(buf,rules.triples,allow_pickle=False)
    files = {'triples.npy':buf.getvalue(),'shards.csv':encode(parts)}
    spec = dict(round=10,version=1,descriptive_only=True,inputs=RUN,methods=METHODS,
                engine=round07_stream.identity(),driver=digest(Path(__file__).read_bytes()),
                prior_code=digest(Path(prior.__file__).read_bytes()),excluded=OLD,group=GROUP,
                cells=cells,seed=SEED,trials=N,contrasts=3*N,shards=len(parts),
                rule='trial i uses triples[i//2], even positive, odd negative',
                budget=BUDGET,tables={k:digest(v) for k,v in files.items()})
    files['manifest.json'] = json.dumps(spec,sort_keys=True,indent=2).encode()
    key = digest(files['manifest.json'])
    if create:
        if SEAL.exists():
            raise FileExistsError(SEAL)
        PLAN.mkdir(parents=True,exist_ok=False)
        for name,data in files.items():
            with (PLAN/name).open('xb') as f:
                f.write(data)
        with SEAL.open('x') as f:
            f.write(key+'\n')
    assert SEAL.read_text().strip()==key
    for name,data in files.items():
        assert (PLAN/name).read_bytes()==data
    print('Round 10 verified',key,N,len(parts),flush=True)
    return rules,parts


def groups(parts):
    for j in range(0,len(parts),GROUP):
        yield j//GROUP,parts[j:j+GROUP]


def reduce_group(panels,calculators):
    obs,status,maxima = [],[],[]
    for length,w,reducer in calculators:
        rows = [reducer(a,length,w) for a in panels]
        obs.append(np.concatenate([r['observed'] for r in rows]))
        status.append(np.concatenate([r['status'] for r in rows]))
        maxima.append(np.maximum.reduce([r['maximum'] for r in rows]))
    return prior.pack(observed=obs,status=status,maximum=maxima,lengths=family.LENGTHS,
                      sources=[a['source'] for a in panels],
                      gains=np.concatenate([a['gains'] for a in panels]),
                      veto=np.concatenate([a['veto'] for a in panels]))


def checked(data,batch,sources):
    z = family.unpack(data)
    n = sum(p['contrasts'] for p in batch)
    v,s,m = z['observed'],z['status'],z['maximum']
    assert z['sources'].tolist()==sources and z['lengths'].tolist()==list(family.LENGTHS)
    assert v.shape==s.shape==(3,n) and m.shape==(3,family.B)
    assert z['gains'].shape==(n//3,3) and z['veto'].shape==(n//3,)
    assert (s<len(family.STATUS)).all() and np.array_equal(s==0,np.isfinite(v))
    for i in range(3):
        assert np.isfinite(m[i]).all() if (s[i]==0).any() else np.isneginf(m[i]).all()
    return z


def adjusted_group(z,maxima):
    p = np.ones_like(z['observed'])
    for i,row in enumerate(maxima):
        ok = z['status'][i]==0
        if ok.any():
            p[i,ok] = family.adjusted(z['observed'][i,ok],row)
    passed = (p.reshape(3,-1,3)<=.05).all(axis=(0,2))
    favorable = passed & (z['gains']>0).all(1) & ~z['veto']
    return p,passed,favorable


def save_once(store,name,data):
    old = store.read(name,False)
    if old is None:
        store.commit(name,data)
    elif old!=data:
        raise ValueError('Changed result '+name)


def infer(store,parts):
    # Reconcile the entire replay ledger before starting any comparisons.
    fingerprints = [family.panel(store,p)['source'] for p in parts]
    print('Ledger reconciled',store.guard.elapsed(),flush=True)
    calculators = [(k,family.weights(family.starts(k),k),Reducer()) for k in family.LENGTHS]
    maxima = np.full((3,family.B),-np.inf)
    checksums = []
    for j,batch in groups(parts):
        name = f'null_{j}'
        data = store.read(name,False)
        if data is None:
            panels = [family.panel(store,p) for p in batch]
            data = reduce_group(panels,calculators)
            store.commit(name,data)
            data = store.read(name)
        z = checked(data,batch,[fingerprints[p['shard']] for p in batch])
        np.maximum(maxima,z['maximum'],out=maxima)
        checksums.append(digest(data))
    # A single maximum per draw across every group, never group-specific tests.
    eligible = np.zeros(3,'i8')
    passes = vetoes = favorable = 0
    outputs = []
    for j,batch in groups(parts):
        data = store.read(f'null_{j}')
        assert digest(data)==checksums[j]
        z = family.unpack(data)
        pv,passed,good = adjusted_group(z,maxima)
        eligible += (z['status']==0).sum(1)
        passes += int(passed.sum())
        favorable += int(good.sum())
        vetoes += int(z['veto'].sum())
        out = prior.pack(adjusted=pv,favorable=good,source=checksums[j])
        save_once(store,f'adjusted_{j}',out)
        outputs.append(digest(out))
    save_once(store,'family',prior.pack(maximum=maxima,eligible=eligible,all_nine=passes,
              favorable=favorable,vetoes=vetoes,lengths=family.LENGTHS,sources=fingerprints,
              nulls=checksums,outputs=outputs))


def main():
    if not __debug__ or sys.argv[1:] not in (['freeze'],['execute']):
        raise SystemExit('Specify freeze or execute with assertions enabled')
    job = memory_job(3<<30)
    if sys.argv[1]=='freeze':
        prepare(True)
        return
    key = SEAL.read_text().strip()
    assert len(key)==64 and int(key,16)>=0
    guard = Guard(HOME/'execution'/key,BUDGET,key)
    try:
        rules,parts = prepare(False)
        store = prior.ProgressStore(guard)
        with patch.object(family,'pack',prior.pack), patch.object(fast,'schedule',prior.Schedule()), patch.object(account,'replay',Single()):
            replay_all(store,parts,rules)
        print('Replay complete',guard.elapsed(),flush=True)
        infer(store,parts)
        print('Family complete',guard.elapsed(),flush=True)
    finally:
        guard.close()


if __name__=='__main__':
    main()
