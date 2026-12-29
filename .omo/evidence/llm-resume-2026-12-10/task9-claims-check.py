import collections, re, subprocess, sys
from pathlib import Path

root = Path('Research')
folders = {'Mathematics', 'Economics', 'Econometrics', 'Machine Learning'}
changes = {
 'Machine Learning/Machine learning.md': [(' Financial datasets often', '\n\n**Unverified lead (not a finding):** Financial datasets often')],
 'Mathematics/Probability.md': [(' Real financial returns often', '\n\n**Unverified lead (not a finding):** Real financial returns often')],
 'Machine Learning/Unsupervised learning and regimes.md': [('Historical cluster labels are often assigned using full-sample centroids, which uses future information.', '**Unverified lead (not a finding):** Historical cluster labels are often assigned using full-sample centroids.\n\nAssigning labels using full-sample centroids uses future information.')],
 'Econometrics/Volatility models.md': [('Volatility is time-varying and clusters: large moves tend to occur near other large moves. ', '**Unverified lead (not a finding):** Volatility is time-varying and clusters: large moves tend to occur near other large moves.\n\n'), ('**Execution costs:** spread/impact', '**Execution costs — unverified lead (not a finding):** spread/impact')],
}
files = {p.relative_to(root).as_posix(): p.read_text(encoding='utf-8-sig') for p in root.rglob('*.md') if not any(x.startswith('.') for x in p.relative_to(root).parts)}
pattern = re.compile(r'\[\[([^]\n]+)\]\]')
for name, replacements in changes.items():
    before = subprocess.check_output(['git', 'show', 'HEAD:Research/'+name]).decode('utf-8-sig').replace('\r\n','\n')
    expected = before
    for a,b in replacements:
        assert expected.count(a)==1, (name,a)
        expected = expected.replace(a,b)
    actual = files[name]
    assert actual == expected or (actual.startswith(expected.rstrip()+'\n\n') and '## Typed record migration' in actual[len(expected.rstrip()):]), name
    assert pattern.findall(actual)[:len(pattern.findall(before))] == pattern.findall(before), name
    print('PRESERVED', name, len(pattern.findall(before)), 'original links; expected claim annotation only (apart from inherited migration additions)')

stems = collections.defaultdict(list)
for p in files: stems[Path(p).stem.casefold()].append(p)
def links(s):
    out = set()
    for raw in pattern.findall(s):
        t = re.split(r'[|#]',raw,1)[0].strip().removesuffix('.md')
        opts = ([t+'.md'] if t+'.md' in files else []) if '/' in t else stems[t.casefold()]
        if len(opts)==1: out.add(opts[0])
    return out
G = {p: links(s) for p,s in files.items()}
orig = {p for p in files if p.split('/')[0] in folders}
typed = {p for p in files if any(p.startswith('Records/'+f+'/') for f in folders)}
seen, todo = set(), ['index.md']
while todo:
    p = todo.pop()
    if p not in seen: seen.add(p); todo.extend(G[p]-seen)
assert orig|typed <= seen, (orig|typed)-seen
pairs = {(p,t) for p in orig for t in G[p]&typed}
assert (len(orig),len(typed),len(pairs)) == (39,58,58)
assert {t for _,t in pairs} == typed and all(p in G[t] for p,t in pairs)
print('NAVIGATION',len(orig),'overviews and',len(typed),'typed notes reachable;',len(pairs),'bidirectional routes')
p,t = next((p,t) for p,t in sorted(pairs) if '[['+p[:-3] in files[t])
mutated = pattern.sub(lambda m: m[0] if p not in links(m[0]) else p, files[t])
assert p in G[t] and p not in links(mutated) and t in G[p]
print('NEGATIVE CONTROL missing return detected:', t, '->', p)
report = Path(__file__).resolve().with_name('task9-claims-validation.json')
args = [sys.executable, '-B', '-X', 'utf8', 'Research/Tools/validate_llm_research_library.py', '--root', 'Research', '--paths', 'Research/Mathematics', 'Research/Economics', 'Research/Econometrics', 'Research/Machine Learning', '--strict', '--report', str(report)]
p = subprocess.run(args,capture_output=True,text=True,encoding='utf-8')
print('VALIDATOR',args,'exit',p.returncode,'report exists:',report.exists()); print(p.stdout+p.stderr)
