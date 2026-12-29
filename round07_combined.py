"""Fresh, guarded Round 7 replay plus block-sum bootstrap, with archive parity."""
import json
import sys
import time
from pathlib import Path
from unittest.mock import patch
from round07_speed import (REFERENCE, RUN, SEAL, build_id, fast_id, ParityStore,
                           memory_job, Guard, digest, atomic, replay_all)
from round07_block_bench import identity as blocks_id

HOME = REFERENCE.parent.parent/'combined_v1'


def identity():
    return digest((fast_id()+blocks_id()+digest(Path(__file__).read_bytes())).encode())


def verify(folder,key):
    expected = {'family'} | {f'replay_{i}' for i in range(621)}
    expected.update(f'null_{k}_{i}' for k in (14,7,28) for i in range(621))
    expected.update('passive_'+c[0] for c in json.loads(
        (HOME.parent/'run_v1'/'manifest.json').read_bytes())['cells'])
    if len(expected)!=2508:
        raise ValueError('Incomplete design')
    for root in (folder,REFERENCE):
        if {p.stem for p in root.glob('*.ok')}!=expected:
            raise ValueError('Checkpoint coverage mismatch')
    total = 0
    original = build_id()
    for name in sorted(expected):
        payload = (folder/name).read_bytes()
        if payload!=(REFERENCE/name).read_bytes():
            raise ValueError('Different bytes '+name)
        sha = digest(payload)
        for root,build in ((folder,key),(REFERENCE,original)):
            marker = json.loads((root/(name+'.ok')).read_bytes())
            if marker!=dict(name=name,identity=build,sha=sha,size=len(payload)):
                raise ValueError('Invalid receipt '+name)
        total += len(payload)
    return dict(matches=len(expected),payload_bytes=total,family=digest((folder/'family').read_bytes()))


def benchmark(folder,key):
    folder.mkdir(parents=True,exist_ok=False)
    guard = Guard(folder,dict(active_seconds=86400,max_output_bytes=8<<30,
                              reserve_free_bytes=10<<30),key)
    try:
        from freeze_round07 import freeze, RECEIPT, DIR, catalogue, shards
        import round07_account as account
        import round07_family as family
        from round07_fast import replay
        from round07_blocks import Reducer
        if RECEIPT.read_text().strip()!=RUN:
            raise ValueError('Run changed')
        freeze()
        spec = json.loads((DIR/'manifest.json').read_bytes())
        parts = list(shards(spec['cells'],spec['rules']))
        family.check_plan(parts,spec['trials'])
        store = ParityStore(guard)
        reducer = Reducer()
        preflight = guard.elapsed()
        print('Preflight',preflight,key,flush=True)
        with patch.object(account,'replay',replay),patch.object(family,'reduce_part',reducer):
            replay_all(store,parts,list(catalogue()))
            end = guard.elapsed()
            print('Replay complete',end,flush=True)
            family.family(store,parts,spec['trials'])
        finished = guard.elapsed()
        print('Family complete',finished,flush=True)
        stats = dict(build=key,run=RUN,fast=fast_id(),blocks=blocks_id(),
                     preflight_seconds=preflight,replay_seconds=end-preflight,
                     family_seconds=finished-end,bounded_draws=reducer.draws,
                     ambiguous_draws=reducer.uncertain,fallback_shards=reducer.fallback)
        guard.write(folder/'stages.json',json.dumps(stats,indent=2).encode())
    finally:
        guard.close()


def main():
    if sys.argv[1:] not in (['benchmark'],['verify']):
        raise SystemExit('Specify benchmark for a fresh run or verify for a read-only comparison')
    job = memory_job(3<<30)
    key = identity()
    folder = HOME/key
    if sys.argv[1]=='benchmark':
        benchmark(folder,key)
    start = time.monotonic()
    report = verify(folder,key)
    report.update(json.loads((folder/'stages.json').read_bytes()))
    def seconds(path):
        return json.loads((path/'clock.json').read_bytes())['charged']
    original,combined = seconds(REFERENCE),seconds(folder)
    report.update(original_seconds=original,combined_seconds=combined,
                  speedup=original/combined,percent_saved=100*(1-combined/original),
                  verification_seconds=time.monotonic()-start)
    if sys.argv[1]=='benchmark':
        atomic(HOME/(key+'.json'),json.dumps(report,indent=2).encode())
    print(report)


if __name__=='__main__':
    main()
