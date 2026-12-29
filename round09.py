"""One million signed triple-agreement rules on the frozen development grid."""
from round07_speed import RUN, Guard, Store, digest, memory_job, replay_all
from pathlib import Path
from unittest.mock import patch
from math import comb
import io
import json
import sys
import numpy as np
import round07_stream
import round07_account as account
import round07_fast as fast
import round07_family as family
from round07_single import Single, Panels
from round07_blocks import Reducer
from freeze_round07 import freeze, DIR, RECEIPT, BUDGET, METHODS, IDS, encode

HOME = Path('market_data/pre_seed_09')
PLAN = HOME/'design_v1'
SEAL = Path('round09.sha256')
N = 1_000_000
SEED = 909437


class Rules:
    """Unrank combinatorial indices in colex order and expand polarities on demand."""
    def __init__(self):
        rng = np.random.Generator(np.random.PCG64(SEED))
        ranks = rng.choice(comb(len(IDS),3),N//2,replace=False)
        assert len(np.unique(ranks)) == N//2
        self.triples = np.empty((N//2,3),'u2')
        for k in (3,2,1):
            offsets = np.array([comb(i,k) for i in range(len(IDS))])
            index = np.searchsorted(offsets,ranks,side='right')-1
            self.triples[:,k-1] = index
            ranks -= offsets[index]
        assert not ranks.any() and (self.triples[:,1:]>self.triples[:,:-1]).all()

    def __getitem__(self,i):
        if isinstance(i,slice):
            return [self[j] for j in range(*i.indices(N))]
        if not 0<=i<N:
            raise IndexError(i)
        a,b,c = self.triples[i//2]
        return dict(rule=f'R9_{i:06}',left=int(a),middle=int(b),right=int(c),direction=1-2*(i%2))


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


class Schedule:
    def __init__(self):
        self.source = None

    def __call__(self,rule,state,eligible,regimes,values):
        if self.source is not values:
            if not np.array_equal(state>=0,eligible):
                raise ValueError('State clock mismatch')
            self.source = values
            self.valid = np.zeros(values.T.shape,bool)
            self.change = np.zeros(values.T.shape,'i1')
            for i,x in enumerate(values.T):
                finite = np.isfinite(x)
                self.valid[i,1:] = eligible[1:] & finite[1:] & finite[:-1]
                self.change[i,1:] = (x[1:]>x[:-1]).astype('i1') - (x[1:]<x[:-1])
        a,b,c = rule['left'],rule['middle'],rule['right']
        valid = self.valid[a] & self.valid[b] & self.valid[c]
        # A sum of +/-3 requires unanimous strict movement.
        score = self.change[a]+self.change[b]+self.change[c]
        signal = ((score==3).astype('i1')-(score==-3))*rule['direction']
        signal[~valid] = 0
        return valid,signal


def pack(**fields):
    stream = io.BytesIO()
    if 'daily' in fields or 'adjusted' in fields:
        np.savez_compressed(stream,**fields)
    else:
        np.savez(stream,**fields)
    return stream.getvalue()


def prepare(create):
    assert RECEIPT.read_text().strip()==RUN
    freeze()
    cells = json.loads((DIR/'manifest.json').read_bytes())['cells']
    rules,parts = design(cells)
    buf = io.BytesIO()
    np.save(buf,rules.triples,allow_pickle=False)
    files = {'triples.npy':buf.getvalue(),'shards.csv':encode(parts)}
    spec = dict(round=9,version=1,descriptive_only=True,inputs=RUN,methods=METHODS,
                engine=round07_stream.identity(),driver=digest(Path(__file__).read_bytes()),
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
    print('Round 9 verified',key,N,len(parts),flush=True)
    return rules,parts


class ProgressStore(Store):
    def commit(self,name,data):
        super().commit(name,data)
        if name.startswith(('replay_','null_')) and int(name.split('_')[-1])%250==0:
            print(name,round(self.guard.elapsed(),2),self.guard.used,flush=True)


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
        store = ProgressStore(guard)
        with patch.object(family,'pack',pack):
            with patch.object(fast,'schedule',Schedule()), patch.object(account,'replay',Single()):
                replay_all(store,parts,rules)
            print('Replay complete',guard.elapsed(),flush=True)
            with patch.object(family,'panel',Panels(480<<20)), patch.object(family,'reduce_part',Reducer()):
                family.family(store,parts,N)
            print('Family complete',guard.elapsed(),flush=True)
    finally:
        guard.close()


if __name__=='__main__':
    main()
