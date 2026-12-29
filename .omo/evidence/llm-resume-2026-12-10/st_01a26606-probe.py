from pathlib import Path
from collections import Counter
import csv, json, re

E = Path(__file__).parent
R = Path('Research')
s = json.loads((E/'st_01a26606-strict.json').read_text(encoding='utf8'))
print('STRICT', s['requested_paths'], s['safety_scope'], s['valid'], s['diagnostics'], Counter(x['record_type'] for x in s['records']))
assert s['valid'] and not s['diagnostics'] and len(s['records']) == 56
with (R/'Data/LLM research library inventory.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
a = {r['path']:r for r in rows if r['path'].startswith('Research/')}
assert set(a) == {p.relative_to(R).as_posix() for p in (R/'Research').glob('*.md')} and len(a)==32
print('INVENTORY', Counter(r.get('migration_status', r.get('status')) for r in a.values()), 'columns', list(next(iter(a.values()))))
for x in s['records']:
    p = R/x['path']; t=p.read_text(encoding='utf8')
    if x['record_type'] in ('hypothesis','experiment_specification'):
        fields = ('research_stage','falsifier','cost_capacity') if x['record_type']=='hypothesis' else ('relations','selection_controls','exposure_history','costs','falsifier_equivalence')
        print(p.name, '\n'.join(re.search('^'+k+': .+', t, re.M)[0] for k in fields))
h = json.loads((E/'st_01a2622a-retry/h1-cli.json').read_text(encoding='utf8'))
for k in ('H1-boundary','H1-honest-history','H1-approved-null','H1-mislabeled-assessment'):
    d=h[k]; print(k,d['exit'],d['argv'])
    for line in json.dumps(d,indent=2).splitlines():
        if '"message":' in line: print(line.strip())
print('COMPLETE')
