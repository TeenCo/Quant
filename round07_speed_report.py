"""Recheck both complete archives. Timing uses the original clock journals."""
import json
from round07_speed import REFERENCE, HOME, fast_id, build_id, digest, atomic


def audit():
    identity = fast_id()
    baseline,fast = REFERENCE,HOME/identity
    names = (['family'] + [p.stem for p in baseline.glob('passive_*.ok')]
             + [f'replay_{i}' for i in range(621)]
             + [f'null_{length}_{i}' for length in (14,7,28) for i in range(621)])
    if len(set(names))!=2508:
        raise ValueError('Incomplete reference')
    results = {}
    for folder,label,key in ((baseline,'original',build_id()),(fast,'fast',identity)):
        clock = json.loads((folder/'clock.json').read_bytes())
        if clock['identity']!=key:
            raise ValueError('Build mismatch')
        times = {}
        for stage in ('replay','null_14','null_7','null_28'):
            markers = [p.stat().st_mtime for p in folder.glob(stage+'_*.ok')]
            times[stage] = max(markers)-min(markers)
        results[label] = dict(build=key,charged_seconds=clock['charged'],
                              first_to_last_marker_seconds=times)
    for name in names:
        a,b = (baseline/name).read_bytes(),(fast/name).read_bytes()
        if a!=b:
            raise ValueError('Payload mismatch '+name)
        sha = digest(a)
        for folder,label in ((baseline,'original'),(fast,'fast')):
            marker = json.loads((folder/(name+'.ok')).read_bytes())
            if marker!=dict(name=name,identity=results[label]['build'],size=len(a),sha=sha):
                raise ValueError('Bad checkpoint '+name)
    results['matches'] = len(names)
    a,b = (results[k]['charged_seconds'] for k in ('original','fast'))
    results.update(speedup=a/b,seconds_saved=a-b,percent_saved=100*(1-b/a))
    target = HOME/(identity+'.json')
    if not target.exists():
        atomic(target,json.dumps(results,indent=2).encode())
    return results


if __name__=='__main__':
    print(json.dumps(audit(),indent=2))
