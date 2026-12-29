"""Read-only route, native hash and inventory audit; can emit proposed replacements."""
import csv, hashlib, json, re, sys
from collections import Counter, defaultdict
from graphlib import TopologicalSorter
from pathlib import Path
E = Path(__file__).resolve().parent
R = Path.cwd()/'Research'
assert R.parent.name == 'llm-research-library-remediation'
sys.path.insert(0, str(R/'Tools'))
from llm_research_record_format import parse_record, revision_for
from validate_llm_research_library import eligible_markdown
mode = sys.argv[1]
prior = (E.parent/'st_01a257e1/reconciliation.txt').read_text(encoding='utf-8')
reported, old_registered = {}, set()
for line in prior.splitlines():
    if m := re.match(r'source line \d+: (Sources/.*\.md) \[',line): owner = m[1]
    if m := re.match(r'\s+(Records/\S+\.md) \S+ present/(registered|no_row) forward=\S+ return=(\S+)',line):
        if m[2]=='registered': old_registered.add(m[1])
        if m[3]=='missing' and m[1].startswith('Records/Sources/'): reported[m[1]]=owner
assert len(reported)==43
inv=R/'Data/LLM research library inventory.csv'
with inv.open(encoding='utf8',newline='') as f: rows=list(csv.DictReader(f,strict=True))
reg={r['path']:r for r in rows}
assert len(reg)==len(rows)
print('INVENTORY',hashlib.sha256(inv.read_bytes()).hexdigest(),len(reg),dict(Counter(r['migration_status'] for r in rows)))
texts={p.relative_to(R).as_posix():p.read_bytes().decode('utf-8-sig') for p in eligible_markdown(R)}
names,stems=defaultdict(list),defaultdict(list)
for p in texts:
    names[Path(p).stem.casefold()].append(p); stems[Path(p).stem].append(p)
def route(text,dest):
    for raw in re.findall(r'(?<!!)\[\[([^]\r\n]+)\]\]',text):
        link=raw.split('|',1)[0].split('#',1)[0].strip().removesuffix('.md')
        if link==dest.removesuffix('.md'): return 'exact'
        if '/' not in link and names[link.casefold()]==[dest]: return 'unique-short'
    return 'missing'
assert route('Provenance: Sources/Athey Imbens 2017.md','Sources/Athey Imbens 2017.md')=='missing'
assert route('![[Sources/Athey Imbens 2017]]','Sources/Athey Imbens 2017.md')=='missing'
assert route('[[Sources/Athey Imbens 2017]]','Sources/Athey Imbens 2017.md')=='exact'
print('ROUTE CONTROLS: plain provenance and embed rejected, exact wiki link accepted')
counts, missing, owners = Counter(),{},{}
for i,row in enumerate(rows,2):
    owner=row['path']
    if not owner.startswith('Sources/'): continue
    ids=row['target_record_ids'].split(';') if row['target_record_ids'] else []
    print('OWNER',i,owner,row['disposition'],row['migration_status'],len(ids))
    for rid in ids:
        p,=stems[rid]; assert p not in owners
        rec,err=parse_record(R/p,R); assert not err and rec.values['record_id']==rid,(p,err)
        f,b=route(texts[owner],p),route(texts[p],owner)
        counts['forward',f]+=1; counts['return',b]+=1; owners[p]=owner
        if b=='missing': missing[p]=owner
        print('ROUTE',p,'<->',owner,f,b,'registered' if p in reg else 'no_row')
assert len(owners)==78 and not counts['forward','missing']
assert missing==(reported if mode!='after' else {})
print('TOTAL ROUTES',dict(counts))
print('EXACT HISTORICAL LOSS SET MATCH', len(missing), missing==reported)
print('ALLOCATION REGISTRATION',sum(p in reg for p in owners),'of',len(owners),'newly registered since historical audit:',sum(p in reg and p not in old_registered for p in owners))
for p in sorted(owners.keys()-old_registered):
    print('HISTORICAL SOURCE GAP DISPOSITION',p,'REGISTERED '+reg[p]['migration_status'] if p in reg else 'MISSING', 'links_to_preserve='+reg[p]['links_to_preserve'] if p in reg else '')
report=json.loads((E/('strict-after.json' if mode=='after' else 'strict-before.json')).read_text(encoding='utf8'))
gaps={d['message'].split("'",2)[1] for d in report['diagnostics'] if d['message'].startswith('missing inventory row for ')}
assert {p for p in gaps if p.startswith('Records/Sources/')}=={p for p in owners if p not in reg}
print('NATIVE',report['valid'],len(report['records']),len(report['diagnostics']),dict(Counter(d['field'] for d in report['diagnostics'])))
for d in report['diagnostics']: print('DIAGNOSTIC',d)
if mode=='after': sys.exit()
records={p:t for p,t in texts.items() if t.startswith('---') and re.search(r'^record_id: ',t.split('---',2)[1],re.M)}
by_id={Path(p).stem:p for p in records}
owned={p for p in records if p.startswith(('Records/Sources/','Sources/'))}
pinpat=re.compile(r'([a-z_]+-[0-9a-f-]{36})@(sha256:[0-9a-f]{64})')
revpat=re.compile(r'(?m)^revision_id: "(sha256:[0-9a-f]{64})"(?=\r?$)')
def refs(t):
    return {(rid,rev) for line in t.split('---',2)[1].splitlines() if line.startswith(('relations: ','reviewed_revisions: ')) for rid,rev in pinpat.findall(line)}
order=TopologicalSorter({p:{by_id[rid] for rid,v in refs(records[p]) if by_id.get(rid) in owned} for p in owned})
changes, rendered={},{}
for p in order.static_order():
    a,f,b=records[p].split('---',2)
    def repin(m):
        return pinpat.sub(lambda n:f'{n[1]}@{changes[n[1],n[2]]}' if (n[1],n[2]) in changes else n[0],m[0])
    t='---'.join((a,re.sub(r'(?m)^(relations|reviewed_revisions): [^\n]*',repin,f),b))
    if p in reported:
        nl='\r\n' if '\r\n' in t else '\n'
        t+=nl*max(0,2-(t.count(nl)-t.rstrip('\r\n').count(nl)))+f'Source note: [[{reported[p].removesuffix(".md")}]]'+nl
    if t==records[p]: continue
    prev=revpat.search(t)[1]; rev=revision_for(t)
    assert rev and revision_for(records[p])==prev
    changes[Path(p).stem,prev]=rev
    rendered[p]=revpat.sub(f'revision_id: "{rev}"',t,count=1)
for (rid,prev),rev in sorted(changes.items()): print('REVISION',by_id[rid],prev,'->',rev,'backlink' if by_id[rid] in reported else 'repin only')
for p in sorted(records.keys()-owned):
    for pin in sorted(refs(records[p]) & changes.keys()):
        print('OUT-OF-SCOPE REPIN',p,'@'.join(pin),'->',f'{pin[0]}@{changes[pin]}')
print('RENDERED FILES',len(rendered))
if mode=='render':
    for p in sorted(rendered):
        if sys.argv[2].casefold() in reported.get(p,'').casefold(): print('BEGIN',p,'\n'+rendered[p]+'END',sep=' ')
