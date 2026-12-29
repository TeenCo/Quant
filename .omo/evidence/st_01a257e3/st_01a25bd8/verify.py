import hashlib
import json
import re
import subprocess
import sys
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

repo = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation').resolve()
root = repo / 'Research'
evidence = Path(__file__).resolve().parent
sys.path.insert(0, str(root / 'Tools'))
from llm_research_record_format import revision_for
from validate_llm_research_library import scan, eligible_markdown

index = 'index.md'
card = 'Data/Data dictionary and provenance card.md'
concept = 'Records/Engineering/concept-2f493933-1078-42d7-963e-4741d51770bc.md'
method = 'Records/Engineering/method-03263739-58e7-42eb-add6-83af3543779b.md'
dataset = 'Records/Tools/dataset-1c0e462a-ce4e-405d-9e8f-37f1572cb14d.md'
assert sys.argv[1] in ('before', 'after')
pre = sys.argv[1] == 'before'
sha = lambda b: hashlib.sha256(b).hexdigest()

payload = (evidence.parent / 't10-t11-narrow.apply_patch').read_bytes()
parsed = payload.decode().splitlines()
assert parsed[0] == '*** Begin Patch' and parsed[-1] == '*** End Patch'
blocks = '\n'.join(parsed[1:-1]).split('*** Update File: Research/')
assert blocks.pop(0) == ''
paths = [block.split('\n@@\n', 1)[0] for block in blocks]
assert len(paths) == 5 and set(paths) == {index, card, concept, method, dataset}, paths
print('payload SHA256', sha(payload), flush=True)


def exchange(raw, hunks, reverse=False):
    eol = b'\r\n' if b'\r\n' in raw else b'\n'
    assert eol == b'\n' or b'\n' not in raw.replace(eol, b''), 'mixed EOL'
    for h in reversed(hunks) if reverse else hunks:
        lines = h.splitlines()
        assert lines and all(line and line[0] in ' +-' for line in lines)
        old, new = [eol.join(line[1:].encode() for line in lines if not line.startswith(ch)) for ch in '+-']
        if reverse:
            old, new = new, old
        # Match at line boundaries and count every occurrence, including overlaps.
        needle, repl = eol + old + eol, eol + new + eol
        framed = eol + raw + (b'' if raw.endswith(eol) else eol)
        hits = list(re.finditer(b'(?=' + re.escape(needle) + b')', framed))
        if len(hits) != 1:
            raise ValueError(f'exact preimages={len(hits)} for {old[:100]!r}')
        at = hits[0].start()
        framed = framed[:at] + repl + framed[at+len(needle):]
        raw = framed[len(eol):] if raw.endswith(eol) else framed[len(eol):-len(eol)]
    return raw


observed = {}
for p, block in zip(paths, blocks):
    path = root / p
    assert path.is_file() and not path.is_symlink() and path.resolve() == path
    hunks = block.split('\n@@\n')[1:]
    raw = path.read_bytes()
    reverse = exchange(raw, hunks, not pre)
    before, after = (raw, reverse) if pre else (reverse, raw)
    assert before != after and exchange(after, hunks, True) == before and exchange(before, hunks) == after
    print('EXACT', len(hunks), 'hunks', p, 'CRLF' if b'\r\n' in raw else 'LF', 'before='+sha(before), 'after='+sha(after))
    observed[p] = before, after
    if pre:
        # Inject only in memory; no candidate file is written by this verifier.
        first = hunks[:1]
        for variant in (exchange(before, first), before + b'\r\n' * 2 + before if b'\r\n' in before else before + b'\n' * 2 + before):
            try:
                exchange(variant, hunks)
            except ValueError as exc:
                print('REJECT', p, exc)
            else:
                raise AssertionError('already applied or ambiguous hunk was not rejected')


def fingerprint():
    def git(*args):
        return subprocess.check_output(('git', '--no-optional-locks', '-C', str(repo), *args))
    inventory = root / 'Data/LLM research library inventory.csv'
    git_index = Path(git('rev-parse', '--path-format=absolute', '--git-path', 'index').decode().strip())
    return {'head': git('rev-parse', 'HEAD').decode().strip(), 'inventory_sha256': sha(inventory.read_bytes()),
            'git_index_sha256': sha(git_index.read_bytes())}


snapshot = fingerprint()
print('GUARDS', json.dumps(snapshot))
assert snapshot['head'] == '54c665de834d17ef08a2bfafd5c1e65f18d7a154'
if not pre:
    log = (evidence / 'preflight.txt').read_text(encoding='utf-8')
    assert 'PREFLIGHT PASS' in log
    assert 'payload SHA256 ' + sha(payload) in log
    assert 'GUARDS ' + json.dumps(snapshot) in log
    for p, (before, after) in observed.items():
        assert f'before={sha(before)} after={sha(after)}' in log, p
    print('DISK BYTE MATCH: all 5 files equal the approved transformations of the verified initial bytes')

files = {f.relative_to(root).as_posix(): f.read_bytes().decode('utf-8-sig').replace('\r\n', '\n') for f in eligible_markdown(root)}
texts = [{**files, **{p: v[i].decode('utf-8-sig').replace('\r\n', '\n') for p, v in observed.items()}} for i in (0, 1)]


def links(doc, keys):
    if doc.startswith('---\n'):
        doc = doc.split('\n---\n', 1)[1]
    for match in re.findall(r'\[\[([^\]\n]+)\]\]', doc):
        target = match.split('|', 1)[0].split('#', 1)[0].removesuffix('.md').casefold()
        candidates = [p for p in keys if p[:-3].casefold() == target] if '/' in target else [p for p in keys if Path(p).stem.casefold() == target]
        if len(candidates) == 1:
            yield candidates[0]


old_g, new_g = [{p: set(links(doc, t)) for p, doc in t.items()} for t in texts]
for target in ('Research/Hypothesis and experiment record templates.md', 'Research/LLM research record templates.md'):
    old, new = [[p for p in g if target in g[p]] for g in (old_g, new_g)]
    assert index not in old and index in new and texts[0][target] == texts[1][target]
    print('INDEX', target, 'before', old, 'after', new)
for typed, guide in ((concept, 'Engineering/Manifests tracking security and licensing.md'), (dataset, 'Tools/Run LSE daily series sync.md')):
    assert typed in old_g[guide] and typed in new_g[guide] and guide not in old_g[typed] and guide in new_g[typed]
    print('SPLIT', typed, '->', guide, ': missing before, present after; forward link retained')

for phase, text in enumerate(texts):
    zones = {'UTC': timezone.utc, 'America/New_York': timezone(-timedelta(hours=5))}
    stamps = {name: datetime.fromisoformat(value).replace(tzinfo=zones[zone]).astimezone(timezone.utc)
              for name, value, zone in re.findall(r'^\| `([^`]+)` \| [^|]*\| (2025-02-12 \d\d:\d\d:\d\d) (UTC|America/New_York) \|', text[card], re.M)}
    ev, pub, rec, ready, cutoff = [stamps[name + '_time'] for name in ('event', 'publication', 'receipt', 'processing', 'decision')]
    eligible = ev <= pub <= rec <= ready <= cutoff
    assert not eligible and (ready - cutoff).total_seconds() == 1
    if phase:
        assert ev <= pub < rec <= ready and (rec-pub).total_seconds() == 2 and cutoff.isoformat() == '2025-02-12T13:30:04+00:00'
    print('CLOCK', phase, {k: str(v) for k, v in stamps.items()}, 'receipt after publication', (rec-pub).total_seconds(), 'ready after cutoff', (ready-cutoff).total_seconds(), 'eligible', eligible)
    for p in (concept, method, dataset):
        digest = revision_for(text[p])
        assert f'revision_id: "{digest}"' in text[p]
        ident = Path(p).stem
        hits = [(f, m) for f, doc in text.items() for m in re.findall(re.escape(ident) + r'@sha256:[0-9a-f]{64}', doc)]
        assert hits == ([(method, ident + '@' + digest)] if p == concept else []), hits
        print('REVISION', phase, p, digest, 'pins', hits)

real_read = Path.read_bytes


def native(overrides):
    def reader(path):
        return overrides[path] if path in overrides else real_read(path)
    if not overrides:
        return scan(root, strict=True)
    with patch.object(Path, 'read_bytes', reader):
        return scan(root, strict=True)


records, baseline = native({})
overlay = {root / p: v[1] for p, v in observed.items()} if pre else {}
post_records, diagnostics = native(overlay) if pre else (records, baseline)
scoped = [d for d in diagnostics if d.path in paths or any(repr(p) in d.message for p in paths)]
assert not scoped and len(records) == len(post_records)
print('NATIVE STRICT', 'on-disk before' if pre else 'on-disk after', 'records', len(records), 'global', len(baseline), 'scoped', len(scoped), 'overlay identical to baseline' if pre and baseline == diagnostics else '', 'global is provisional due to concurrent work')
if not pre:
    before_global = next(line.removeprefix('GLOBAL_JSON ') for line in log.splitlines() if line.startswith('GLOBAL_JSON '))
    print('GLOBAL compare with preflight exact diagnostic equality', json.loads(before_global) == [asdict(d) for d in diagnostics])
print('GLOBAL_JSON', json.dumps([asdict(d) for d in baseline]))
_, weakened = native({**overlay, root / method: observed[method][0]})
stale = [d for d in weakened if d.path == method and d.field == 'relations' and 'stale_revision:' in d.message]
assert len(stale) == 1 and revision_for(texts[0][concept]) in stale[0].message, stale
print('NEGATIVE stale original pin rejected', stale[0])
assert snapshot == fingerprint()
assert all((root / p).read_bytes() == pair[not pre] for p, pair in observed.items())
print('PREFLIGHT PASS' if pre else 'POST-APPLICATION PASS (scoped only)')
