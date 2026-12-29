import hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path

E = Path(__file__).parent
sha = lambda b: hashlib.sha256(b).hexdigest()
receipt = json.loads((E/'st_01a2622a-retry/h1-cli.json').read_text(encoding='utf8'))
base = {s['path_at_capture']: s['content'] for m in receipt['H1-archive-seed']['manifests'].values() for s in m['snapshots']}
assert len(base) == 13
rev = re.compile(r'^revision_id: "(sha256:[0-9a-f]{64})"\n', re.M)
id_re = re.compile(r'^record_id: "([^"]+)"', re.M)
def computed(t):
    return 'sha256:'+sha(rev.sub('',t,count=1).encode())
assert all(computed(t)==rev.search(t)[1] for t in base.values())
assert 'research_stage: "validated_edge"' in base['hypothesis.md']

def git(*args):
    return subprocess.check_output(['git','--no-optional-locks',*args])
def state():
    index = Path(git('rev-parse','--git-path','index').decode().strip())
    return {'head':git('rev-parse','HEAD').decode().strip(),'index':sha(index.read_bytes()),'status':sha(git('status','--porcelain=v1','-z')),'diff':sha(git('diff','--no-ext-diff','--binary','HEAD'))}

result = {'before':state(),'cases':{}}
with tempfile.TemporaryDirectory(prefix='t10-') as tmp:
    scratch = Path(tmp)
    for case in ('positive','incomplete','missing-source-revision','absent-approval'):
        fixture = base.copy()
        if case == 'incomplete':
            fixture['hypothesis.md'], n = re.subn(r'^falsifier: .*\n','',fixture['hypothesis.md'],flags=re.M)
            assert n == 1
            for _ in range(len(base)):
                corrections = {id_re.search(t)[1]+'@'+rev.search(t)[1]:computed(t) for t in fixture.values() if rev.search(t)[1] != computed(t)}
                if not corrections: break
                for p,t in fixture.items():
                    for old,new in corrections.items():
                        t=t.replace(old,old.split('@')[0]+'@'+new)
                    fixture[p]=rev.sub(lambda m: m[0].replace(m[1],computed(t)),t,count=1)
            else: raise AssertionError('pins did not stabilize')
        if case == 'missing-source-revision': del fixture['source_revision.md']
        if case == 'absent-approval': del fixture['approval.md']
        root = scratch/case
        root.mkdir()
        for p,t in fixture.items(): (root/p).write_bytes(t.encode())
        report = scratch/(case+'.json')
        argv=[sys.executable,'-B','-X','utf8','Research/Tools/validate_llm_research_library.py','--root',str(root),'--report',str(report)]
        print(case, argv, flush=True)
        run=subprocess.run(argv,capture_output=True,encoding='utf8',timeout=30)
        exact=report.read_bytes().decode('utf8') if report.exists() else None
        result['cases'][case]={'argv':argv,'exit':run.returncode,'stdout':run.stdout,'stderr':run.stderr,'reportExact':exact,'removed':sorted(base.keys()-fixture.keys()),'changed':sorted(p for p in fixture if fixture[p]!=base[p]),'fixtureSha256':{p:sha(t.encode()) for p,t in fixture.items()}}
        data=json.loads(exact)
        print(run.returncode,data['valid'],[(d['field'],d['message']) for d in data['diagnostics']],flush=True)
result.update(after=state(),scratch=str(scratch),scratchRemoved=not scratch.exists())
(E/'st_01a26606-isolated-results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
assert result['before']==result['after'] and result['scratchRemoved']
