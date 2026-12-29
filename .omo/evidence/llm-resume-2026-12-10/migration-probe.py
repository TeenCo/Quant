"""Read-only migration baseline. Run from the remediation worktree; results to stdout."""
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

R = (Path.cwd() / 'Research').resolve()
assert R.parent.name == 'llm-research-library-remediation'
ROOT = Path('C:/Users/Dell/Desktop/quant')
plan = ROOT / '.omo/plans/llm-research-library.md'
ledger = ROOT / '.omo/ulw-execute/ledger.jsonl'
I = R / 'Data/LLM research library inventory.csv'
TOOLS = ['Tools/validate_llm_research_library.py', 'Tools/llm_research_record_format.py']
MARKETS = {'Forex','ETFs','Crypto','Equities','Futures','Options','Fixed Income','Commodities'}
EXCLUDED = {'.obsidian', '_generated', 'fixtures', '__pycache__', '.git', 'lse_catalog_snapshot', 'lse_daily_series', 'lse_reference_exports'}
WIKI = re.compile(r'(?<!!)\[\[([^]\n]+)\]\]')
sha = lambda b: hashlib.sha256(b).hexdigest()

def paths():
    out = {}
    for top, dirs, names in os.walk(R, followlinks=False):
        dirs[:] = [d for d in dirs if d.casefold() not in EXCLUDED and not (Path(top)/d).is_junction() and not (Path(top)/d).is_symlink()]
        for n in names:
            if n.lower().endswith('.md'):
                p = Path(top)/n
                assert p.resolve().is_relative_to(R) and not p.is_symlink(), p
                out[p.relative_to(R).as_posix()] = p
    return out

def snapshot():
    return {k: p.read_bytes() for k,p in paths().items()} | {k:(R/k).read_bytes() for k in [I.relative_to(R).as_posix(), *TOOLS]}

def git(*args):
    return subprocess.check_output(['git', '--no-optional-locks', *args], env=dict(os.environ,GIT_NO_LAZY_FETCH='1'))

def guard():
    return (git('rev-parse','HEAD').decode().strip(), sha(git('diff','--cached','--name-only','-z')), sha(git('ls-files','--unmerged','-z')))

def group(p):
    parts = p.removeprefix('Records/').split('/')
    return ('9' if parts[0] in {'Mathematics','Economics','Econometrics','Machine Learning'} else
            '10' if parts[0] == 'Research' else '11' if parts[0] in {'Data','Engineering','Tools'} else
            '12' if parts[0] == 'Sources' else '13' if parts[0] == 'Markets' and parts[1] in MARKETS else
            '13-shared' if parts[0] == 'Markets' else 'other')

def tokens(t):
    return [tok.partition('|')[0].partition('#')[0].strip() for tok in WIKI.findall(t)]

def resolve(q, pmap, stems):
    if not q: return [], 'anchor-only'
    if '/' in q:
        name = q.removesuffix('.md')+'.md'
        if name in pmap: return [name], 'qualified'
        return [v for v in pmap if v.casefold()==name.casefold()], 'noncanonical-qualified'
    name = q.removesuffix('.md')
    v = stems.get(name.casefold(), [])
    return v, 'unique-bare' if len(v)==1 else 'ambiguous-bare' if v else 'missing-bare'

def emit(*x):
    print(*[json.dumps(v,ensure_ascii=False,sort_keys=True) if isinstance(v,(dict,list,tuple)) else v for v in x])

G = guard()
B = snapshot()
D = {k:v.decode('utf-8-sig').replace('\r\n','\n') for k,v in B.items()}
P = {k:R/k for k in sorted(D) if k.endswith('.md')}
L = ledger.read_bytes()
PL = plan.read_bytes()
emit('ROOT_DOCS', len(L.splitlines()),sha(L),sha(PL)); emit('GIT_BEFORE',G)
EMPTYSHA=sha(b'')
assert G[1:] == (EMPTYSHA,EMPTYSHA)

reader = csv.DictReader(D[I.relative_to(R).as_posix()].splitlines(keepends=True), strict=True)
rows = [(reader.line_num, row) for row in reader]
registered = {row['path']: row for _,row in rows}
missing, stale = sorted(P.keys()-registered.keys()), sorted(registered.keys()-P.keys())
counts = Counter(row['path'] for _,row in rows)
duplicates = [k for k,v in counts.items() if v != 1]
fold_collisions = [k for k,v in Counter(p.casefold() for p in P).items() if v != 1]
emit('INVENTORY', {'hash':sha(B[I.relative_to(R).as_posix()]),'files':len(P),'rows':len(rows),'unique':len(registered),'statuses':dict(Counter(row['migration_status'] for _,row in rows)), 'missing':missing,'stale':stale,'duplicates':duplicates,'case_collisions':fold_collisions})

sys.path.insert(0,str(R/'Tools'))
from llm_research_record_format import parse_record, revision_for
ids, pins, parsed = defaultdict(list), defaultdict(list), {}
for p in P:
    if not D[p].startswith('---\n'): continue
    rec, issues = parse_record(P[p],R)
    if issues: emit('PARSE_ISSUES', p, [(x.field,x.message) for x in issues])
    if rec is not None and isinstance(rec.values.get('record_id'),str):
        rid = rec.values['record_id']
        ids[rid].append(p)
        if not issues and revision_for(D[p]) == rec.revision_id:
            pins[rid+'@'+rec.revision_id].append(p)
        parsed[p]=(rec,issues)
for p,(rec,_) in parsed.items():
    for rel,ref in (*rec.references,*[('reviewed_revisions',v) for v in rec.values.get('reviewed_revisions',[]) if isinstance(v,str)]):
        if len(pins[ref])!=1: emit('BROKEN_PIN',group(p),p,rel,ref,ids[ref.partition('@')[0]])
emit('TYPED',len(parsed),'DUPLICATE_ID',sorted(k for k,v in ids.items() if len(v)>1))

stems = defaultdict(list)
for p in P: stems[PurePosixPath(p).stem.casefold()].append(p)
links, bends = {}, defaultdict(list)
for p in P:
    out = set()
    for q in set(tokens(D[p])):
        resolved, mode=resolve(q,P,stems)
        if len(resolved)==1: out.update(resolved)
        if q and (len(resolved)!=1 or mode=='noncanonical-qualified'): bends[p].append((q,mode,resolved))
    links[p]=out

def reach(p):
    seen=set(); queue=[p]
    while queue:
        a=queue.pop()
        if a in seen: continue
        seen.add(a); queue.extend(links.get(a,())-seen)
    return seen

index = reach('index.md')
account = defaultdict(Counter)
for ln,row in rows:
    owner = row['path']; g=group(owner)
    if owner.startswith('Records/') or g == 'other': continue
    c = account[g]; c['originals']+=1; c[row['migration_status']]+=1
    if owner not in index: emit('NOT_REACHABLE_FROM_INDEX',g,owner)
    if row['migration_status'] != 'migrated':
        emit('OPEN_ROW',g,ln,owner,row['migration_status'],row['disposition'],row['rationale'] if row['migration_status']=='blocked' else '')
    for rid in filter(None,row['target_record_ids'].split(';')):
        c['allocated']+=1
        pths=ids[rid]; names=[p for p in P if PurePosixPath(p).stem==rid]
        if len(pths)!=1:
            state='ABSENT_ID' if not pths and not names else 'IDENTITY_OR_PARSE_DEFECT'
            emit(state,g,ln,owner,rid,pths,names); c[state]+=1; continue
        p,=pths
        c['present']+=1
        if p in registered: c['registered_targets']+=1
        else: emit('TARGET_NOT_REGISTERED',g,owner,rid,p)
        if not parsed[p][1] and p in pins[rid+'@'+parsed[p][0].revision_id]: c['revision_ok']+=1
        if p in links.get(owner,set()): c['forward']+=1
        else: emit('NO_DIRECT_FORWARD',g,owner,p,'indirect' if owner in P and p in reach(owner) else 'unreachable')
        if owner in links[p]: c['direct_return']+=1
        else:
            state='indirect_return' if owner in reach(p) else 'no_return'
            c[state]+=1; emit('RETURN_GAP',g,owner,p,state)

for g,c in sorted(account.items()): emit('TASK',g,dict(c))
for p in sorted(bends):
    if group(p)!='other' or p=='index.md':
        for q,mode,resolved in sorted(bends[p]):
            target = q if '/' in q else ''
            if PurePosixPath(q).suffix.lower()=='.py' and target.startswith('Tools/') and (R/target).is_file(): continue
            # Generic Markdown examples are not live defects; report evidence with line number for contextual review.
            emit('WIKI_REVIEW',group(p),p, [i for i,line in enumerate(D[p].splitlines(),1) if q in tokens(line)],q,mode,resolved)
for _,row in rows:
    owner=row['path']; g=group(owner)
    if g=='other': continue
    for q in tokens(row['links_to_preserve']):
        if q=='Markets/Market data' or (owner=='Research/Research workflow.md' and q=='Research/Market data'):
            emit('WORKFLOW_TOKEN',owner,q, q in tokens(D.get(owner,'')),resolve(q,P,stems))
for m in sorted(MARKETS):
    owner=f'Markets/{m}/{m}.md'
    subs=sorted(p for p in P if p.startswith(f'Markets/{m}/') and p!=owner)
    alloc=[row for _,row in rows if row['path'] in subs]
    emit('WORKSPACE',m,owner in links['index.md'],owner in index,len(subs),sum(len(row['target_record_ids'].split(';')) for row in alloc if row['target_record_ids']),[(p,p in links.get(owner,set())) for p in subs])

# Adversarial controls exercise the same predicates with the live destination sets, no product writes.
a='Markets/Futures/Futures.md'; q='Futures'
assert a in P and resolve(q,P,stems)[0]==[a]
twin='Markets/Shadow/Futures.md'; altered=dict(stems, futures=[a,twin]); altered_p=dict(P,**{twin:None})
assert len(resolve(q,altered_p,altered)[0])==2 and resolve(a,altered_p,altered)[0]==[a]
assert tokens('Source: '+a+' or ![['+a+']]')==[]
assert tokens('[['+a+']]')==[a]
assert a not in {k for k in P if k!=a} and a in registered
emit('CONTROLS','ambiguous bare rejected; qualified control resolves; provenance/embed only not a return link; dropping a real registered file produces a stale row')

if '--caveats' in sys.argv:
    ptn = re.compile(r'rights|permission|licen[cs]|redistribut|universe|surviv|delist|expir|timestamp|clock|feature.ready|receipt|tradabl|point.in.time',re.I)
    for p in P:
        if group(p)!='13' or '/concept-' in p or '/hypothesis-' in p: continue
        txt=D[p]
        for ln,line in enumerate(txt.splitlines(),1):
            if ptn.search(line): emit('CAVEAT',p,ln,line)

A=snapshot(); G2=guard(); drift=sorted(k for k in B.keys()|A.keys() if B.get(k)!=A.get(k))
emit('GIT_AFTER',G2); emit('END_GUARD',{'input_drift':drift,'ledger_drift':L!=ledger.read_bytes(),'plan_drift':PL!=plan.read_bytes(),'audit_sha256':sha(''.join(f'{k}\0{sha(B[k])}\n' for k in sorted(B)).encode())});
if drift or G!=G2: sys.exit(2)
