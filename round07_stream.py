"""One-cell replay and single-worker bootstrap using an isolated immutable store."""
import json
import sys
import time
from pathlib import Path
from unittest.mock import patch
import round07_turbo as turbo
from round07_speed import REFERENCE, RUN, memory_job, Guard, Store, atomic, replay_all, digest, build_id

HOME = REFERENCE.parent.parent/'stream_v1'


def identity():
    return digest((turbo.identity()+digest(Path(__file__).read_bytes())).encode())


class VerifiedStore(Store):
    """Reuse readback-verified null outputs under the exclusive run lock."""
    def __init__(self,guard):
        super().__init__(guard)
        self.remaining = 180<<20
        self.saved = {}
        self.original = build_id()

    def commit(self,name,data):
        path = self.guard.root/name
        ok = path.with_suffix('.ok')
        if ok.exists():
            raise FileExistsError(name)
        receipt = dict(name=name,identity=self.original,size=len(data),sha=digest(data))
        if receipt!=json.loads((REFERENCE/ok.name).read_bytes()):
            raise ValueError('Reference mismatch '+name)
        self.guard.write(path,data)
        if path.read_bytes()!=data:
            raise OSError('Readback failed')
        receipt['identity'] = self.guard.identity
        self.guard.write(ok,json.dumps(receipt).encode())
        if name.startswith('null_') and len(data)<=self.remaining:
            self.saved[name] = data,receipt
            self.remaining -= len(data)

    def read(self,name,required=True):
        if name in self.saved:
            self.guard.check()
            data,receipt = self.saved[name]
            path = self.guard.root/name
            if (json.loads(path.with_suffix('.ok').read_bytes())!=receipt
                    or path.read_bytes()!=data):
                raise ValueError('Changed null checkpoint '+name)
            return data
        return super().read(name,required)


def benchmark(folder,key):
    folder.mkdir(parents=True,exist_ok=False)
    guard = Guard(folder,dict(active_seconds=86400,max_output_bytes=8<<30,
                              reserve_free_bytes=10<<30),key)
    try:
        from freeze_round07 import freeze, RECEIPT, DIR, catalogue, shards
        import round07_account as account
        import round07_family as family
        from round07_blocks import Reducer
        from round07_single import Single,Panels
        if RECEIPT.read_text().strip()!=RUN:
            raise ValueError('Run changed')
        freeze()
        spec = json.loads((DIR/'manifest.json').read_bytes())
        parts = list(shards(spec['cells'],spec['rules']))
        family.check_plan(parts,spec['trials'])
        store = VerifiedStore(guard)
        reducer = Reducer()
        pre = guard.elapsed()
        print('Preflight',pre,key,flush=True)
        with patch.object(account,'replay',Single()):
            replay_all(store,parts,list(catalogue()))
        mid = guard.elapsed()
        print('Replay complete',mid,flush=True)
        panels = Panels()
        with patch.object(family,'panel',panels),patch.object(family,'reduce_part',reducer):
            family.family(store,parts,spec['trials'])
        end = guard.elapsed()
        print('Family complete',end,flush=True)
        stats = dict(build=key,run=RUN,preflight_seconds=pre,replay_seconds=mid-pre,
                     family_seconds=end-mid,panels_cached=len(panels.cache),null_cached=len(store.saved),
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
    start = time.monotonic()
    report = turbo.prior.verify(folder,key)
    report.update(json.loads((folder/'stages.json').read_bytes()))
    def seconds(path):
        return json.loads((path/'clock.json').read_bytes())['charged']
    original,combined,current = map(seconds,(REFERENCE,turbo.prior.HOME/turbo.prior.identity(),folder))
    report.update(original_seconds=original,combined_seconds=combined,current_seconds=current,
                  speedup=combined/current,percent_saved=100*(1-current/combined),
                  verification_seconds=time.monotonic()-start)
    if sys.argv[1]=='benchmark':
        atomic(HOME/(key+'.json'),json.dumps(report,indent=2).encode())
    print(report)


if __name__=='__main__':
    main()
