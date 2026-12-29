import runpy,csv,subprocess,sys,json
from pathlib import Path
E=Path(__file__).resolve().parent
n=runpy.run_path(str(E/'st_01a26117-source-nav.py'))
R=n['R']; docs=n['snapshot'](); inv=(R/n['I']).read_bytes(); guard=n['guard']()
rows={r['path']:r for r in csv.DictReader(inv.decode('utf-8-sig').splitlines())}
byid={Path(p).stem:p for p in rows if p.startswith('Records/')}
selected=set(); allocations=0; pending=0
for p,r in rows.items():
 if not p.startswith('Sources/'): continue
 ids=r['target_record_ids'].split(';') if r['target_record_ids'] else []
 ispending=r['migration_status']=='pending'; pending+=ispending
 if ispending: print('PENDING',p,r['disposition'],len(ids))
 for rid in ids:
  q=byid[rid]; assert q in docs
  assert n['direct'](docs[p],q,docs) and n['direct'](docs[q],p,docs),(p,q)
  rec,errors=n['parse_record'](R/q,R); assert rec and not errors and rec.values['record_id']==rid and rec.values['revision_id'].encode()==n['revision'](docs[q]),q
  selected.add(q); allocations+=1
  if ispending and rec.values['record_type'] in ('source_revision','evidence_assessment'): print('SCOPE',rec.values['review_depth'],rec.values.get('evidence_grade'),rec.values.get('assessment_relation'),rec.values['scope'])
assert allocations==78 and pending==15
link=docs['index.md']; owner=n['BACRY']; shadow=docs|{'Other/'+Path(owner).name:b''}
assert n['NEW_LINK'] in link and n['OLD_LINK'] not in link and n['direct'](link,owner,shadow)
for fake in (b'![['+owner.removesuffix('.md').encode()+b']]', owner.encode(), b'[[Missing/'+Path(owner).stem.encode()+b']]', b'[['+Path(owner).stem.encode()+b']]'):
 assert not n['direct'](fake,owner,shadow),fake
print('STATIC 78/78 present registered forward direct-return self-revision; Bacry embed, prose, wrong path and ambiguous basename controls rejected',flush=True)
report=E/'st_01a26607-sources-strict.json'
cmd=[sys.executable,'-B','-X','utf8','Research/Tools/validate_llm_research_library.py','--root','Research','--strict','--paths',*('Research/'+p for p in sorted(selected)),'--report',str(report)]
rc=subprocess.call(cmd); result=json.loads(report.read_text(encoding='utf8'))
print('STRICT',rc,len(result['records']),result['safety_scope'],result['diagnostics'])
assert rc==0 and set(selected)=={r['path'] for r in result['records']} and not result['diagnostics']
assert n['guard']()==guard and (R/n['I']).read_bytes()==inv
