"""Byte-preserving recovery of the live, guarded postimages; no CSV changes."""
import runpy, sys, re
from pathlib import Path
n=runpy.run_path(str(Path(__file__).with_name('st_01a26117-source-nav.py')))
R=n['R']; sha=n['sha']; rev=n['revision']; label,=sys.argv[1:]; g=n['guard']()
sets={
 'harvey':('Harvey Liu Zhu 2016',['source-dd790fac-6a8a-4d5d-9bdd-134a68e2c5fc','source_revision-46053518-f1c7-43cc-9157-5ac55c68d5a3','claim-49ec75af-a965-48f8-b735-664b583981b2','evidence_assessment-d6e776ec-61df-44a1-9e5e-09a8fbd22f69'],['e81d5ed427b11848fbfffc9f690ddae4bd9c9a83f4b1f96ab3bf94ee37311397','1dd7fefd7924a92d923e40b97d29e31ee7981c3e8d76645b2a8f5c12aff98cfc','00b0eaff6414339b454d4d3075ce50f78eff744a64aa41c546d95ef77342b435','f99817acb70e14d628a4e4add8f31c74aad774ca7a593deb9c15de4683c666bb']),
 'moreira':('Moreira Muir 2017',['source-c360f52e-c026-4934-89e6-43f1eda19459','source_revision-7802a17c-3cdb-433f-a7b5-33ed59864c7c','claim-f6f7673a-c3cd-4d85-887c-8e570c79e2a2','evidence_assessment-0e8daead-e685-45ae-b9dc-b3938b9768bd'],['132eb817e15fd0b7da947384bfdde0d92dc22e2e159ed745498d5d677c53900e','14ace49a45ce9a39b1572fa667b79d2ace4c49b63d48a8de2e228cf1a7442308','d75ad6e3d738113de30c4d801ff170b81956225b8db11f893fc7d8e3d91effb5','56a1d250a676493e8f746d4d6da676554c503536cd33c5d1c9418f81399dea18'])}
if label=='bacry':
 p=R/'index.md'; old=p.read_bytes(); a=n['OLD_LINK']; b=n['NEW_LINK']; assert old.count(a)==1 and b not in old and (R/n['BACRY']).is_file()
 new=old.replace(a,b,1); assert p.read_bytes()==old; p.write_bytes(new); assert p.read_bytes().replace(b,a,1)==old
 print('Bacry target only',sha(old),sha(new))
else:
 owner, ids, hashes=sets[label]; current={}; edits=[]
 for rid,h in zip(ids,hashes,strict=True):
  p=R/'Records'/'Sources'/f'{rid}.md'; b=p.read_bytes(); assert sha(b)==h,p
  lines=b.splitlines(keepends=True); delta=[]; count=0
  for line in lines:
   if line.startswith(b'relations: '):
    replacement=n['REF'].sub(lambda m:m[1]+b'@'+current[m[1]],line)
    count=sum(current[t]!=v for t,v in n['REF'].findall(line)); delta.append(replacement)
   else: delta.append(line)
  new=b''.join(delta); link=label=='harvey' and rid==ids[-1]
  if link: new+=n['addition'](new,f'Sources/{owner}.md')
  current[rid.encode()]=rev(new); selfline=n['REV'].search(new); new=new[:selfline.start(1)]+current[rid.encode()]+new[selfline.end(1):]
  assert b.split(b'\n---',1)[1] == new.split(b'\n---',1)[1][:(len(b.split(b'\n---',1)[1]))]
  if new!=b: edits.append((p,b,new,count,link))
 assert len(edits)==(1 if label=='harvey' else 4)
 assert all(p.read_bytes()==b for p,b,*_ in edits)
 for p,b,new,count,link in edits:
  p.write_bytes(new); assert p.read_bytes()==new
  print(p.name,sha(b),sha(new),'pins',count,'backlink',link)
assert n['guard']()==g
