import json
from pathlib import Path
D = Path(__file__).resolve().parent
for x in ('h1', 'h2', 'h3'):
    data = json.loads((D / f'{x}-cli.json').read_bytes())
    for key, row in data.items():
        if 'report' in row:
            print(key, row['exit'], len(row['report']['records']), [d['field'] for d in row['report']['diagnostics']])
            continue
        for m in row['manifests'].values():
            assert all(s['content'].startswith('---\n') for s in m['snapshots'])
        print(key, row['exit'], 'before/after', len(row['before']), len(row['after']), 'same', row['before'] == row['after'], 'marker', row['marker_in_artifacts'])
        for m in row['manifests'].values():
            print(' snapshots', [s['record_id'].split('-7246')[0] for s in m['snapshots']], 'status', [(r['relation'],r['status']) for r in m['references'] if r['to'].startswith(('dataset-', 'source_revision-'))], 'historical', [s for s in m['caveats'] if 'stale_view' in s or 'historical' in s], 'exclusions', len(m['exclusions']))
receipt = json.loads((D / 'cleanup-probe.json').read_bytes())
assert receipt['before'] == receipt['after'] and not Path(receipt['scratch']).exists()
for p in sorted(D.glob('offline-*.log')):
    lines = p.read_text(encoding='utf-8').splitlines()
    scratch = Path(next(s.removeprefix('scratch=') for s in lines if s.startswith('scratch=')))
    assert not scratch.exists()
    print(p.name, [s for s in lines if s.startswith(('exit=', 'Ran ', 'OK', 'FAILED'))], 'scratch absent', not scratch.exists())
