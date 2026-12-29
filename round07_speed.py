"""Engineering replay of the frozen run, isolated from the original archive."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[var]='1'
import sys
import time
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from round07_guard import memory_job, Guard, Store, digest, atomic
from round07_driver import RUN, SEAL, build_id, replay_all

HOME = Path('market_data/pre_seed_07/fast_v1')
REFERENCE = HOME.parent/'execution'/RUN


def fast_id():
    if SEAL.read_text().strip()!=build_id() or not __debug__:
        raise ValueError('Frozen driver mismatch or disabled checks')
    files = [Path(__file__),Path('round07_fast.py'),Path('round07_fast.rs'),HOME/'audit.dll']
    return digest((build_id()+''.join(digest(p.read_bytes()) for p in files)).encode())


class ParityStore(Store):
    """Check each output against the original receipt before publishing."""
    def commit(self,name,data):
        marker = json.loads((REFERENCE/(name+'.ok')).read_bytes())
        if (marker['identity']!=SEAL.read_text().strip() or marker['name']!=name
                or digest(data)!=marker['sha'] or len(data)!=marker['size']):
            raise ValueError('Parity mismatch '+name)
        super().commit(name,data)


@contextmanager
def accelerated():
    # Process-local adapters keep the sealed driver, checks and reducer untouched.
    import round07_account as account
    import round07_family as family
    from round07_fast import replay
    from register_inference07 import statistics, np
    original = account.replay, family.statistics
    with ThreadPoolExecutor(1) as pool:
        def parallel(x,length,w):
            if len(x)<16 or len(w)!=9999:
                return statistics(x,length,w)
            # BLAS runs single-threaded on each half of the same replicate set.
            left = pool.submit(statistics,x,length,w[:4992])
            obs,right = statistics(x,length,w[4992:])
            check,first = left.result()
            if not np.array_equal(obs,check):
                raise ValueError('Inconsistent observed statistics')
            return obs,np.concatenate((first,right),axis=1)
        try:
            account.replay = replay
            family.statistics = parallel
            yield
        finally:
            account.replay,family.statistics = original


def main():
    if sys.argv[1:]!=['benchmark']:
        raise SystemExit('Specify benchmark for isolated verification')
    start = time.monotonic()
    job = memory_job(3<<30)
    identity = fast_id()
    path = HOME/identity
    guard = Guard(path,dict(active_seconds=86400,max_output_bytes=8<<30,
                            reserve_free_bytes=10<<30),identity)
    try:
        from freeze_round07 import freeze, RECEIPT, DIR, catalogue, shards
        from round07_family import family, check_plan
        if RECEIPT.read_text().strip()!=RUN:
            raise ValueError('Run changed')
        freeze()
        spec = json.loads((DIR/'manifest.json').read_text())
        parts = list(shards(spec['cells'],spec['rules']))
        check_plan(parts,spec['trials'])
        store = ParityStore(guard)
        print('Build',identity,'preflight',time.monotonic()-start,flush=True)
        with accelerated():
            replay_all(store,parts,list(catalogue()))
            print('Replay complete',time.monotonic()-start,flush=True)
            family(store,parts,spec['trials'])
        for p in REFERENCE.glob('*.ok'):
            if json.loads(p.read_bytes())['sha']!=json.loads((path/p.name).read_bytes())['sha']:
                raise ValueError('Archived digest mismatch '+p.name)
        print('Verified',identity,'charged seconds',guard.elapsed(),flush=True)
    finally:
        guard.close()


if __name__=='__main__':
    main()
