"""Create once or independently reconstruct the Round 7 design. Never run trades."""
import csv
import hashlib
import io
import sys
import platform
from datetime import datetime, timezone
from register_inference07 import register, LOCK, OUT, ROOT, Path, json, np, sha
from round07_generator import catalogue, SEED, OBSERVED
from reduce07 import IDS, NAMES, Limits, BATCH, DLL
from reconciled07 import tape
from rebuild_spot07 import spot_dir

DIR = OUT.parent/'run_v1'
RECEIPT = Path('round07_run.sha256')
NOTE = Path('Research/Research/Round 7 execution plan.md')
SIZE = 256
BUDGET = dict(cpu_workers=2, concurrent_shards=1, blas_threads=1,
              max_process_tree_bytes=3<<30, max_output_bytes=8<<30,
              reserve_free_bytes=10<<30, active_seconds=86400,
              shard_rules=SIZE, inference_batch_contrasts=64)
METHODS = 'b230bace7ac399f2dd9903ff2a10be70d49902cc3888df548b128deb18038fe3'


def ledger(cells, rules):
    for ci,(key,_,_) in enumerate(cells):
        for i,r in enumerate(rules):
            trial = ci*len(rules)+i
            yield dict(trial=trial, cell=key, ordinal=i, rule=r['rule'], family=r['family'],
                       shard=ci*((len(rules)+SIZE-1)//SIZE)+i//SIZE,
                       cash=3*trial, passive_long=3*trial+1, fixed=3*trial+2)


def shards(cells, count):
    sid = 0
    for ci,(key,_,_) in enumerate(cells):
        for i in range(0,count,SIZE):
            end = min(i+SIZE,count)
            start = ci*count+i
            yield dict(shard=sid,cell=key,rule_start=i,rule_stop=end,
                       trial_start=start,trial_stop=start+end-i,contrasts=3*(end-i))
            sid += 1


def encode(rows):
    buf = io.StringIO(newline='')
    writer = None
    for row in rows:
        if writer is None:
            writer = csv.DictWriter(buf,fieldnames=row.keys(),lineterminator='\n')
            writer.writeheader()
        writer.writerow(row)
    return buf.getvalue().encode('utf-8')


def inputs(cells):
    paths = [NOTE, DLL, Path(sys.executable), Path(__file__), LOCK/'registration.json']
    paths.extend(Path(p+'.py') for p in ('round07_generator','register_inference07',
        'batch_replay','screen_tape','replay_reconciled07','reconciled07','reduce07',
        'features07_flow','dependence07','interruptions07','rebuild_spot07'))
    for key,s,f in cells:
        folder = spot_dir(s,f)/'tape' if s.endswith('USDT') else BATCH/'grid'/key
        t = tape(key,s,f)
        st = np.load(ROOT/(key+'_states.npy'),allow_pickle=False)
        with np.load(OUT/(key+'.npz'),allow_pickle=False) as data:
            np.testing.assert_array_equal(t.bars[:,14],data['start'])
            np.testing.assert_array_equal(t.bars[:,0]==0,data['eligible'])
            np.testing.assert_array_equal(st>=0,data['eligible'])
            assert data['values'].shape==(len(st),437)
            assert set(np.unique(st[st>=0])).issubset(OBSERVED)
        paths.extend([folder/'manifest.json', ROOT/(key+'_states.npy'), OUT/(key+'.npz')])
    return {str(p):sha(p) for p in paths}


def build():
    if not __debug__:
        raise RuntimeError('Assertions required')
    register()
    reg = LOCK/'registration.json'
    assert sha(reg)==METHODS
    cells = json.loads(reg.read_text())['cells']
    rules = list(catalogue())
    parts = list(shards(cells,len(rules)))
    assert len(cells)==23 and len(IDS)==len(NAMES)==437
    assert len(rules)==len(set(r['rule'] for r in rules))==6718
    assert len(parts)==621 and sum(p['contrasts'] for p in parts)==463542
    files = {'rules.csv':encode(rules), 'trials.csv':encode(ledger(cells,rules)),
             'shards.csv':encode(parts), 'features.csv':encode(
                 dict(column=i,feature=k,name=n) for i,(k,n) in enumerate(zip(IDS,NAMES,strict=True)))}
    design = dict(version=1, status='frozen_paused', methods=METHODS, cells=cells,
        seed=SEED, bit_order=list(OBSERVED), rules=len(rules), state_rules=4096,
        feature_rules=2622, trials=154514, contrasts=463542, shards=len(parts),
        neural_and_fixed_slots=309028, passive_cells=23, budget=BUDGET, limits=vars(Limits()),
        python=platform.python_version(), numpy=np.__version__, inputs=inputs(cells),
        tables={name:hashlib.sha256(data).hexdigest() for name,data in files.items()})
    return design,files


def freeze(create=False):
    design,files = build()
    path = DIR/'manifest.json'
    if create:
        if RECEIPT.exists():
            raise FileExistsError(RECEIPT)
        DIR.mkdir(exist_ok=False)
        for name,data in files.items():
            with (DIR/name).open('xb') as f:
                f.write(data)
        with path.open('x') as f:
            json.dump(dict(design,created_utc=datetime.now(timezone.utc).isoformat()),
                      f,sort_keys=True,indent=2)
        with RECEIPT.open('x') as f:
            f.write(sha(path)+'\n')
    if sha(path)!=RECEIPT.read_text().strip():
        raise ValueError('Run receipt mismatch')
    saved = json.loads(path.read_text())
    saved.pop('created_utc')
    if saved!=design:
        raise ValueError('Changed execution design or inputs')
    for name,data in files.items():
        if (DIR/name).read_bytes()!=data:
            raise ValueError('Changed ledger '+name)
    print('Verified paused run',sha(path))


if __name__=='__main__':
    if sys.argv[1:] not in (['create'],['verify']):
        raise SystemExit('Specify create or verify')
    freeze(sys.argv[1]=='create')
