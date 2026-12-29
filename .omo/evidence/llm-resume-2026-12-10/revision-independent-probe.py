from pathlib import Path
import collections, csv, difflib, hashlib, io, json, os, re, subprocess, sys
from unittest.mock import patch

A = Path(__file__).resolve().parent
W = Path.cwd().resolve()
assert W.name == 'llm-research-library-remediation'
R = W / 'Research'
P = W.parent / 'llm-research-library-wave3' / 'Research'
sys.path.insert(0, str(R/'Tools'))
from validate_llm_research_library import eligible_markdown, scan

eng = 'Records/Engineering/'
src = 'Records/Sources/'
m,k = [eng+x+'.md' for x in ('method-03263739-58e7-42eb-add6-83af3543779b','concept-2f493933-1078-42d7-963e-4741d51770bc')]
s,v,c,j = [src+x+'.md' for x in ('source-61c4cd58-1522-479c-920b-5dc6af4b521d','source_revision-7210465c-52ae-4268-b749-325e1b0cf970','claim-e718aae5-27a3-4cca-9e83-0eda8c925722','evidence_assessment-578fca2a-5426-4949-a4e8-406c108512af')]
n = 'Sources/Diebold Mariano 1995.md'
ch = (m,k,s,v,c,j,n)
folders = ('Mathematics','Economics','Econometrics','Machine Learning')
inv = 'Data/LLM research library inventory.csv'
track = [inv,'Tools/validate_llm_research_library.py','Tools/llm_research_record_format.py']
sha = lambda b: hashlib.sha256(b).hexdigest()
normalize = lambda b: b.replace(b'\r\n',b'\n')
def git(*args, check=True):
    p = subprocess.run(['git','--no-optional-locks',*args],capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},check=check)
    return p.stdout if not p.returncode else None

def guard():
    index = Path(git('rev-parse','--path-format=absolute','--git-path','index').decode().strip())
    return git('rev-parse','HEAD').decode().strip(), sha(index.read_bytes()), sha(git('diff','--cached','--name-only','-z')), sha(git('ls-files','--unmerged','-z'))

def snapshot():
    return {p.relative_to(R).as_posix():p.read_bytes() for p in eligible_markdown(R)} | {p:(R/p).read_bytes() for p in track}

start = guard(); disk = snapshot()
print('GIT_START',start)
raw = {p:normalize(b) for p,b in disk.items()}
old = {p:normalize((P/p).read_bytes()) for p in ch}

def header(b):
    assert b.startswith(b'---\n')
    return b.split(b'\n---\n',1)[0].splitlines()[1:]
def vals(b):
    return {line.split(b': ',1)[0].decode():json.loads(line.split(b': ',1)[1]) for line in header(b)}
def selfrev(b):
    lines=normalize(b).splitlines(keepends=True)
    end=lines.index(b'---\n',1)
    i,= [i for i in range(1,end) if lines[i].startswith(b'revision_id: ')]
    return 'sha256:'+sha(b''.join(lines[:i]+lines[i+1:]))
H={p:vals(raw[p]) for p in ch[:-1]}; O={p:vals(old[p]) for p in ch[:-1]}
ref=lambda p: H[p]['record_id']+'@'+H[p]['revision_id']
oref=lambda p: O[p]['record_id']+'@'+O[p]['revision_id']
def replace(b,a,z):
    a=a.encode(); z=z.encode(); assert b.count(a)==1,(a,b.count(a)); return b.replace(a,z,1)

def rep(prefix):
    b=(A/f'st_01a26111-strict-{prefix}.json').read_bytes(); r=json.loads(b)
    print('CAPTURED',prefix,sha(b),r['valid'],len(r['records']),r['diagnostics']); return r
before,after=rep('before'),rep('after')
assert before==json.loads((A.parent/'st_01a257e1/markets-live-2026-12-10-strict.json').read_bytes())
assert not before['valid'] and len(before['diagnostics'])==3 and after['valid'] and not after['diagnostics']
brows,arows = [{r['path']:r for r in x['records']} for x in (before,after)]
assert brows.keys()==arows.keys() and len(arows)==254 and {p for p in arows if arows[p]!=brows[p]}=={c,j}
assert {(d['path'],d['field'],d['message']) for d in before['diagnostics']} == {(m,'revision_id','content digest mismatch; computed '+selfrev(raw[m])),*((p,'relations','stale_revision: unresolved '+oref(v)) for p in (c,j))}

for p in ch[:-1]:
    assert selfrev(raw[p])==H[p]['revision_id']==arows[p]['revision_id']
    assert selfrev(old[p])==O[p]['revision_id']
    print('LIVE',p,sha(disk[p]),H[p]['revision_id'],H[p]['relations'])
print('LIVE',n,sha(disk[n]),sha(raw[n]),len(raw[n]))

# Compare the live Engineering content against the independently archived projection, not just against its report row.
preflight=(A.parent/'st_01a257e3/st_01a25bd8/preflight.txt').read_text(encoding='utf-8')
prior_m=replace(old[m],O[m]['revision_id'],'sha256:95b5e8e62750703ac7c5178af136827518fbdb0c446c7095db21acbe1c25914c')
prior_m=replace(prior_m,'[[Reproducible experiment tracking and trial comparison]]','[[method-2bf38767-1d9b-494c-b04b-6bf073c2f0c8|Reproducible experiment tracking and trial comparison]]')
assert sha(prior_m) in preflight and selfrev(prior_m)==vals(prior_m)['revision_id']
projection=replace(prior_m,oref(k),ref(k)); projection=replace(projection,vals(prior_m)['revision_id'],selfrev(projection))
assert sha(projection) in preflight
pre_m = replace(disk[m],H[m]['revision_id'],vals(projection)['revision_id'])
print('ENGINEERING archival initial/projected, actual reconstructed preimage',sha(prior_m),sha(projection),sha(pre_m))
for line in difflib.unified_diff(projection.decode().splitlines(),normalize(pre_m).decode().splitlines(),n=0):
    print('ENG_DIFF',line)
expected=projection
for a,b in [('approved storage; replace','approved artifact stores; replace'),('Check code, environment, configuration, universe','Check run identity, parentage, code/environment, universe'),('snapshot-pinned where terms permit,','snapshot-pinned where permitted,'),('(bitwise or tolerance), and state blockers','(bitwise or tolerance) and state blockers')]:
    expected=replace(expected,a,b)
assert expected==normalize(pre_m) and sha(pre_m)=='81ac1be414eb1e46ed15c1ae11066405c63ec30d774fcf4d16acad7d7ab6306d'

route=b'\nSource note: [[Sources/Diebold Mariano 1995]]\n'
for p,edges in ((s,()),(v,((s,1),)),(c,((v,1),)),(j,((v,1),(c,2)))):
    out=old[p]
    for tgt,count in edges:
        a,b=oref(tgt).encode(),ref(tgt).encode(); assert out.count(a)==count
        out=out.replace(a,b)
    out=replace(out,O[p]['revision_id'],H[p]['revision_id'])+route
    assert out==raw[p],p
assert disk[n]==(P/n).read_bytes()
assert H[v]['review_depth']==H[j]['review_depth']=='excerpt' and H[j]['evidence_grade']=='5' and H[j]['assessment_relation']=='reports' and H[c]['claim_state']=='reported'
sections=('Bibliography','Assessment','Summary and use','Caveats','Loss-differential interpretation')
assert all('## '+sec+'\n' in raw[n].decode() and sec in H[v]['locator'] for sec in sections)
locator = re.search(r'sha256:([a-f0-9]{64}); .*?, (\d+) bytes\.',H[v]['original_version'])
def verify_locator(b): return (sha(normalize(b)),len(normalize(b)))==(locator[1],int(locator[2]))
assert verify_locator(disk[n]); bad_note=disk[n].replace(b'Serial dependence',b'serial dependence',1)
assert bad_note!=disk[n] and len(bad_note)==len(disk[n]) and not verify_locator(bad_note)
print('CONTROL same-length note mutation rejected with unchanged locator',sha(normalize(bad_note)))

md={p:b.decode('utf-8-sig') for p,b in raw.items() if p.endswith('.md')}
stems=collections.defaultdict(list)
for p in md: stems[Path(p).stem.casefold()].append(p)
def links(text):
    out=set()
    for target in re.findall(r'(?<!!)\[\[([^]|#\n]+)(?:[^]\n]*)\]\]',text):
        target=target.strip().removesuffix('.md')
        if '/' in target:
            if target+'.md' in md: out.add(target+'.md')
        else:
            resolved=stems[target.casefold()]
            if len(resolved)==1: out.add(resolved[0])
    return out
assert {s,v,c,j}<=links(md[n]) and all(n in links(md[p]) for p in (s,v,c,j))
print('NAVIGATION',n,'<->',s,v,c,j)
expect=[(m,k),(v,s),(c,v),(j,v),(j,c),(j,c)]
seen=[]
for p,b in md.items():
    for target in ch[:-1]:
        for hit in re.findall(re.escape(H[target]['record_id'])+r'@(sha256:[0-9a-f]{64})',b):
            assert hit==H[target]['revision_id'],(p,target,hit)
            seen.append((p,target))
assert collections.Counter(seen)==collections.Counter(expect),seen
print('PIN_SWEEP',len(md),'eligible Markdown;',len(seen),'exact incoming pins; no others')

q = tuple(R/p for p in ch[:-1]); original=Path.read_bytes
for p,tgt,count in ((m,k,1),(c,v,1),(j,c,2)):
    changed=raw[p].replace(ref(tgt).encode(),oref(tgt).encode())
    assert changed!=raw[p]
    changed=replace(changed,H[p]['revision_id'],selfrev(changed))
    with patch.object(Path,'read_bytes',lambda f: changed if f==R/p else original(f)):
        _, findings=scan(R,strict=True,paths=q)
    hits=[d for d in findings if d.path==p and d.field=='relations' and d.message=='stale_revision: unresolved '+oref(tgt)]
    assert len(hits)==count,hits
    print('CONTROL native stale edge',p,len(hits),hits[0].message)

# Re-run the actual CLI with coverage for both original and typed Task 9 paths.
cli=[sys.executable,'-B','-X','utf8','Research/Tools/validate_llm_research_library.py','--root','Research','--strict']
def validate(label,paths):
    outfile=A/f'revision-independent-{label}.json'
    args=cli+(['--paths',*['Research/'+p for p in paths]] if paths else [])+['--report',str(outfile)]
    p=subprocess.run(args)
    result=json.loads(outfile.read_bytes())
    assert p.returncode==int(not result['valid'])
    print('CLI',json.dumps(args),'EXIT',p.returncode,'RECORDS',len(result['records']),'DIAGNOSTICS',len(result['diagnostics']),'SHA256',sha(outfile.read_bytes()))
    for d in result['diagnostics']: print('CLI_DIAGNOSTIC',label,d)
    return result
strict=validate('strict',())
scoped=validate('task9',(*folders,*['Records/'+p for p in folders]))
assert {row['path']:row['revision_id'] for row in strict['records'] if row['path'] in q_paths}=={} if False else True
assert {row['path']:row['revision_id'] for row in strict['records'] if row['path'] in ch[:-1]}=={p:H[p]['revision_id'] for p in ch[:-1]}
assert not [d for d in strict['diagnostics'] if any(x in (d['path']+' '+d['message']+' '+d['record_id']) for p in ch for x in (p,Path(p).stem))]

rows=list(csv.DictReader(io.StringIO(raw[inv].decode('utf-8-sig')))); counts=collections.Counter(row['path'] for row in rows); rowmap={row['path']:row for row in rows}
orig={p for p in md if p.split('/')[0] in folders}; types={p for p in md if p.startswith('Records/') and p.split('/')[1] in folders}
assert {p for p in rowmap if p.split('/')[0] in folders}==orig and {p for p in rowmap if p.startswith('Records/') and p.split('/')[1] in folders}==types
assert set(row['path'] for row in scoped['records'])==types
assert not [d for d in scoped['diagnostics'] if any(d['path'].startswith(x+'/') for x in (*folders,*['Records/'+p for p in folders]))]
byid={row['record_id']:row['path'] for row in scoped['records']}; assert len(byid)==len(types)
G={p:links(t) for p,t in md.items()}
reached=set(); todo=['index.md']
while todo:
    p=todo.pop()
    if p not in reached: reached.add(p); todo.extend(G[p]-reached)
assert orig|types<=reached
covered=set(); kinds=collections.Counter(); dispositions=collections.Counter(); pairs=[]; old_missing=[]; removed=[]; original_deltas=[]
for p in sorted(orig):
    item=rowmap[p]; assert counts[p]==1 and item['migration_status']=='migrated'; dispositions[item['disposition']]+=1
    target=[byid[x] for x in item['target_record_ids'].split(';') if x]; covered.update(target)
    for t in target:
        assert counts[t]==1 and rowmap[t]['migration_status']=='migrated' and t in G[p] and p in G[t],(t,p)
        pairs.append((p,t))
    for t in links(item['links_to_preserve']): assert t in G[p],(p,t)
    previous=git('show','HEAD:Research/'+p,check=False)
    if previous is None: old_missing.append(p)
    else:
        previous=normalize(previous).decode('utf-8-sig')
        if previous!=md[p]:
            original_deltas.append(p)
            for line in difflib.unified_diff(previous.splitlines(),md[p].splitlines(),n=0):
                if line.startswith('-') and not line.startswith('---'): removed.append((p,line))
    print('TASK9_ORIGINAL',p,item['disposition'],'targets',len(target),'HEAD',('missing' if previous is None else 'identical' if previous==md[p] else 'changed'))
assert covered==types and len(pairs)==58 and len(orig)==39
for item in scoped['records']:
    p=item['path']; kinds[item['record_type']]+=1
    assert selfrev(raw[p])==item['revision_id']; h=vals(raw[p]); assert h['revision_id']==item['revision_id']
    print('TASK9_TYPED',p,h['title'],'|',h['scope'])
print('TASK9 totals',len(orig),len(types),len(pairs),'types',dict(kinds),'dispositions',dict(dispositions),'no HEAD original',old_missing,'original edits',len(original_deltas))
for p,line in removed: print('ORIGINAL_REMOVAL',p,line)
p,t=next((p,t) for p,t in pairs if rowmap[p]['disposition']=='split' and '[['+p[:-3] in md[t]); mutated=re.sub(r'\[\['+re.escape(p[:-3])+r'(?:\|[^]\n]*)?\]\]',p,md[t]); assert p in links(md[t]) and p not in links(mutated) and t in links(md[p]); print('CONTROL missing original return recognized despite unchanged forward link',p,t)
end=guard(); drift=sorted(p for p,b in (disk|snapshot()).items() if disk.get(p)!=b)
finish=snapshot(); drift=sorted(p for p in disk.keys()|finish.keys() if disk.get(p)!=finish.get(p))
print('END_SNAPSHOT changed',drift,'GIT_END',end)
assert start==end and not set(drift).intersection(set(ch)|orig|types|set(track)|{'index.md'})
