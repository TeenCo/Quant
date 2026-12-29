import sys, runpy, hashlib
from pathlib import Path
n=runpy.run_path(str(Path(__file__).with_name('st_01a26117-source-nav.py')))
R=n['R']; mode, label=sys.argv[1:]; docs=n['snapshot'](); I=R/n['I']; inventory=I.read_bytes(); g=n['guard'](); assert g[1:]==[n['sha'](b'')]*2
rows={r['path']:r for r in n['csv'].DictReader(inventory.decode('utf-8-sig').splitlines())}
owners={'davis':'Davis Fuenzalida Taylor 2019','fisman':'Fisman Hamao Wang 2014','harvey':'Harvey Liu Zhu 2016','moreira':'Moreira Muir 2017','diebold':'Diebold Mariano 1995','bacry':'Bacry Mastromatteo Muzy 2015'}
rev=n['revision']; direct=n['direct']; sha=n['sha']; matches=n['REF']; paths=lambda o:[f'Records/Sources/{r}.md' for r in rows[o]['target_record_ids'].split(';')]
independent=lambda b:b'sha256:'+hashlib.sha256(n['REV'].sub(b'',b, count=1).replace(b'\r\n',b'\n').replace(b'\n\n',b'\n',1)).hexdigest().encode()
for key in (owners if label=='all' else [label]):
 owner=f'Sources/{owners[key]}.md'; chain=paths(owner); assert len(chain)==4
 new={}; ids={Path(p).stem.encode() for p in chain}
 for p in chain:
  orig=docs[p]; b=orig; stored=n['REV'].search(orig)[1]; rid=Path(p).stem.encode(); missing=not direct(b,owner,docs)
  assert direct(docs[owner],p,docs)
  if missing: b+=n['addition'](b,owner)
  for target,old in matches.findall(b):
   assert target in new,(p,target)
   if old!=new[target]: b=b.replace(target+b'@'+old,target+b'@'+new[target])
  new[rid]=rev(b); b=b.replace(b'revision_id: "'+stored+b'"',b'revision_id: "'+new[rid]+b'"',1)
  print(key,p,'missing=',missing,'old=',stored.decode(),'new=',new[rid].decode(),'pre/post=',sha(orig),sha(b))
  for f,raw in (docs|{n['I']:inventory}).items():
   for target,old in matches.findall(raw):
    if target==rid:
     assert f in chain,(f,p)
     print(' inbound',f,old.decode(),'->',new[rid].decode())
  if mode=='draft' and b!=orig: print(b.decode())
  if mode=='verify':
   assert b==orig and direct(orig,owner,docs),p
   assert not direct(b'![[Sources/'+owners[key].encode()+b']]',owner,docs)
   assert not direct(owner.encode(),owner,docs) and not direct(b'[[Missing/'+owners[key].encode()+b']]',owner,docs)
   record,errors=n['parse_record'](R/p,R); assert record and not errors,errors
   for target,exact in matches.findall(orig):
    stale=b'sha256:'+b'0'*64
    assert exact==new[target] and stale!=new[target]
 if key=='bacry':
  i=docs['index.md']; print('Bacry index old/new',i.count(n['OLD_LINK']),i.count(n['NEW_LINK']))
  if mode=='verify':
   assert n['OLD_LINK'] not in i and i.count(n['NEW_LINK'])==1 and direct(i,owner,docs)
   shadow=docs|{'Other/'+Path(owner).name:b''}; assert len(n['resolve'](Path(owner).stem,shadow))==2 and direct(i,owner,shadow)
 assert all((R/p).read_bytes()==docs[p] for p in chain+[owner,'index.md'])
 print('CHAIN',key,mode,'completed')
assert I.read_bytes()==inventory and n['guard']()==g
print('inventory',sha(inventory),'git',g)
