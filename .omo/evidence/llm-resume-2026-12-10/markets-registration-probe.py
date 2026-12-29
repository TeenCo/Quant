import csv, hashlib, io, json, re, subprocess
from pathlib import Path
from collections import Counter
r=Path('Research')
b=(Path(__file__).parent/'migration-baseline.md').read_text(encoding='utf8').split('Separately, four **shared**')[1].split('### Market caveats')[0]
groups=[(name,re.findall(r'`([^`]+)`', ids)) for name,ids in re.findall(r'\| \d+ \| `([^`]+)` \| ([^\n]+)',b)]
expected=[f'Records/Markets/{i}.md' for _,ids in groups for i in ids]
p=r/'Data/LLM research library inventory.csv'
raw=p.read_bytes(); lines=raw.splitlines(keepends=True)
parse=lambda x:list(csv.DictReader(io.StringIO(x.decode('utf-8-sig'),newline='')))
rows=parse(raw); by={a['path']:a for a in rows}
anchor=b'Records/Sources/evidence_assessment-578fca2a-5426-4949-a4e8-406c108512af.md,'
k,=[j for j,l in enumerate(lines) if l.startswith(anchor)]
assert len(expected)==12 and [x['path'] for x in parse(lines[0]+b''.join(lines[k+1:k+13]))]==expected
original=b''.join(lines[:k+1]+lines[k+13:]); digest=hashlib.sha256(original).hexdigest()
print('live SHA256',hashlib.sha256(raw).hexdigest(),'reconstructed SHA256',digest,'physical rows',k+2,k+13)
assert digest=='d2b22f56fcfad9b2f32db44625e4dec99594b5c2b0ed7235d4997364fd9b6935'
for key in (lambda x:x, str.casefold):
    counts=Counter(key(a['path']) for a in rows); assert len(counts)==len(rows)==420
print('420 paths; zero exact or case-folded duplicates')
prior=[a for a in parse(original) if a['path'].startswith('Markets/')]; assert len(prior)==22
for a in prior:
    assert a['migration_status']==by[a['path']]['migration_status']=='pending'
    print('original pending:',a['path'])
read=lambda p:(r/p).read_text(encoding='utf-8-sig')
links=lambda t:{x.split('|')[0].split('#')[0].removeprefix('Research/').removesuffix('.md') for x in re.findall(r'\[\[([^\]]+)\]\]',t)}
for name,ids in groups:
    owner='Markets/'+name; t=read(owner)
    for i in ids:
        path=f'Records/Markets/{i}.md'; note=read(path); row=by[path]
        title=json.loads(re.search(r'^title: (.+)$',note,re.M)[1]); assert json.loads(re.search(r'^record_id: (.+)$',note,re.M)[1])==i
        assert row['title']==title and row['migration_status']=='pending' and 'Records/Markets' in row.values()
        assert f'allocated by {owner};' in ' '.join(row.values())
        assert i in by[owner]['target_record_ids'].split(';') and path[:-3] in links(t) and owner[:-3] in links(note)
        print(path,'|',title,'| Records/Markets | pending | reserved and reciprocal:',owner)
for a in ('diff --cached --name-only','ls-files --unmerged'):
    result=subprocess.check_output(['git','--no-optional-locks',*a.split()]); print(a,repr(result)); assert not result
assert p.read_bytes()==raw
for name,ids in groups:
    for path in ['Markets/'+name,*[f'Records/Markets/{i}.md' for i in ids]]:
        print('\n###', path); print(read(path))
