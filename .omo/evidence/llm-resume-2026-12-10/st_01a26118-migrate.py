from pathlib import Path
import contextlib, io, re, runpy, sys
p=Path(__file__).with_name('st_01a26118-render.py')
mode=sys.argv[1]; assert mode in ('preview','apply')
sys.argv=[str(p)]
d=runpy.run_path(str(p)); R=d['R']; assert R.parent.name=='llm-research-library-remediation'
revision_for=d['revision_for']; q=d['q']; rows=d['rows']
changes={}; originals={}
for i,(stem,*_) in enumerate(d['DATA']):
    owner='Markets/'+stem+'.md'; op=R/owner; original=op.read_bytes(); originals[op]=original
    nl=b'\r\n' if b'\r\n' in original else b'\n'; assert b'## Typed library records' not in original
    routes=['','## Typed library records','','The records separate definitions, written diagnostics and unexecuted hypotheses. The original remains the full reference.','']
    for j,rid in enumerate(rows[owner]['target_record_ids'].split(';')):
        sys.argv=[str(p),str(i),str(j)]; out=io.StringIO()
        with contextlib.redirect_stdout(out): runpy.run_path(str(p))
        s=out.getvalue(); assert revision_for(s) and 'record_id: '+q(rid) in s
        rp=R/'Records/Markets'/f'{rid}.md'; assert not list((R/'Records').rglob(f'{rid}.md')),rid
        changes[rp]=s.encode(); title=re.search(r'^title: "(.*)"$',s,re.M)[1]; routes.append(f'- [[Records/Markets/{rid}|{title}]]')
    changes[op]=original.rstrip(b'\r\n')+nl+nl.join(line.encode() for line in routes)+nl
# Overview explicitly requires closures/mergers. Preserve the caveat where prospective ETF samples are frozen.
updates={
'method-49f54ea7-91ea-4dd6-8f9b-77bf5482a6d4':('steps','Freeze fund from a dated eligible universe, including funds that later closed or merged where applicable; retain the selected share class through exit and log missing/excluded days.'),
'hypothesis-deae0d05-1359-4144-b50b-57d77a6690f4':('universe','Select from dated eligible funds without conditioning on present survival. Retain the selected history through closure or merger where applicable, logging unavailable sessions and the exit.'),
'method-4e970319-f289-4ddf-91aa-d652e97f8d0e':('steps','Select from the dated eligible fund universe rather than current listings; keep any closure or merger boundary and log missing or unusable NAV days instead of silently dropping them.'),
'hypothesis-35876689-ac4f-4b5f-b3e8-87232f0f8705':('universe','Use dated eligible funds, not current survivors; follow the selected share class through any closure or merger and report missing and excluded sessions.'),
'method-1027ac7c-c7d2-407c-b456-d3e3b8ec1fac':('steps','Retain the permissioned source chain, excluded-quote ledger and surface-fit residuals; keep clock and calendar vintage with each fit. Report calibration error on the untouched event sample.'),
}
existing={p.stem:p for p in (R/'Records/Markets').rglob('*.md')}
pin_updates={}
for rid,(field,add) in updates.items():
    rp=existing[rid]; raw=rp.read_bytes(); originals[rp]=raw; s=raw.decode().replace('\r\n','\n'); old=revision_for(s); assert old and f'revision_id: "{old}"' in s
    for a,b in pin_updates.items(): s=s.replace(a,b)
    pattern=rf'^{field}: (.*)$'; v=d['json'].loads(re.search(pattern,s,re.M)[1]); v=v+[add] if isinstance(v,list) else v+' '+add
    s,n=re.subn(pattern,lambda _:field+': '+q(v),s,flags=re.M); assert n==1
    new=revision_for(s); assert new!=old
    s=s.replace(f'revision_id: "{old}"',f'revision_id: "{new}"'); pin_updates[rid+'@'+old]=rid+'@'+new
    changes[rp]=(s.replace('\n','\r\n') if b'\r\n' in raw else s).encode()
for rp in (R/'Records').rglob('*.md'):
    raw=rp.read_bytes()
    if rp in changes:
        assert not any(pin.encode() in changes[rp] for pin in pin_updates),rp
        continue
    if not any(pin.encode() in raw for pin in pin_updates): continue
    assert rp.is_relative_to(R/'Records/Markets'),rp
    originals[rp]=raw; s=raw.decode().replace('\r\n','\n'); old=revision_for(s); assert old
    for a,b in pin_updates.items(): s=s.replace(a,b)
    new=revision_for(s); assert old!=new
    s=s.replace(f'revision_id: "{old}"',f'revision_id: "{new}"'); changes[rp]=(s.replace('\n','\r\n') if b'\r\n' in raw else s).encode()
    assert not any((rp.stem+'@'+old).encode() in x.read_bytes() for x in (R/'Records').rglob('*.md'))
import hashlib
for p,b in changes.items():
    assert p.suffix=='.md' and (p.is_relative_to(R/'Markets') or p.is_relative_to(R/'Records/Markets'))
    print(mode, 'update' if p in originals else 'create',p.relative_to(R).as_posix(),hashlib.sha256(b).hexdigest())
if mode=='apply':
    assert all(p.read_bytes()==b for p,b in originals.items())
    assert all(not p.exists() for p in changes.keys()-originals.keys())
    for p,b in changes.items(): p.write_bytes(b)
