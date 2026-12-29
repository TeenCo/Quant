"""Round 8 exploratory agreement rules. Freeze before any strategy replay."""
from round07_speed import RUN, Guard, Store, digest, memory_job, replay_all
from pathlib import Path
from unittest.mock import patch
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

HOME = Path('market_data/pre_seed_08')
PLAN = HOME/'design_v1'
SEAL = Path('round08.sha256')
N = 100000
SEED = 808437


def schedule(rule, state, eligible, regimes, values):
    if not np.array_equal(state >= 0, eligible):
        raise ValueError('State clock mismatch')
    a, b = values[:,rule['left']], values[:,rule['right']]
    finite = np.isfinite(a) & np.isfinite(b)
    valid = eligible & finite
    valid[0] = False
    valid[1:] &= finite[:-1]
    sig = np.zeros(len(a), dtype='i1')
    up = (a[1:] > a[:-1]) & (b[1:] > b[:-1])
    down = (a[1:] < a[:-1]) & (b[1:] < b[:-1])
    sig[1:] = rule['direction'] * (up.astype('i1') - down.astype('i1'))
    sig[~valid] = 0
    return valid, sig


def design(cells):
    assert len(cells) == 23 and len(IDS) == 437
    rng = np.random.Generator(np.random.PCG64(SEED))
    left, right = np.triu_indices(len(IDS), 1)
    sample = rng.choice(len(left), N//2, replace=False)
    rules, parts = [], []
    for i, (key, _, _) in enumerate(cells):
        start = len(rules)
        count = len(sample)//len(cells) + (i < len(sample)%len(cells))
        for k in sample[start//2:start//2+count]:
            a, b = int(left[k]), int(right[k])
            for d in (1, -1):
                rules.append(dict(rule=f'R8_{len(rules):05}', cell=key, left=a, right=b,
                                  first=IDS[a], second=IDS[b], direction=d))
        for j in range(start,len(rules),256):
            end = min(j+256,len(rules))
            parts.append(dict(shard=len(parts),cell=key,rule_start=j,rule_stop=end,
                              trial_start=j,trial_stop=end,contrasts=3*(end-j)))
    assert len(rules) == len({(r['left'],r['right'],r['direction']) for r in rules}) == N
    family.check_plan(parts,N)
    return rules, parts


def prepare(create):
    assert RECEIPT.read_text().strip() == RUN
    freeze()
    cells = json.loads((DIR/'manifest.json').read_bytes())['cells']
    rules, parts = design(cells)
    files = {'rules.csv':encode(rules), 'shards.csv':encode(parts)}
    spec = dict(round=8, version=1, descriptive_only=True, inputs=RUN, methods=METHODS,
                engine=round07_stream.identity(), driver=digest(Path(__file__).read_bytes()),
                cells=cells, seed=SEED, trials=N, contrasts=3*N, shards=len(parts),
                budget=BUDGET, tables={k:digest(v) for k,v in files.items()})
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
    assert SEAL.read_text().strip() == key
    for name,data in files.items():
        assert (PLAN/name).read_bytes() == data
    print('Round 8 verified',key,len(rules),len(parts),flush=True)
    return rules, parts


def main():
    if not __debug__ or sys.argv[1:] not in (['freeze'],['execute']):
        raise SystemExit('Specify freeze or execute with assertions enabled')
    job = memory_job(3<<30)
    if sys.argv[1] == 'freeze':
        prepare(True)
        return
    key = SEAL.read_text().strip()
    assert len(key)==64 and int(key,16)>=0
    guard = Guard(HOME/'execution'/key,BUDGET,key)
    try:
        rules, parts = prepare(False)
        store = Store(guard)
        with patch.object(fast,'schedule',schedule), patch.object(account,'replay',Single()):
            replay_all(store,parts,rules)
        print('Replay complete',guard.elapsed(),flush=True)
        with patch.object(family,'panel',Panels()), patch.object(family,'reduce_part',Reducer()):
            family.family(store,parts,N)
        print('Family complete',guard.elapsed(),flush=True)
    finally:
        guard.close()


if __name__ == '__main__':
    main()
