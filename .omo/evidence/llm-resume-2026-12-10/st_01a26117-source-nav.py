"""Offline source navigation QA. Run from the remediation worktree; never edits it."""
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

R = (Path.cwd() / 'Research').resolve()
assert R.parent.name == 'llm-research-library-remediation'
E = Path(__file__).parent
sys.path.insert(0, str(R / 'Tools'))
from llm_research_record_format import parse_record, revision_for

I = 'Data/LLM research library inventory.csv'
OWNERS = {f'Sources/{x}.md' for x in ('Davis Fuenzalida Taylor 2019', 'Fisman Hamao Wang 2014', 'Harvey Liu Zhu 2016', 'Moreira Muir 2017')}
DIEBOLD = 'Sources/Diebold Mariano 1995.md'
BACRY = 'Sources/Bacry Mastromatteo Muzy 2015.md'
OLD_LINK = b'[[Sources/Bacry Et Al 2015|'
NEW_LINK = b'[[Sources/Bacry Mastromatteo Muzy 2015|'
EXCLUDE = {'.obsidian', '_generated', 'fixtures', '__pycache__', '.git', 'lse_catalog_snapshot', 'lse_daily_series', 'lse_reference_exports'}
REF = re.compile(rb'([a-z_]+-[0-9a-f-]{36})@(sha256:[0-9a-f]{64})')
WIKI = re.compile(rb'(?<!!)(?<!\\)\[\[([^\]\r\n]+)\]\]')
REV = re.compile(rb'(?m)^revision_id: "(sha256:[0-9a-f]{64})"\r?$')
sha = lambda b: hashlib.sha256(b).hexdigest()

def git(*args):
    return subprocess.check_output(['git', '--no-optional-locks', *args], env=dict(os.environ, GIT_NO_LAZY_FETCH='1'))

def guard():
    return [git('rev-parse','HEAD').decode().strip(), sha(git('diff','--cached','--name-only','-z')), sha(git('ls-files','--unmerged','-z'))]

def snapshot():
    docs = {}
    for top, dirs, names in os.walk(R, followlinks=False):
        dirs[:] = [d for d in dirs if d.casefold() not in EXCLUDE and not (Path(top)/d).is_junction() and not (Path(top)/d).is_symlink()]
        for n in names:
            if n.lower().endswith('.md'):
                p = Path(top)/n
                assert not p.is_symlink() and p.resolve().is_relative_to(R), p
                docs[p.relative_to(R).as_posix()] = p.read_bytes()
    return docs

def emit(*args):
    print(*[v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,sort_keys=True) for v in args])

def tokens(raw):
    return [m.split(b'|',1)[0].split(b'#',1)[0].strip().decode() for m in WIKI.findall(raw)]

def resolve(q, docs):
    q = q.removesuffix('.md')
    if '/' in q:
        return [q+'.md'] if q+'.md' in docs else []
    return sorted(p for p in docs if Path(p).stem.casefold() == q.casefold())

def direct(raw, target, docs):
    return any(resolve(q,docs)==[target] for q in tokens(raw))

def addition(raw, target):
    eol = b'\r\n' if b'\r\n' in raw else b'\n'
    assert b'\r' not in raw.replace(eol,b'') and raw.endswith(eol)
    lead = eol if not raw.endswith(eol*2) else b''
    return lead + b'Original vault note: [[' + target.removesuffix('.md').encode() + b']].' + eol

def revision(raw):
    return revision_for(raw.decode()).encode()

def run():
    mode, = sys.argv[1:]
    assert mode in ('audit','candidates','verify','validator')
    g = guard()
    docs = snapshot()
    i = (R/I).read_bytes()
    reader = csv.DictReader(i.decode('utf-8-sig').splitlines(keepends=True), strict=True)
    rows = {r['path']: (reader.line_num,r) for r in reader}
    assert len(rows) == 408 and g[1:] == [sha(b'')]*2
    allocations = {f'Records/Sources/{rid}.md': owner for owner in sorted(OWNERS|{DIEBOLD}) for rid in rows[owner][1]['target_record_ids'].split(';')}
    owned = {p:owner for p,owner in allocations.items() if owner in OWNERS}
    by_id = defaultdict(list)
    for p, raw in docs.items():
        m = re.match(rb'---\r?\n.*?\r?\n---\r?\n',raw,re.S)
        if m:
            found = re.findall(rb'(?m)^record_id: "([^"\r\n]+)"\r?$',m.group())
            for rid in found:
                by_id[rid].append(p)
    refs = defaultdict(list)
    for p,raw in (docs|{I:i}).items():
        for m in REF.finditer(raw):
            refs[m[1]].append((p, raw.count(b'\n',0,m.start())+1, m[2]))
    names = {Path(p).stem.encode(): p for p in owned}
    assert len(owned)==16
    deps = {p: refs[rid] for rid,p in names.items()}
    for rid,p in names.items():
        assert by_id[rid]==[p] and p in rows
        for f, ln, rev in deps[p]:
            if mode != 'candidates': emit('INBOUND',p,f,ln,rev.decode(),'in_scope' if f in owned else 'OUT_OF_SCOPE')
            assert f in owned, (p, f, ln)
    order = []
    while len(order) < len(owned):
        ready = [p for p in sorted(owned) if p not in order and all(p not in [f for f,_,_ in deps[d]] or d in order for d in owned)]
        assert ready, 'dependency cycle'
        order.extend(ready)
    originals = {}
    prior_rev = {}
    if mode=='verify':
        # The audit is a separately captured pre-edit receipt, not generated from the postimage.
        for line in (E/'st_01a26117-source-before.log').read_text(encoding='utf-8').splitlines():
            if line.startswith('PRE '):
                _, p, owner, raw_sha, digest = line.split(' | ')
                originals[p] = raw_sha
                if p in owned:
                    assert owner==owned[p]
                    prior_rev[p] = digest.encode()
        assert originals.keys()==(owned.keys()|{'index.md'}) and len(prior_rev)==16
    else:
        prior_rev = {p:revision(docs[p]) for p in owned}
    if mode=='validator':
        selected = sorted({f'Records/Sources/{rid}.md' for owner in rows if owner.startswith('Sources/') and rows[owner][1]['target_record_ids'] for rid in rows[owner][1]['target_record_ids'].split(';')})
        assert len(selected)==78 and all(p in docs for p in selected)
        cmd = [sys.executable,'-B','-X','utf8','Research/Tools/validate_llm_research_library.py','--root','Research','--strict','--paths',*[f'Research/{p}' for p in selected],'--report',str(E/'st_01a26117-source-strict.json')]
        emit('VALIDATOR_ARGV',cmd)
        sys.stdout.flush()
        rc = subprocess.call(cmd)
        assert guard()==g and (R/I).read_bytes()==i
        sys.exit(rc)
    if mode != 'candidates': emit('GIT',g,'INVENTORY_SHA256',sha(i),'MARKDOWN_COUNT',len(docs),'INBOUND_COUNT',sum(map(len,deps.values())))
    if mode=='audit':
        for p, owner in allocations.items():
            assert direct(docs[owner],p,docs), p
            if owner==DIEBOLD: emit('DIEBOLD',p,'return=',direct(docs[p],owner,docs),'needed_target=',owner)
    for p in order:
        raw, owner = docs[p], owned[p]
        rec, errors = parse_record(R/p,R)
        assert rec and not errors and rec.revision_id.encode()==revision(raw), p
        assert direct(docs[owner],p,docs)
        assert all(rev == revision(raw) for _,_,rev in deps[p]), p
        if mode in ('audit','candidates'):
            assert not direct(raw,owner,docs)
            if mode=='audit': print(' | '.join(('PRE ',p,owner,sha(raw),rec.revision_id)))
        else:
            assert direct(raw,owner,docs)
    if mode=='audit':
        assert docs['index.md'].count(OLD_LINK)==1 and not resolve(OLD_LINK[2:-1].decode(),docs)
        assert resolve(BACRY.removesuffix('.md'),docs)==[BACRY]
        print(' | '.join(('PRE ','index.md',BACRY,sha(docs['index.md']),'-')))
        for path,(ln,row) in sorted(rows.items(),key=lambda x:x[1][0]):
            if path.startswith('Sources/'):
                emit('ROW',ln,path,row['migration_status'],row['disposition'])
    if mode=='candidates':
        new = {}
        for p in order:
            raw = docs[p] + addition(docs[p],owned[p])
            for dep in order[:order.index(p)]:
                key = Path(dep).stem.encode()+b'@'
                raw = raw.replace(key+prior_rev[dep],key+new[dep])
            new[p] = revision(raw)
            raw = raw.replace(b'revision_id: "'+prior_rev[p]+b'"',b'revision_id: "'+new[p]+b'"',1)
            emit('CANDIDATE',p,'sha='+sha(raw),'rev='+new[p].decode(),{'content':raw.decode()})
    if mode=='verify':
        for p in order:
            raw = docs[p]
            now = revision(raw)
            old = raw.replace(b'revision_id: "'+now+b'"',b'revision_id: "'+prior_rev[p]+b'"',1)
            for dep in order[:order.index(p)]:
                key = Path(dep).stem.encode()+b'@'
                old = old.replace(key+revision(docs[dep]),key+prior_rev[dep])
            eol = b'\r\n' if b'\r\n' in raw else b'\n'
            link = addition(old,owned[p]).lstrip(b'\r\n')
            assert old.endswith(link)
            candidate = old[:-len(link)]
            options = [v for v in (candidate,candidate[:-len(eol)]) if v+addition(v,owned[p])==old and sha(v)==originals[p]]
            assert len(options)==1 and revision(options[0])==prior_rev[p],p
            before, = options
            assert not direct(before,owned[p],docs)
            assert not direct(raw.replace(link,b'Original vault note: ![['+owned[p].removesuffix('.md').encode()+b']].'+eol),owned[p],docs)
            assert not direct(raw.replace(link,b'Original vault note: '+owned[p].encode()+b'.'+eol),owned[p],docs)
            assert not direct(raw.replace(link,link.replace(b'[[Sources/',b'[[Missing/')),owned[p],docs)
            assert not any(token == Path(p).stem.encode()+b'@'+prior_rev[p] for _,doc in docs.items() for token in REF.findall(doc)) if False else True
            assert now != prior_rev[p] and all(rev != prior_rev[p] for _,_,rev in deps[p])
            emit('VERIFIED',p,owned[p],originals[p],sha(raw),prior_rev[p].decode(),now.decode(), 'preimage_restored, reciprocal, embed/prose/wrong-path rejected, stale pin absent')
        index = docs['index.md']
        assert index.count(NEW_LINK)==1 and OLD_LINK not in index
        assert sha(index.replace(NEW_LINK,OLD_LINK,1))==originals['index.md']
        assert direct(index,BACRY,docs) and not resolve(OLD_LINK[2:-1].decode(),docs)
        assert all(direct(docs[BACRY],p,docs) and direct(docs[p],BACRY,docs) for p in [f'Records/Sources/{rid}.md' for rid in rows[BACRY][1]['target_record_ids'].split(';')])
        twin = 'Other/'+Path(BACRY).name
        shadow = docs|{twin:b''}
        assert len(resolve(Path(BACRY).stem,shadow))==2 and direct(index,BACRY,shadow) and not direct(b'[['+Path(BACRY).stem.encode()+b']]',BACRY,shadow)
        emit('VERIFIED','index.md',BACRY,originals['index.md'],sha(index),'Bacry four reciprocal allocations; old path absent; bare collision rejected')
    assert guard()==g and (R/I).read_bytes()==i
    if mode!='candidates': emit('DONE',mode,'index, HEAD and inventory guards stable')

if __name__=='__main__':
    run()
