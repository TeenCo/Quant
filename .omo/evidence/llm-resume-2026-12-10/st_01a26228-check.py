import csv, json, re, subprocess, sys
from collections import Counter
from pathlib import Path

root = Path('Research')
evidence = Path(__file__).parent
prefix = 'st_01a26228'
base = (evidence / 'migration-baseline.md').read_text(encoding='utf-8').split('Separately, four **shared**')[1].split('### Market caveats')[0]
inv = root / 'Data/LLM research library inventory.csv'
with inv.open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
counts = Counter(row['path'] for row in rows)
by_path = {row['path']: row for row in rows}
def text(path):
    return (root / path).read_text(encoding='utf-8-sig')
def links(t):
    return {m.split('|')[0].split('#')[0].removeprefix('Research/').removesuffix('.md') for m in re.findall(r'\[\[([^\]]+)\]\]', t)}
print('inventory', len(rows), 'duplicates', [p for p, n in counts.items() if n != 1])
for name, ids in re.findall(r'\| \d+ \| `([^`]+)` \| ([^\n]+)', base):
    owner = f'Markets/{name}'
    o = by_path[owner]
    for id in re.findall(r'`([^`]+)`', ids):
        p = f'Records/Markets/{id}.md'
        raw = text(p)
        title = json.loads(re.search(r'^title: (.+)$', raw, re.M)[1])
        parsed = json.loads(re.search(r'^record_id: (.+)$', raw, re.M)[1])
        row = by_path.get(p, {})
        print(json.dumps(dict(path=p, title=title, count=counts[p], row=row, exact_id=parsed==id, reservation=id in o['target_record_ids'].split(';'), owner_status=o['migration_status'], forward=p.removesuffix('.md') in links(text(owner)), backlink=owner.removesuffix('.md') in links(raw)), ensure_ascii=False))
for label, data in [('inventory index', by_path['index.md']['links_to_preserve']), ('live index', text('index.md'))]:
    print(label, sorted(x for x in links(data) if 'bacry' in x.lower()))
print('Bacry destination exists', (root / 'Sources/Bacry Mastromatteo Muzy 2015.md').is_file())
print('Market overview statuses', [(r['path'],r['migration_status']) for r in rows if r['path'].startswith('Markets/') and r['path'].count('/')==2])
for args in [['rev-parse','HEAD'],['diff','--cached','--name-only'],['ls-files','--unmerged']]:
    output = subprocess.check_output(['git','--no-optional-locks',*args], text=True).strip()
    print('git', args, repr(output))
