import hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path

E = Path(__file__).parent
sha = lambda b: hashlib.sha256(b).hexdigest()
receipt = json.loads((E/'st_01a2622a-retry/h1-cli.json').read_text(encoding='utf8'))
base = {s['path_at_capture']: s['content'] for m in receipt['H1-archive-seed']['manifests'].values() for s in m['snapshots']}
revision = re.compile(r'^revision_id: "(sha256:[0-9a-f]{64})"\n', re.M)
ids = {p:re.search(r'^record_id: "([^"]+)"',t,re.M)[1] for p,t in base.items()}
original = {p:revision.search(t)[1] for p,t in base.items()}
inputs = base.copy()
inputs['hypothesis.md'], n = re.subn(r'^falsifier: .*\n','', inputs['hypothesis.md'],flags=re.M)
assert n == 1 and 'research_stage: "validated_edge"' in inputs['hypothesis.md']
current = original.copy()
for _ in range(len(base)):
    fixture = {}
    for p,t in inputs.items():
        for q in original:
            t = t.replace(ids[q]+'@'+original[q], ids[q]+'@'+current[q])
        digest = 'sha256:'+sha(revision.sub('',t,count=1).encode())
        fixture[p] = revision.sub(lambda m:m[0].replace(m[1],digest),t,count=1)
    updated = {p:revision.search(t)[1] for p,t in fixture.items()}
    if updated == current: break
    current = updated
else: raise AssertionError('pins did not stabilize')
for t in fixture.values():
    for q in original:
        if original[q] != current[q]: assert ids[q]+'@'+original[q] not in t

def git(*args):
    return subprocess.check_output(['git','--no-optional-locks',*args],stderr=subprocess.PIPE)

def state():
    index = Path(git('rev-parse','--git-path','index').decode().strip())
    return {'head':git('rev-parse','HEAD').decode().strip(),'index':sha(index.read_bytes()),'status':sha(git('status','--porcelain=v1','-z')),'diff':sha(git('diff','--no-ext-diff','--binary','HEAD'))}

result = {'before':state()}
with tempfile.TemporaryDirectory(prefix='t10-') as tmp:
    scratch = Path(tmp)
    root = scratch/'incomplete'
    root.mkdir()
    for p,t in fixture.items(): (root/p).write_bytes(t.encode())
    report = scratch/'incomplete.json'
    argv=[sys.executable,'-B','-X','utf8','Research/Tools/validate_llm_research_library.py','--root',str(root),'--report',str(report)]
    print(argv,flush=True)
    run = subprocess.run(argv,capture_output=True,encoding='utf8',timeout=30)
    exact = report.read_bytes().decode('utf8')
    data = json.loads(exact)
    result.update(argv=argv,exit=run.returncode,stdout=run.stdout,stderr=run.stderr,reportExact=exact,change='Remove only falsifier, then recalculate exact pins and self revisions',old=original,new=current,fixtureSha256={p:sha(t.encode()) for p,t in fixture.items()})
    print(run.returncode,data['valid'],[(d['field'],d['message']) for d in data['diagnostics']],flush=True)
result.update(after=state(),scratch=str(scratch),scratchRemoved=not scratch.exists())
(E/'st_01a26606-incomplete-replay.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
assert result['before']==result['after'] and result['scratchRemoved']
assert run.returncode==1 and not data['valid']
assert any(d['field']=='falsifier' and 'required' in d['message'] for d in data['diagnostics'])
assert any(d['field']=='research_stage' and 'validated_edge' in d['message'] for d in data['diagnostics'])
assert all(d['field'] in {'falsifier','research_stage'} for d in data['diagnostics'])
