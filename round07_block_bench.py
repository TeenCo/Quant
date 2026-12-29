"""Recompute the complete bootstrap from read-only, verified Round 7 panels."""
from round07_speed import REFERENCE, RUN, SEAL, build_id, memory_job, Guard, Store, digest
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import time

HOME = REFERENCE.parent.parent/'blocks_v1'


def identity():
    files = [Path(__file__),Path('round07_blocks.py'),Path('round07_blocks.rs'),
             Path('round07_speed.py'),HOME/'blocks.dll']
    if not __debug__ or SEAL.read_text().strip()!=build_id():
        raise ValueError('Frozen driver mismatch')
    return digest((build_id()+''.join(digest(p.read_bytes()) for p in files)).encode())


class Isolated(Store):
    def __init__(self,guard):
        super().__init__(guard)
        self.archive = Store(SimpleNamespace(root=REFERENCE,identity=build_id(),check=guard.check))
        self.matches = 0

    def read(self,name,required=True):
        if name.startswith(('passive_','replay_')):
            return self.archive.read(name,required)
        return super().read(name,required)

    def commit(self,name,data):
        if not (name.startswith('null_') or name=='family'):
            raise ValueError('Unexpected write')
        # Compare completed payloads only. Reference statistics never enter the calculation.
        if self.archive.read(name)!=data:
            raise ValueError('Not byte-identical: '+name)
        super().commit(name,data)
        self.matches += 1
        if name.endswith('_620'):
            print(name,self.guard.elapsed(),flush=True)


def verify(store):
    spans = {}
    for length in (14,7,28):
        names = [f'null_{length}_{i}' for i in range(621)]
        for name in names:
            if store.read(name)!=store.archive.read(name):
                raise ValueError(name)
        for label,root in [('original',REFERENCE),('blocks',store.guard.root)]:
            times = [(root/(s+'.ok')).stat().st_mtime for s in names]
            spans.setdefault(label,{})[length] = max(times)-min(times)
    data = store.read('family')
    if data!=store.archive.read('family'):
        raise ValueError('Family mismatch')
    return dict(marker_seconds=spans,matched_shards=1863,family_sha256=digest(data))


def main():
    if sys.argv[1:] not in (['benchmark'],['verify']):
        raise SystemExit('Specify benchmark or verify')
    job = memory_job(3<<30)
    key = identity()
    folder = HOME/key
    if sys.argv[1]=='verify':
        print(verify(Isolated(SimpleNamespace(root=folder,identity=key,check=lambda:None))))
        return
    guard = Guard(folder,dict(active_seconds=86400,max_output_bytes=8<<30,
                              reserve_free_bytes=10<<30),key)
    try:
        from freeze_round07 import freeze, DIR, RECEIPT, shards
        import round07_family as family
        from round07_blocks import Reducer
        freeze()
        if RECEIPT.read_text().strip()!=RUN:
            raise ValueError('Wrong run')
        spec = json.loads((DIR/'manifest.json').read_bytes())
        parts = list(shards(spec['cells'],spec['rules']))
        store = Isolated(guard)
        reducer = Reducer()
        old = family.reduce_part
        begin = time.perf_counter()
        try:
            family.reduce_part = reducer
            family.family(store,parts,spec['trials'])
        finally:
            family.reduce_part = old
        elapsed = time.perf_counter()-begin
        report = verify(store)
        report.update(build=key,calculation_seconds=elapsed,computed=store.matches,
                      bounded_draws=reducer.draws,ambiguous_draws=reducer.uncertain,
                      fallback_shards=reducer.fallback)
        if store.matches==1864:
            guard.write(folder/'timing.json',json.dumps(report,indent=2).encode())
        print(report)
    finally:
        guard.close()


if __name__=='__main__':
    main()
