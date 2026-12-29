import csv
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict

E = Path(__file__).resolve().parent
W = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
R = W / 'Research'
INV = 'Data/LLM research library inventory.csv'
V = R / 'Tools/validate_llm_research_library.py'
CODEX = next((Path(os.environ['APPDATA']) / 'npm/node_modules/@openai/codex').rglob('codex.exe'))
sys.path.insert(0, str(V.parent))
from llm_research_record_format import parse_record, revision_for
from validate_llm_research_library import eligible_markdown

log = []
def say(*parts):
    line = ' '.join(map(str, parts))
    log.append(line)
    print(line, flush=True)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def run(argv, cwd):
    say('RUN', repr([str(a) for a in argv]), 'cwd=', cwd)
    p = subprocess.run(argv, cwd=cwd, capture_output=True, encoding='utf-8', errors='replace')
    say('EXIT', p.returncode, p.stdout.strip(), p.stderr.strip())
    return p.returncode

def native(root, name):
    report = E / f'markets-{name}.json'
    rc = run([sys.executable, '-B', str(V), '--root', str(root), '--strict', '--report', str(report)], W)
    return rc, json.loads(report.read_text(encoding='utf-8'))

def inv_gaps(report):
    return {d['message'] for d in report['diagnostics'] if d['path'] == INV and d['field'] == 'path' and d['message'].startswith('missing inventory row for ')}

REV = re.compile(r'^revision_id: "(sha256:[a-f0-9]{64})"$', re.M)
REF = r'@sha256:[a-f0-9]{64}\b'
TOPICS = {
    'Fixed Income/Bond duration curve and credit decomposition': ['concept-e73a96f8', 'method-8efe65a8', 'hypothesis-f7d591e0'],
    'Options/Implied volatility, variance risk premium and VIX': ['concept-d54b1af5', 'method-a109fe38', 'hypothesis-f054b03c'],
    'Options/Volatility surface Greeks and event variance': ['concept-b68d6f87', 'method-1027ac7c', 'hypothesis-38358c86'],
}
OVERVIEWS = {
    'Fixed Income': 'Bond duration curve and credit decomposition',
    'Forex': 'FX carry and forward parity',
    'Futures': 'Futures roll execution and curve carry',
    'Options': 'Volatility surface Greeks and event variance',
}
REASONS = {
    'method-8efe65a8': 'This record describes a bond curve and spread reconciliation procedure; no versioned executable implementation is supplied.',
    'method-a109fe38': 'This record describes an implied variance forecast comparison protocol; no versioned executable implementation is supplied.',
    'method-1027ac7c': 'This record describes event variance surface construction and diagnostics; no versioned executable implementation is supplied.',
}

def main():
    paths = {p.relative_to(R).as_posix(): p for p in eligible_markdown(R)}
    data = {p: f.read_bytes() for p, f in paths.items()}
    csv_bytes = (R / INV).read_bytes()
    before = {p: b.decode('utf-8').replace('\r\n', '\n') for p, b in data.items()}
    after = dict(before)
    basenames = defaultdict(list)
    for p in paths:
        basenames[Path(p).stem.casefold()].append(p)
    def resolve(text, dest):
        targets = [m.split('|', 1)[0].split('#', 1)[0].strip().removesuffix('.md') for m in re.findall(r'\[\[([^\]\n]+)\]\]', text)]
        return dest[:-3] in targets or (basenames[Path(dest).stem.casefold()] == [dest] and Path(dest).stem.casefold() in {t.casefold() for t in targets})
    def record(prefix):
        match, = [p for p in paths if p.startswith('Records/') and Path(p).stem.startswith(prefix)]
        return match
    def link(dest, alias=None):
        return '[[' + dest[:-3] + ('|' + alias if alias else '') + ']]'
    def title(dest):
        return re.search(r'^# (.+)$', before[dest], re.M)[1]
    def append_block(p, block):
        assert after[p].endswith('\n') and not after[p].endswith('\n\n'), repr(p)
        after[p] += '\n' + block + '\n'

    expected = set()
    for topic, ids in TOPICS.items():
        p = f'Markets/{topic}.md'
        dests = [record(rid) for rid in ids]
        expected.update((p, dest) for dest in dests)
        append_block(p, '## Typed record chain\n\n' + '\n'.join('- ' + link(dest, title(dest)) for dest in dests))
    for market, topic in OVERVIEWS.items():
        p, dest = f'Markets/{market}/{market}.md', f'Markets/{market}/{topic}.md'
        expected.add((p, dest))
        append_block(p, '## Workspace notes\n\n- ' + link(dest))
    commodity, storage = record('method-57c91a5f'), 'Markets/Commodities/Storage location inventory and curve mapping.md'
    expected.add((commodity, storage))
    section = '\n\n## Dependency and spread execution\n'
    assert after[commodity].count(section) == 1
    after[commodity] = after[commodity].replace(section, '\n\n' + link(storage) + section)

    # Derive complete scoped route inventory independently from the unchanged CSV.
    import io
    rows = list(csv.DictReader(io.StringIO(csv_bytes.decode('utf-8-sig'), newline=''), strict=True))
    markets = [row for row in rows if row['path'].startswith('Markets/') and row['path'].count('/') == 2]
    pairs = set()
    for row in markets:
        p, ids = row['path'], row['target_record_ids']
        if ids:
            overview = f'Markets/{Path(p).parent.name}/{Path(p).parent.name}.md'
            pairs.update({(p, overview), (overview, p)})
            for rid in ids.split(';'):
                dest = record(rid)
                pairs.update({(p, dest), (dest, p)})
        else:
            pairs.add(('index.md', p))
    assert len(pairs) == 88, len(pairs)
    missing = {pair for pair in pairs if not resolve(before[pair[0]], pair[1])}
    assert missing == expected and len(missing) == 14, (missing - expected, expected - missing)
    for src, dest in sorted(missing):
        say('BASELINE MISSING', src, '->', dest)

    for prefix, reason in REASONS.items():
        p = record(prefix)
        assert 'implementation_locator: "not_applicable"\n' in after[p]
        assert after[p].count('unknowns: []\n') == 1
        after[p] = after[p].replace('unknowns: []\n', 'unknowns: ' + json.dumps(['implementation_locator|not_applicable|' + reason]) + '\n')

    # Full-vault exact old-reference propagation, including any downstream revisions.
    revisions = {}
    repins = []
    for _ in range(len(paths)):
        todo = [(p, text) for p, text in after.items() if p.startswith('Records/') and text != before[p] and (p not in revisions or REV.search(text)[1] != revision_for(text))]
        if not todo:
            break
        for p, text in todo:
            old = REV.search(text)[1]
            new = revision_for(text)
            if old == new:
                continue
            rid = Path(p).stem
            assert revision_for(before[p]) == REV.search(before[p])[1]
            after[p] = REV.sub(f'revision_id: "{new}"', text, count=1)
            revisions[p] = (REV.search(before[p])[1], new)
            for other, value in list(after.items()):
                ref = rid + '@' + old
                if ref in value:
                    assert other != p
                    after[other] = value.replace(ref, rid + '@' + new)
                    repins.append((other, ref, rid + '@' + new, value.count(ref)))
    else:
        raise AssertionError('revision propagation failed to converge')
    assert len(revisions) == 8 and len(repins) == 4
    for p, (old, new) in revisions.items():
        assert not any(Path(p).stem + '@' + old in text for text in after.values())
        assert not any(ref != Path(p).stem + '@' + new for text in after.values() for ref in re.findall(re.escape(Path(p).stem) + REF, text))
    notes = ['# Exact Markets revision changes and repins', '', 'Apply from the candidate worktree root. Each reference below is an authored `uses` pin; both the method and the hypothesis receive fresh declared content revisions.', '', '## Revised records', '']
    notes.extend(f'- `Research/{p}`: `{old}` → `{new}`' for p, (old, new) in sorted(revisions.items()))
    notes += ['', '## Exact authored references', '']
    for p, old, new, occurrences in sorted(repins):
        assert occurrences == 1
        notes.append(f'- `Research/{p}`: `uses|{old}` → `uses|{new}`')
        say('REPIN', p, old, '->', new)
    (E / 'markets-exact-repins.md').write_text('\n'.join(notes) + '\n', encoding='utf-8', newline='\n')

    changed = {p for p in after if before[p] != after[p]}
    assert len(changed) == 15 and changed == set(revisions) | {src for src, _ in expected}
    out = ['*** Begin Patch']
    for p in sorted(changed):
        diff = list(difflib.unified_diff(before[p].splitlines(), after[p].splitlines(), lineterm='', n=2))
        out += ['*** Update File: Research/' + p] + ['@@' if s.startswith('@@ ') else s for s in diff[2:]]
    payload = '\n'.join(out + ['*** End Patch', ''])
    (E / 'markets-remediation.apply_patch').write_text(payload, encoding='utf-8', newline='\n')
    say('PAYLOAD', len(changed), 'paths', sha(payload.encode()))

    errors = {(record(x), 'implementation_locator', 'not_applicable requires one matching unknowns reason') for x in REASONS}
    rc, baseline = native(R, 'baseline-strict')
    gaps = inv_gaps(baseline)
    assert rc == 1 and baseline['valid'] is False and len(gaps) == 77
    assert {(d['path'], d['field'], d['message']) for d in baseline['diagnostics'] if d['message'] not in gaps} == errors
    say('BASELINE', f'{len(paths)} Markdown paths; {len(gaps)} inventory rows missing plus 3 reason errors')

    with tempfile.TemporaryDirectory(prefix='markets-patch-qa-') as tmp:
        fixture = Path(tmp)
        root = fixture / 'Research'
        for p, content in data.items():
            f = root / p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(content)
        (root / INV).write_bytes(csv_bytes)
        # Single-command offline patch implementation, not a coding-agent invocation.
        argv = [str(CODEX), '--codex-run-as-apply-patch', payload]
        say('RUN', str(CODEX), '--codex-run-as-apply-patch', 'argv[2]=exact UTF-8 text of markets-remediation.apply_patch', 'cwd=', fixture)
        p = subprocess.run(argv, cwd=fixture, capture_output=True, encoding='utf-8', errors='replace')
        say('EXIT', p.returncode, p.stdout.strip(), p.stderr.strip())
        assert p.returncode == 0
        assert {p.relative_to(root).as_posix() for p in eligible_markdown(root)} == set(data)
        assert {p for p in paths if (root / p).read_bytes() != data[p]} == changed
        assert all((root / p).read_bytes().decode().replace('\r\n', '\n') == after[p] for p in changed)
        assert (root / INV).read_bytes() == csv_bytes
        for src, dest in sorted(pairs):
            assert (root / dest).is_file() and resolve((root / src).read_text(encoding='utf-8'), dest), (src, dest)
            if (src, dest) in missing:
                say('PATCHED ROUTE', src, '->', dest)
        say('ROUTE COVERAGE', '88/88: 14 restored and 74 retained')
        for p in revisions:
            parsed, diags = parse_record(root / p, root)
            assert parsed and not diags and parsed.revision_id == revisions[p][1]
            if p in {record(prefix) for prefix in REASONS}:
                values = parsed.values
                assert values['implementation_locator'] == 'not_applicable'
                assert sum(str(s).startswith('implementation_locator|not_applicable|') for s in values['unknowns']) == 1
        rc, patched = native(root, 'patched-strict')
        assert rc == 1 and patched['valid'] is False and inv_gaps(patched) == gaps and len(patched['diagnostics']) == len(gaps)
        assert len(patched['records']) == len(baseline['records'])
        say('STRICT DELTA', '80 -> 77 diagnostics; no authored-record diagnostics; inventory gaps identical')

        def rehash(text):
            return REV.sub(f'revision_id: "{revision_for(text)}"', text, count=1)
        method = record('method-8efe65a8')
        consumers = {p: (old, new) for p, old, new, _ in repins}
        for p, (old, new) in consumers.items():
            f = root / p
            f.write_text(rehash(after[p].replace(new, old)), encoding='utf-8', newline='\n')
        rc, stale = native(root, 'stale-control')
        delta = [d for d in stale['diagnostics'] if d['message'] not in gaps]
        assert rc == 1 and {(d['path'], d['field'], d['message']) for d in delta} == {(p, 'relations', 'stale_revision: unresolved ' + old) for p, (old, _) in consumers.items()}
        for p in consumers:
            (root / p).write_text(after[p], encoding='utf-8', newline='\n')
        say('ADVERSARIAL STALE', '4 exact stale uses pins rejected with fresh hypothesis hashes')
        f = root / method
        unknown = re.search(r'^unknowns: (.+)$', after[method], re.M)[1]
        two = json.dumps(json.loads(unknown) * 2)
        f.write_text(rehash(after[method].replace('unknowns: ' + unknown, 'unknowns: ' + two)), encoding='utf-8', newline='\n')
        _, diag = parse_record(f, root)
        assert [(d.field, d.message) for d in diag] == [('unknowns', 'multiple reasons for field implementation_locator')]
        say('ADVERSARIAL DUPLICATE', diag[0].message)
        f.write_text(after[method], encoding='utf-8', newline='\n')
        src, dest = next(x for x in missing if x[0] == 'Markets/Options/Options.md')
        f = root / src
        f.write_text(before[src], encoding='utf-8', newline='\n')
        assert (root / dest).is_file() and not resolve(f.read_text(encoding='utf-8'), dest)
        say('ADVERSARIAL EXISTING DESTINATION', src, 'has no route to', dest, 'despite target existence')
        short_dest = 'Markets/Options/Implied volatility, variance risk premium and VIX.md'
        assert basenames[Path(short_dest).stem.casefold()] == [short_dest] and resolve(f.read_text(encoding='utf-8'), short_dest)
        say('ADVERSARIAL EXISTING SHORT LINK', src, 'resolves to', short_dest)
        f.write_text(after[src], encoding='utf-8', newline='\n')
        # A separate records-only fixture exercises strict success independently of the untouched inventory.
        authors = fixture / 'authored-only' / 'Research'
        for path in eligible_markdown(root):
            dest = authors / path.relative_to(root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)
        rc, authored = native(authors, 'authored-only-strict')
        assert rc == 0 and authored['valid'] is True and authored['diagnostics'] == [] and authored['records'] == patched['records']

    assert set(p.relative_to(R).as_posix() for p in eligible_markdown(R)) == set(data)
    assert all(paths[p].read_bytes() == content for p, content in data.items())
    assert (R / INV).read_bytes() == csv_bytes
    say('PROTECTED', len(paths), 'candidate Markdown files byte-identical; CSV SHA-256', sha(csv_bytes))
    say('MARKETS PATCH QA COMPLETED')

try:
    main()
finally:
    (E / 'markets-qa-transcript.txt').write_text('\n'.join(log) + '\n', encoding='utf-8', newline='\n')
