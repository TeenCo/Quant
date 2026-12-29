"""Read-only output of exact proposed replacements; never writes files."""
import hashlib, json, re, sys
from pathlib import Path
from graphlib import TopologicalSorter
E=Path(__file__).resolve().parent
R=Path.cwd()/'Research'
sys.path.insert(0,str(R/'Tools'))
from llm_research_record_format import revision_for
from validate_llm_research_library import eligible_markdown
base={r['path']:r['revision_id'] for r in json.loads((E/'strict-before.json').read_text(encoding='utf8'))['records']}
route={}
for line in (E.parent/'st_01a257e1/reconciliation.txt').read_text(encoding='utf8').splitlines():
    if m:=re.match(r'source line \d+: (Sources/.*)\.md \[',line): owner=m[1]
    if m:=re.match(r'\s+(Records/Sources/\S+\.md).*return=missing ',line): route[m[1]]=owner
assert len(route)==43
revpat=re.compile(r'(?m)^revision_id: "(sha256:[0-9a-f]{64})"(?=\r?$)')
pinpat=re.compile(r'([a-z_]+-[0-9a-f-]{36})@(sha256:[0-9a-f]{64})')
paths={p.relative_to(R).as_posix():p for p in eligible_markdown(R)}
records={p:paths[p].read_bytes().decode('utf8') for p in base}
byid={Path(p).stem:p for p in records}
links={p:f'Source note: [[{v}]]' for p,v in route.items()}
def ref_fields(t): return re.findall(r'(?m)^(?:relations|reviewed_revisions): [^\n]*',t.split('---',2)[1])
def pins(t): return {x for line in ref_fields(t) for x in pinpat.findall(line)}
plan=TopologicalSorter({p:{byid[r] for r,v in pins(t) if r in byid} for p,t in records.items()})
changes={}; proposed={}
for p in plan.static_order():
    if not p.startswith(('Records/Sources/','Sources/')): continue
    t=records[p]; a,f,b=t.split('---',2)
    def repin(m): return pinpat.sub(lambda n:f'{n[1]}@{changes[n[1],n[2]]}' if (n[1],n[2]) in changes else n[0],m[0])
    u='---'.join((a,re.sub(r'(?m)^(relations|reviewed_revisions): [^\n]*',repin,f),b))
    if p in links and links[p] not in b.splitlines():
        nl='\r\n' if '\r\n' in u else '\n'
        u+=nl*max(0,2-(u.count(nl)-u.rstrip('\r\n').count(nl)))+links[p]+nl
    h=revision_for(u)
    assert revision_for(t)==revpat.search(t)[1],p
    if h!=base[p]: changes[Path(p).stem,base[p]]=h
    if u!=t: proposed[p]=revpat.sub(f'revision_id: "{h}"',u,count=1)
if sys.argv[1]=='summary':
    for p,t in sorted(proposed.items()): print('PENDING',p,route.get(p),len(t),revpat.search(t)[1])
    for p,t in sorted(records.items()):
        if not p.startswith(('Records/Sources/','Sources/')):
            for pin in sorted(pins(t)&changes.keys()): print('EXTERNAL PIN',p,'@'.join(pin),'->',f'{pin[0]}@{changes[pin]}')
    print('CHANGES',len(changes),'PENDING',len(proposed))
else:
    for p in sorted(proposed):
        if sys.argv[1].casefold() in route.get(p,'').casefold(): print(f'FILE {p}\n{proposed[p]}END FILE')
