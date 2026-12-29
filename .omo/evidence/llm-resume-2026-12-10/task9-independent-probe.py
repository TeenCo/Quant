from pathlib import Path
from collections import defaultdict, Counter
import csv, re, subprocess, sys, json

R = Path('Research')
F = ('Mathematics', 'Economics', 'Econometrics', 'Machine Learning')
D = Path(__file__).resolve().parent
P = ['Machine Learning/Machine learning.md', 'Mathematics/Probability.md', 'Machine Learning/Unsupervised learning and regimes.md', 'Econometrics/Volatility models.md', 'Mathematics/Statistics.md', 'Mathematics/Calculus and optimization.md', 'Econometrics/Causal inference.md', 'Machine Learning/Reinforcement learning.md']
Q = re.compile(r'\[\[([^\]\n]+)\]\]')
for i,p in enumerate(P):
    text=(R/p).read_text(encoding='utf-8-sig')
    if i<4:
        old=subprocess.check_output(['git','show','HEAD:Research/'+p]).decode('utf-8-sig')
        old_links=Q.findall(old)
        assert Q.findall(text)[:len(old_links)]==old_links
        matches=[(n,l) for n,l in enumerate(text.splitlines(),1) if 'unverified lead (not a finding)' in l.lower()]
        assert len(matches)==(2 if i==3 else 1)
        for n,l in matches:
            claim=l.split(':** ',1)[1]
            assert claim in old or (i==2 and claim.removesuffix('.')+', which uses future information.' in old)
            print(p,n,l)
        print('preserved original wikilinks',len(old_links))
    else:
        n=[3,40,22,30][i-4]
        print(p,n,text.splitlines()[n-1])

names={p.relative_to(R).as_posix() for p in R.rglob('*.md') if not any(x.startswith('.') for x in p.relative_to(R).parts)}
bybase=defaultdict(set)
for p in names: bybase[Path(p).stem.casefold()].add(p)
def edges(text):
    for raw in Q.findall(text):
        target=re.split(r'[|#]',raw,1)[0].strip().removesuffix('.md')
        hits=({target+'.md'} & names) if '/' in target else bybase[target.casefold()]
        if len(hits)==1: yield next(iter(hits))
def get(p): return (R/p).read_text(encoding='utf-8-sig')
A={p for p in names if p.split('/')[0] in F}
T={p for p in names if any(p.startswith('Records/'+f+'/') for f in F)}
seen=set(); queue=['index.md']
while queue:
    p=queue.pop()
    if p not in seen:
        seen.add(p); queue.extend(set(edges(get(p)))-seen)
assert A|T <= seen
byid={Path(p).stem:p for p in T}
with (R/'Data/LLM research library inventory.csv').open(encoding='utf-8-sig',newline='') as fd:
    pairs=[(r['path'],byid[k]) for r in csv.DictReader(fd) if r['path'] in A for k in r['target_record_ids'].split(';') if k]
assert (len(A),len(T),len(pairs))==(39,58,58)
assert {t for _,t in pairs}==T
for a,t in pairs: assert t in set(edges(get(a))) and a in set(edges(get(t))), (a,t)
print('NAVIGATION',len(A),len(T),len(pairs))
a,t=sorted(pairs)[0]
mut=Q.sub(lambda m: m[0] if a not in set(edges(m[0])) else a,get(t))
assert a not in set(edges(mut)) and t in set(edges(get(a)))
print('RETURN CONTROL',t,'->',a)
for scope in ('authored','typed','combined'):
    dirs=['Research/'+f for f in F] if scope!='typed' else []
    if scope!='authored': dirs.extend('Research/Records/'+f for f in F)
    out=D/f'task9-independent-{scope}.json'
    args=[sys.executable,'-B','-X','utf8','Research/Tools/validate_llm_research_library.py','--root','Research','--paths',*dirs,'--strict','--report',str(out)]
    print('CLI',json.dumps(args),flush=True)
    p=subprocess.run(args,capture_output=True,text=True,encoding='utf-8')
    if not out.exists(): print('EXIT',p.returncode,p.stdout,p.stderr); continue
    data=json.loads(out.read_bytes())
    paths={r['path'] for r in data['records']}
    diagnostics=data['diagnostics']
    print('RESULT',scope,p.returncode,data['valid'],len(data['records']),len(paths), 'exact chosen set:',paths==T,'diagnostics:',len(diagnostics),Counter(x.get('code') for x in diagnostics),flush=True)
