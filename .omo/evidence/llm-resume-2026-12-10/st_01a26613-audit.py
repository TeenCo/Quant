from pathlib import Path
import collections, csv, hashlib, json, os, subprocess, sys, tempfile

E = Path(__file__).resolve().parent
W = E.parents[2].parent / 'quant-wt' / 'llm-research-library-remediation'
R = W / 'Research'
G = R / '_generated/llm_research_library'
H = 'hypothesis-f054b03c-5f70-45ac-b4b7-527c7d835dbc'
fail = []
def check(label, ok):
    print(label, 'PASS' if ok else 'FAIL')
    if not ok: fail.append(label)
def run(*args, expected=0):
    p = subprocess.run(args,cwd=W,env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'},capture_output=True,text=True,encoding='utf-8',errors='replace')
    print('ARGV', args, 'EXIT', p.returncode)
    if p.stdout: print(p.stdout.strip())
    if p.stderr: print(p.stderr.strip())
    if p.returncode != expected: fail.append(str(args))
    return p.stdout

def load(p): return json.loads(p.read_bytes())
def pin(x): return x['record_id']+'@'+x['revision_id']
def sha(x): return hashlib.sha256(x).hexdigest()
with tempfile.TemporaryDirectory() as t:
    T=Path(t)
    py=(sys.executable,'-B','-X','utf8')
    run(*py,'Research/Tools/validate_llm_research_library.py','--root','Research','--strict','--report',str(T/'strict.json'))
    fresh=load(T/'strict.json'); settled=load(E/'dec11-capture-strict.json')
    def strict(j): return j['valid'] and not j['diagnostics'] and j['safety_scope']=='global' and not j['requested_paths']
    print('strict records/types',len(fresh['records']),collections.Counter(r['record_type'] for r in fresh['records']))
    check('fresh and settled strict full report equality',strict(fresh) and strict(settled) and fresh==settled)
    refs={pin(x):x['path'] for x in settled['records']}
    b=(*py,'Research/Tools/build_llm_research_index.py','--root','Research','--out',str(T))
    run(*b);run(*b,'--record-id',H)
    for rel, left, right in [('index.json',E/'dec11-build-a', E/'dec11-build-b'),(str(next((T/'packets').glob('*.json')).relative_to(T)), E/'dec11-packet-a',E/'dec11-packet-b')]:
        blob=(G/rel).read_bytes(); j=json.loads(blob); ss={pin(x):x for x in j['snapshots']}
        print(rel, 'file-sha256',sha(blob), 'payload-id',j['packet_id'],'snapshots',len(ss),'roots',j['roots'],'caveats',len(j['caveats']),'relations',collections.Counter((x['relation'],x['status']) for x in j['references']))
        print('exclusions:',*j['exclusions'],sep='\n')
        if j['roots']:
            print('packet pins:',*sorted(ss),sep='\n');print('packet caveats:',*j['caveats'],sep='\n')
        check(rel+' canonical/fresh/A/B bytes',all((d/rel).read_bytes()==blob for d in (T,left,right)))
        check(rel+' every snapshot matches settled pin, path, live text, self digest and access',all(k in refs and refs[k]==x['path_at_capture'] and (R/refs[k]).read_text(encoding='utf-8-sig')==x['content'] and 'sha256:'+sha(''.join(l for l in x['content'].splitlines(keepends=True) if not l.startswith('revision_id: ')).encode())==x['revision_id'] and x['access_at_capture'] in ('shareable','local_only') for k,x in ss.items()) and len(ss)==len(j['snapshots']))
        check(rel+' resolved references and roots have exact included pins',all(x['from'] in ss and (x['to'] in ss)==(x['status']=='resolved') for x in j['references']) and all(k in ss for k in j['roots']))
        if not j['roots']:
            omitted=set(refs)-set(ss); print('omitted',len(omitted));check('every omitted pin explicitly excluded', all(any(e.endswith(k) for e in j['exclusions']) for k in omitted))
        else: check('requested hypothesis exact root',len(j['roots'])==1 and j['roots'][0].startswith(H+'@'))
    run(*b,'--record-id',H,'--revision','sha256:'+'0'*64,expected=1)
    run(*b,'--record-id','hypothesis-00000000-0000-4000-8000-000000000001',expected=1)
    with (R/'Data/LLM research library inventory.csv').open(encoding='utf-8-sig',newline='') as f:
        d=csv.DictReader(f); rows=list(d); print('CSV headers',d.fieldnames)
        status=d.fieldnames[-1]; print('CSV totals',len(rows),collections.Counter(x[status] for x in rows));print('open rows',[(x[d.fieldnames[0]],x[status]) for x in rows if x[status] in ('pending','blocked')])
    check('empty staged Research diff',not run('git','diff','--cached','--name-only'))
    run('git','rev-parse','HEAD','refs/heads/main')
print('Failures:', fail)
sys.exit(bool(fail))
