"""Check actual post-edit routes and exact authored pins, not a proposed render."""
import csv, hashlib, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
E=Path(__file__).resolve().parent
R=Path.cwd()/'Research'
sys.path.insert(0,str(R/'Tools'))
from validate_llm_research_library import eligible_markdown
from llm_research_record_format import parse_record, revision_for
P={p.relative_to(R).as_posix():p for p in eligible_markdown(R)}
N=defaultdict(list); S=defaultdict(list)
for rel,p in P.items(): N[p.stem.casefold()].append(rel); S[p.stem].append(rel)
def text(p): return P[p].read_text(encoding='utf-8-sig')
def link(t,d):
    exact=d.removesuffix('.md')
    for token in re.findall(r'(?<!!)\[\[([^]\n]+)\]\]',t):
        q=token.split('|')[0].split('#')[0].strip().removesuffix('.md')
        if q==exact: return 'exact'
        if '/' not in q and N[q.casefold()]==[d]: return 'short'
    return 'missing'
assert link('Source: Sources/Athey Imbens 2017.md','Sources/Athey Imbens 2017.md')=='missing'
assert link('![[Sources/Athey Imbens 2017]]','Sources/Athey Imbens 2017.md')=='missing'
assert link('[[Sources/Athey Imbens 2017]]','Sources/Athey Imbens 2017.md')=='exact'
print('CONTROLS provenance-only missing, embed-only missing, full path wiki link exact')
base,post=[json.loads((E/f'strict-{k}.json').read_text(encoding='utf-8')) for k in ('before','after')]
b={x['path']:x for x in base['records']}; a={x['path']:x for x in post['records']}
changed={p:(b[p]['revision_id'],a[p]['revision_id']) for p in b.keys()&a.keys() if b[p]['revision_id']!=a[p]['revision_id']}
prior={}; historical_gaps=set()
for ln in (E.parent/'st_01a257e1/reconciliation.txt').read_text(encoding='utf-8').splitlines():
    if m:=re.match(r'source line \d+: (Sources/.*\.md) \[',ln): owner=m[1]
    if m:=re.match(r'\s+(Records/Sources/\S+\.md) \S+ present/(registered|no_row) forward=\S+ return=(\S+)',ln):
        if m[2]=='no_row': historical_gaps.add(m[1])
        if m[3]=='missing': prior[m[1]]=owner
assert len(prior)==43 and len(historical_gaps)==53
inv=R/'Data/LLM research library inventory.csv'
with inv.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f,strict=True))
registered={row['path']:row for row in rows}
print('INVENTORY',len(registered),dict(Counter(row['migration_status'] for row in rows)),hashlib.sha256(inv.read_bytes()).hexdigest())
counts=Counter(); owners=Counter(); allocation={}
for row in rows:
    owner=row['path']
    if not owner.startswith('Sources/'): continue
    owners[row['disposition'],row['migration_status']]+=1
    print('OWNER',owner,row['disposition'],row['migration_status'])
    for rid in filter(None,row['target_record_ids'].split(';')):
        p,=S[rid]; allocation[p]=owner
        f,r=link(text(owner),p),link(text(p),owner)
        counts['forward',f]+=1; counts['return',r]+=1
        counts['registered' if p in registered else 'unregistered']+=1
        print('ROUTE',p,owner,f,r)
print('SOURCE TOTALS',dict(counts),'OWNERS',dict(owners))
assert all(allocation[p]==owner for p,owner in prior.items())
for p in sorted(historical_gaps):
    print('HISTORICAL GAP',p,registered[p]['migration_status'] if p in registered else 'unregistered',registered.get(p,{}).get('links_to_preserve'))
for tag, report in [('before',base),('after',post)]:
    print('STRICT',tag,report['valid'],len(report['records']),len(report['diagnostics']),dict(Counter(i['field'] for i in report['diagnostics'])))
    for d in report['diagnostics']: print('STRICT DIAGNOSTIC',tag,d)
for p,(old,new) in sorted(changed.items()):
    print('LIVE REVISION CHANGE',p,old,new)
# Strip only the inserted link and reverse known pins and own ID; reproduce native original hash.
map_back={(a[p]['record_id'],v):(u) for p,(u,v) in changed.items()}
pin=re.compile(r'([a-z_]+-[a-f0-9-]{36})@(sha256:[a-f0-9]{64})')
external=[]
for p in sorted(P):
    t=text(p)
    if not t.startswith('---') or not re.search(r'(?m)^record_id: ',t.split('---',2)[1]): continue
    front=t.split('---',2)[1]
    refs=[ref for line in front.splitlines() if line.startswith(('relations: ','reviewed_revisions: ')) for ref in pin.findall(line)]
    external.extend((p,r,v) for r,v in refs if not p.startswith(('Records/Sources/','Sources/')) and (r,v) in {(r,old) for q,(old,new) in changed.items() for r in [a[q]['record_id']]})
    if p not in changed or p not in prior: continue
    old,new=changed[p]; fn,attrs,body=t.split('---',2)
    suffix=f'Source note: [[{prior[p].removesuffix(".md")}]]\n'; assert body.endswith(suffix),p
    body=body.removesuffix(suffix)
    def reverse(m):
        return pin.sub(lambda n:f'{n[1]}@{map_back[n[1],n[2]]}' if (n[1],n[2]) in map_back else n[0],m[0])
    attrs=re.sub(r'(?m)^(relations|reviewed_revisions): [^\n]*',reverse,attrs)
    restores=[revision_for('---'.join((fn,attrs,body[:-n] if n else body))) for n in range(3) if not n or body.endswith('\n'*n)]
    assert old in restores,p
    rec,err=parse_record(P[p],R); assert not err and rec.revision_id==new,p
    print('CONTENT AND HASH PRESERVED',p)
print('LIVE OUT-OF-SCOPE STALE EXACT PINS',external)
remaining={p for p,o in prior.items() if link(text(p),o)=='missing'}
print('REPAIR TOTAL',43-len(remaining),'REMAINING',len(remaining))
for p in sorted(remaining): print('UNREPAIRED',p,prior[p])
if remaining: sys.exit(1)
