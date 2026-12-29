import json
from pathlib import Path
D=Path(__file__).resolve().parent
for g in ('h1','h2','h3'):
    for k,r in json.loads((D / f'{g}-cli.json').read_bytes()).items():
        print(k, r['exit'], (r['stdout']+r['stderr']).strip()[:350], end=' ')
        if 'report' in r:
            print([(x['field'], x.get('message')) for x in r['report']['diagnostics']][:4]); continue
        print(len(r['before']),len(r['after']),'same',r['before']==r['after'],'marker',r['marker_in_artifacts'])
        for p,m in r['manifests'].items():
            print(' ',p,[s['record_id'].split('-7246')[0] for s in m['snapshots']],[(x['relation'],x['status']) for x in m['references'] if x['to'].startswith(('dataset-','source_revision-'))],sum('stale_view' in c for c in m['caveats']))
r=json.loads((D/'cleanup.json').read_bytes()); print({k:v for k,v in r.items() if k not in ('before','after')},r['before']['head'],r['before']['staged_paths'],Path(r['scratch']).exists())
