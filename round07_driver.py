"""Production entry point. Verification and synthetic tests cannot launch replay."""
import os
import sys
import json
from pathlib import Path
from round07_guard import Guard, Store, memory_job, digest

FILES = ('round07_driver.py','round07_guard.py','round07_account.py','round07_family.py')
SEAL = Path('round07_driver.sha256')
RUN = 'a8ba6ad9e8c01d6c3ea8e889487828e9c7ab31491fb16aa12bbb7677b46e480f'


def build_id():
    return digest((RUN+''.join(digest(Path(f).read_bytes()) for f in FILES)).encode())


def replay_all(store,parts,rules,loader=None):
    from round07_account import load_cell, passive, replay, COLUMNS, np, DAYS
    from round07_family import pack, ids
    loader = load_cell if loader is None else loader
    active = cell = None
    for p in parts:
        key = p['cell']
        name = f"replay_{p['shard']}"
        ref = 'passive_'+key
        if store.read(name,False) is not None:
            store.read(ref)
            continue
        if key!=active:
            cell = None
            cell = loader(key)
            active = key
            if store.read(ref,False) is None:
                y,meta = passive(cell[0].tape,cell[2])
                store.commit(ref,pack(daily=np.zeros(DAYS) if y is None else y,
                                      metadata=json.dumps(meta,allow_nan=False)))
        subset = rules[p['rule_start']:p['rule_stop']]
        if len(subset)!=len(ids(p)):
            raise ValueError('Schedule mismatch')
        result = replay(cell,subset)
        store.commit(name,pack(**result,trial=ids(p),rule=[r['rule'] for r in subset],
                               cell=key,columns=COLUMNS,modes=['neural','fixed']))


def main():
    if not __debug__ or sys.argv[1:] not in (['verify'],['execute',RUN]):
        raise SystemExit('Use verify or execute with the frozen run digest')
    identity = build_id()
    if SEAL.read_text().strip()!=identity:
        raise ValueError('Driver build changed')
    for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
        os.environ[key]='1'
    sys.dont_write_bytecode = True
    job = memory_job(3<<30)
    budget = dict(active_seconds=86400,max_output_bytes=8<<30,reserve_free_bytes=10<<30)
    execute = sys.argv[1]=='execute'
    root = Path('market_data/pre_seed_07/execution')/RUN
    guard = Guard(root,budget,identity) if execute else None
    try:
        from freeze_round07 import freeze, BUDGET, RECEIPT, DIR, catalogue, shards
        from round07_family import family, check_plan
        if (RECEIPT.read_text().strip()!=RUN or any(BUDGET[k]!=v for k,v in budget.items())
                or BUDGET['max_process_tree_bytes']!=3<<30):
            raise ValueError('Budget or run mismatch')
        freeze()
        manifest = json.loads((DIR/'manifest.json').read_bytes())
        rules = list(catalogue())
        parts = list(shards(manifest['cells'],len(rules)))
        n = manifest['trials']
        check_plan(parts,n)
        if not execute:
            print('Verified driver only',identity)
            return
        store = Store(guard)
        replay_all(store,parts,rules)
        total = family(store,parts,n)
        print('Complete family' if total else 'No eligible tests',root)
    finally:
        if guard:
            guard.close()


if __name__=='__main__':
    main()
