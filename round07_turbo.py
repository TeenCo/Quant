"""Fresh benchmark for the exact Round 7 grid. No reuse of archived results."""
from concurrent.futures import ThreadPoolExecutor
from time import monotonic
from unittest.mock import patch
import json
import sys
from pathlib import Path
import round07_combined as prior
from round07_speed import REFERENCE, RUN, memory_job, Guard, ParityStore, atomic, replay_all, digest

HOME = REFERENCE.parent.parent/'single_v1'


def identity():
    files = [Path(__file__),Path('batch_replay.rs'),Path('round07_single.rs'),
             Path('round07_single.py'),HOME/'single.dll']
    return digest((prior.identity()+''.join(digest(p.read_bytes()) for p in files)).encode())


def split_bounds(pool,fn):
    # Same 64-contrast batch and disjoint replicate ranges, no parallel shards.
    def bounds(a,b,idx,q,n,k,start,best,second,winner):
        cut = n//2
        left = pool.submit(fn,a,b,idx,q,cut,k,start,best,second,winner)
        try:
            right = fn(a,b,idx+4*cut*(q+1),q,n-cut,k,start,
                       best+8*cut,second+8*cut,winner+4*cut)
        finally:
            status = left.result()
        return status or right
    return bounds


def benchmark(folder,key):
    folder.mkdir(parents=True,exist_ok=False)
    guard = Guard(folder,dict(active_seconds=86400,max_output_bytes=8<<30,
                              reserve_free_bytes=10<<30),key)
    try:
        from freeze_round07 import freeze, RECEIPT, DIR, catalogue, shards
        import round07_account as account
        import round07_family as family
        import round07_blocks as blocks
        from round07_single import Single,Panels
        if RECEIPT.read_text().strip()!=RUN:
            raise ValueError('Run changed')
        freeze()
        spec = json.loads((DIR/'manifest.json').read_bytes())
        parts = list(shards(spec['cells'],spec['rules']))
        family.check_plan(parts,spec['trials'])
        store = ParityStore(guard)
        reducer = blocks.Reducer()
        pre = guard.elapsed()
        print('Preflight',pre,key,flush=True)
        with patch.object(account,'replay',Single()):
            replay_all(store,parts,list(catalogue()))
        mid = guard.elapsed()
        print('Replay complete',mid,flush=True)
        panels = Panels()
        with ThreadPoolExecutor(1) as pool:
            parallel = split_bounds(pool,blocks.kernel())
            with patch.object(family,'panel',panels),patch.object(family,'reduce_part',reducer),patch.object(blocks,'kernel',lambda: parallel):
                family.family(store,parts,spec['trials'])
        end = guard.elapsed()
        print('Family complete',end,flush=True)
        stats = dict(build=key,run=RUN,preflight_seconds=pre,replay_seconds=mid-pre,
                     family_seconds=end-mid,panels_cached=len(panels.cache),
                     bounded_draws=reducer.draws,ambiguous_draws=reducer.uncertain,
                     fallback_shards=reducer.fallback)
        guard.write(folder/'stages.json',json.dumps(stats,indent=2).encode())
    finally:
        guard.close()


def main():
    if sys.argv[1:] not in (['benchmark'],['verify']):
        raise SystemExit('Specify benchmark or verify')
    job = memory_job(3<<30)
    key = identity()
    folder = HOME/key
    if sys.argv[1]=='benchmark':
        benchmark(folder,key)
    start = monotonic()
    report = prior.verify(folder,key)
    report.update(json.loads((folder/'stages.json').read_bytes()))
    def seconds(path):
        return json.loads((path/'clock.json').read_bytes())['charged']
    original,combined,current = map(seconds,(REFERENCE,prior.HOME/prior.identity(),folder))
    report.update(original_seconds=original,combined_seconds=combined,current_seconds=current,
                  speedup=combined/current,percent_saved=100*(1-current/combined),
                  verification_seconds=monotonic()-start)
    if sys.argv[1]=='benchmark':
        atomic(HOME/(key+'.json'),json.dumps(report,indent=2).encode())
    print(report)


if __name__=='__main__':
    main()
