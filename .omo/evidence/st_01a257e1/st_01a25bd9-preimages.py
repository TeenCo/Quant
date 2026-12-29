from pathlib import Path
import hashlib
import re
import sys

E = Path(__file__).resolve().parent
W = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
R = W / 'Research'
raw = (E / 'markets-remediation.apply_patch').read_bytes()
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(raw) == 'a2dc2fd1bdfbdfcb9f26e7455efdd73ec8f59473b5a7230a5187b54a82b76b89'
print('PAYLOAD', sha(raw), flush=True)
text = raw.decode('utf-8')
assert text.endswith('*** End Patch\n')
s = re.split(r'^\*\*\* Update File: (.+)\n', text.removesuffix('*** End Patch\n'), flags=re.M)
assert s[0] == '*** Begin Patch\n' and len(s) == 31 and len(set(s[1::2])) == 15
sys.path.insert(0,str(R / 'Tools'))
from llm_research_record_format import revision_for
rev = re.compile(r'^revision_id: "(sha256:[a-f0-9]{64})"$', re.M)
links = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]')
mode = sys.argv[1]
assert mode in ('pre','post','show')
selected = set(sys.argv[2:])
routes = []
for p, section in zip(s[1::2],s[2::2],strict=True):
    assert p.startswith(('Research/Markets/', 'Research/Records/Markets/')) and p.endswith('.md')
    f = W / p
    assert f.resolve().relative_to(W.resolve()).as_posix().casefold() == p.casefold()
    live = f.read_bytes()
    normalized = live.decode('utf-8').replace('\r\n','\n')
    assert normalized.endswith('\n') and '\r' not in normalized, ('stale or malformed newline',p)
    lines = normalized[:-1].split('\n')
    cursor = 0
    assert section.startswith('@@\n')
    for hunk in section[3:].split('\n@@\n'):
        chunks = hunk.rstrip('\n').split('\n')
        assert all(row and row[0] in ' +-' for row in chunks)
        old = [row[1:] for row in chunks if row[0] != '+']
        new = [row[1:] for row in chunks if row[0] != '-']
        src, dst = (new, old) if mode == 'post' else (old,new)
        matches = [i for i in range(cursor,len(lines)-len(src)+1) if lines[i:i+len(src)] == src]
        assert len(matches) == 1, ('stale/ambiguous preimage or postimage',p,src,matches)
        i = matches[0]
        lines[i:i+len(src)] = dst
        cursor = i + len(dst)
    other = '\n'.join(lines) + '\n'
    pre,post = (other,normalized) if mode == 'post' else (normalized,other)
    if p.startswith('Research/Records/'):
        assert rev.search(pre)[1] == revision_for(pre) and rev.search(post)[1] == revision_for(post), ('stale record content hash',p)
    newlinks = sorted(set(links.findall(post))-set(links.findall(pre)))
    for target in newlinks:
        dest = R/(target+'.md')
        assert dest.is_file(), (p,target)
        routes.append((p,target))
    print('PATH', p, 'live bytes',len(live),'CRLF',live.count(b'\r\n'),'sha256',sha(live),'pre norm sha256',sha(pre.encode()),'post norm sha256',sha(post.encode()),flush=True)
    if mode == 'show' and p in selected:
        print('CONTENT',p,'\n'+post+'END CONTENT',flush=True)
    if mode == 'post' and p.startswith('Research/Records/'):
        from llm_research_record_format import parse_record
        record, diagnostics = parse_record(f,R)
        assert record and not diagnostics, (p,diagnostics)
        if record.record_type == 'hypothesis':
            pin, = [r for r in record.values['relations'] if r.startswith('uses|')]
            oldpin, = re.findall(r'uses\|method-[^@]+@sha256:[a-f0-9]{64}',pre)
            rid,digest = pin.removeprefix('uses|').split('@')
            method, issues = parse_record(f.with_name(rid+'.md'),R)
            assert method and not issues and method.revision_id == digest and oldpin != pin and oldpin not in post
            print('EXACT REPIN',p,oldpin,'->',pin)
        elif 'unknowns: []\n' in pre:
            reason, = [r for r in record.values['unknowns'] if r.startswith('implementation_locator|')]
            assert record.values['implementation_locator'] == 'not_applicable' and reason.startswith('implementation_locator|not_applicable|')
            print('SENTINEL',p,reason)
assert len(routes) == 14
for p,target in routes:
    print('ROUTE',mode,p,'->',target+'.md')
print('COMPLETE',mode,'15 files, 14 routes')
