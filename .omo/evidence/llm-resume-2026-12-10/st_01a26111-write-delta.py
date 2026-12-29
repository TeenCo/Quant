from pathlib import Path
from difflib import SequenceMatcher
import sys
p = Path(__file__).with_name('st_01a26111-check.py')
source = p.read_text(encoding='utf-8').split('assert {p: digest(before[p]) for p in OWN}')[0]
g = {'__file__': str(p)}
sys.argv.append('post')
exec(compile(source, str(p), 'exec'), g)
raw, prior = g['disk'][g['M']], g['prior'][g['M']]
for tag, i, j, k, l in SequenceMatcher(None, prior.splitlines(keepends=True), raw.splitlines(keepends=True), autojunk=False).get_opcodes():
    if tag != 'equal':
        a, b = [v.splitlines(keepends=True)[m:n] for v, m, n in [(prior,i,j),(raw,k,l)]]
        print(tag, i,j,k,l)
        for x,y in zip(a,b):
            import re
            aw,bw = [re.findall(rb'\s+|\S+', v) for v in (x,y)]
            print([(t,b''.join(aw[q:r]),b''.join(bw[s:u])) for t,q,r,s,u in SequenceMatcher(None,aw,bw,autojunk=False).get_opcodes() if t != 'equal'])
        print('extra',repr(b[len(a):]),repr(a[len(b):]))
print('ends',repr(prior[-10:]),repr(raw[-10:]))
for ending in (b'\n', b'\n\n', b'\n\n\n', b''):
    data = raw.rstrip(b'\n') + ending
    print('ending', repr(ending), 'revision', g['rev'](data), 'raw',g['digest'](data))
