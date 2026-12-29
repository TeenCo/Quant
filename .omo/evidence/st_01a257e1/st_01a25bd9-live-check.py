from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

E = Path(__file__).resolve().parent
W = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
R = W / 'Research'
P = E / 'markets-remediation.apply_patch'
EXPECTED_SHA = 'a2dc2fd1bdfbdfcb9f26e7455efdd73ec8f59473b5a7230a5187b54a82b76b89'
sha = lambda b: hashlib.sha256(b).hexdigest()
rev = re.compile(r'^revision_id: "(sha256:[a-f0-9]{64})"$', re.M)
link = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]')

def git(*args):
    return subprocess.check_output(['git','--no-optional-locks','-C',str(W),*args])

def normalized(raw):
    return raw.decode('utf-8').replace('\r\n','\n')

def payload():
    raw = P.read_bytes()
    assert sha(raw) == EXPECTED_SHA, ('stale payload hash', sha(raw))
    print('PAYLOAD SHA256', sha(raw))
    body = raw.decode('utf-8')
    assert body.startswith('*** Begin Patch\n') and body.endswith('\n*** End Patch\n')
    sections = re.split(r'^\*\*\* Update File: (.+)\n', body.removesuffix('*** End Patch\n'), flags=re.M)
    assert sections[0] == '*** Begin Patch\n'
    paths = dict(zip(sections[1::2], sections[2::2], strict=True))
    assert len(paths) == 15 and len(sections) == 31
    assert sum(p.startswith('Research/Markets/') for p in paths) == 7
    assert sum(p.startswith('Research/Records/Markets/') for p in paths) == 8
    for p in paths:
        assert '..' not in Path(p).parts and p.endswith('.md')
        assert (W / p).is_file() and (W / p).resolve().relative_to(W.resolve()).as_posix().casefold() == p.casefold()
    return paths

def apply_in_memory(text, section):
    assert text.endswith('\n'), 'missing final newline'
    lines = text[:-1].split('\n')
    cursor = 0
    assert section.startswith('@@\n')
    for hunk in section[3:].split('\n@@\n'):
        chunks = hunk.rstrip('\n').split('\n')
        assert all(s and s[0] in ' +-' for s in chunks)
        old = [s[1:] for s in chunks if s[0] != '+']
        new = [s[1:] for s in chunks if s[0] != '-']
        matches = [i for i in range(cursor, len(lines) - len(old) + 1) if lines[i:i+len(old)] == old]
        assert len(matches) == 1, ('absent or ambiguous preimage', old[:1], matches)
        i = matches[0]
        lines[i:i+len(old)] = new
        cursor = i + len(new)
    return '\n'.join(lines) + '\n'

def targets(text):
    return set(link.findall(text))

def main(mode):
    paths = payload()
    before, after, routes = {}, {}, []
    head = git('rev-parse','HEAD').decode().strip()
    print('HEAD', head)
    assert git('diff','--cached','--name-only','--',*paths) == b'', 'staged changes in scope'
    for p, section in paths.items():
        live = (W / p).read_bytes()
        base = git('show',f'{head}:{p}')
        old = normalized(base)
        if mode == 'pre':
            assert normalized(live) == old, ('stale live preimage, differs from HEAD',p)
        new = apply_in_memory(old, section)
        assert new != old
        before[p], after[p] = old, new
        for target in sorted(targets(new) - targets(old)):
            dest = R / (target + '.md')
            assert dest.is_file() and target + '.md' == dest.relative_to(R).as_posix()
            routes.append((p,target,dest))
        if mode in ('pre','post'):
            if mode == 'post':
                assert normalized(live) == new, ('live postimage differs from payload',p)
            print(mode.upper(), p, 'bytes', len(live), 'sha256', sha(live), 'normalized-postimage-sha256', sha(new.encode('utf-8')))
    assert len(routes) == 14
    if mode == 'post':
        sys.path.insert(0,str(R / 'Tools'))
        from llm_research_record_format import parse_record, revision_for
        records = {}
        for p, new in after.items():
            if p.startswith('Research/Records/'):
                r, diagnostics = parse_record(W / p,R)
                assert r and not diagnostics and r.revision_id == rev.search(new)[1] == revision_for(new), (p,diagnostics)
                records[r.record_id] = (p,r)
                print('NATIVE PARSE',p,r.revision_id)
        assert len(records) == 8
        pins, reasons = 0, 0
        for rid,(p,r) in records.items():
            if rid.startswith('hypothesis-'):
                newpin, = [v for v in r.values['relations'] if v.startswith('uses|')]
                oldpin, = re.findall(r'uses\|method-[^@]+@sha256:[a-f0-9]{64}', before[p])
                methodid, digest = newpin.removeprefix('uses|').split('@')
                mp, mr = records[methodid]
                assert digest == mr.revision_id and oldpin == f'uses|{methodid}@{rev.search(before[mp])[1]}' and oldpin != newpin
                assert newpin in after[p] and oldpin not in after[p]
                pins += 1
                print('EXACT REPIN',p,oldpin,'->',newpin)
            elif p.startswith(('Research/Records/Markets/Fixed Income/','Research/Records/Markets/Options/')):
                reason, = [v for v in r.values['unknowns'] if v.startswith('implementation_locator|')]
                assert r.values['implementation_locator'] == 'not_applicable' and reason.startswith('implementation_locator|not_applicable|') and 'unknowns: []\n' in before[p]
                reasons += 1
                print('SENTINEL REASON',p,reason)
        assert (pins,reasons) == (4,3)
    if mode in ('pre','post'):
        for p,target,dest in routes:
            raw = normalized((W/p).read_bytes())
            present = target in targets(raw)
            assert present == (mode == 'post')
            print('ROUTE', 'RESOLVES' if present else 'ABSENT', p,'->',dest.relative_to(W).as_posix())
        print('SCOPED', mode, 'OK: 15 paths; 14 routes; no staged changes in scope')
    elif mode in paths:
        print(after[mode],end='')
    else:
        raise ValueError(mode)

main(sys.argv[1])
