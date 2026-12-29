"""Read-only pre/post replay and negative controls for the two Markdown lanes."""
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys
from unittest.mock import patch

A = Path(__file__).resolve().parent
E = A.parent
W = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation').resolve()
R = W / 'Research'
P = W.parent / 'llm-research-library-wave3' / 'Research'
sys.path.insert(0, str(R / 'Tools'))
from llm_research_record_format import parse_record, revision_for
from validate_llm_research_library import eligible_markdown, scan

M = 'Records/Engineering/method-03263739-58e7-42eb-add6-83af3543779b.md'
K = 'Records/Engineering/concept-2f493933-1078-42d7-963e-4741d51770bc.md'
S = 'Records/Sources/source-61c4cd58-1522-479c-920b-5dc6af4b521d.md'
V = 'Records/Sources/source_revision-7210465c-52ae-4268-b749-325e1b0cf970.md'
C = 'Records/Sources/claim-e718aae5-27a3-4cca-9e83-0eda8c925722.md'
J = 'Records/Sources/evidence_assessment-578fca2a-5426-4949-a4e8-406c108512af.md'
N = 'Sources/Diebold Mariano 1995.md'
T = 'Records/Engineering/method-2bf38767-1d9b-494c-b04b-6bf073c2f0c8.md'
G = 'Engineering/Manifests tracking security and licensing.md'
OWN = {M, C, J}
COMPARE = (M, K, S, V, C, J, N)
PRE = {
    M: '81ac1be414eb1e46ed15c1ae11066405c63ec30d774fcf4d16acad7d7ab6306d',
    C: 'c3ce56ba964e972506fbd86f321f6db8e464466bd7e929f9dcd9d58e29da987b',
    J: '0aaddab43efea50767705c7b687e8e14baefb72582acef75c9bb85d2cb8f7837',
}
OLD_M = b'sha256:3b9f9f7e68899ded011b0687a4c767ccd5f2398a4235ea88e9bfaff0e3666ffd'
NEW_M = b'sha256:6b357001d7ff1ec11fe30916d1a146d676c0e8f7a95bfb1898b3e0e078453d8e'
ROUTE = b'\nSource note: [[Sources/Diebold Mariano 1995]]\n'


def digest(raw):
    return sha256(raw).hexdigest()


def rev(raw):
    return revision_for(raw.decode('utf-8')).encode('ascii')


def stored(raw):
    return re.search(rb'(?m)^revision_id: "(sha256:[a-f0-9]{64})"\r?$', raw)[1]


def edit(raw, old, new):
    assert raw.count(old) == 1, (old, raw.count(old))
    return raw.replace(old, new, 1)


def pin(p, revision):
    return Path(p).stem.encode() + b'@' + revision


def git(*args):
    return subprocess.check_output(('git', '--no-optional-locks', '-C', str(W), *args))


def native(overlay):
    original_reader = Path.read_bytes
    def reader(path):
        return overlay[path] if path in overlay else original_reader(path)
    with patch.object(Path, 'read_bytes', reader):
        return scan(R, strict=True)


phase, = sys.argv[1:]
assert phase in ('pre', 'post')
disk = {p.relative_to(R).as_posix(): p.read_bytes() for p in eligible_markdown(R)}
prior = {p: (P / p).read_bytes() for p in COMPARE}
before = {**disk, **{p: prior[p] for p in (C, J)}}
if phase == 'post':
    before[M] = edit(disk[M], NEW_M, OLD_M)
assert {p: digest(before[p]) for p in OWN} == PRE
assert disk[C] == prior[C] and disk[J] == prior[J] if phase == 'pre' else True
assert before[N] == prior[N]
print('PHASE', phase, 'owned preimages match independently observed raw hashes')

historical_path = E / 'st_01a257e1/markets-live-2026-12-10-strict.json'
baseline_path = A / 'st_01a26111-strict-before.json'
base_bytes = baseline_path.read_bytes()
assert base_bytes == historical_path.read_bytes()
baseline = json.loads(base_bytes)
assert len(baseline['records']) == 254 and set(d['path'] for d in baseline['diagnostics']) == OWN
assert len(baseline['diagnostics']) == 3 and not baseline['valid']
for d in baseline['diagnostics']:
    print('BASELINE', json.dumps(d))
print('BASELINE raw sha256', digest(base_bytes))

patch_bytes = (E / 'st_01a257e3/t10-t11-narrow.apply_patch').read_bytes()
assert digest(patch_bytes) == '0e3602b5cf6d809ee2b0baa47ac21ef5ed28aa5d853d616f1eaa521714af161b'
log = (E / 'st_01a257e3/st_01a25bd8/preflight.txt').read_text(encoding='utf-8')
ancient = edit(prior[M], stored(prior[M]), b'sha256:95b5e8e62750703ac7c5178af136827518fbdb0c446c7095db21acbe1c25914c')
ancient = edit(ancient, b'[[Reproducible experiment tracking and trial comparison]]', b'[[method-2bf38767-1d9b-494c-b04b-6bf073c2f0c8|Reproducible experiment tracking and trial comparison]]')
assert f'LF before={digest(ancient)}' in log and rev(ancient) == stored(ancient)
assert digest(disk[K]) == 'ce346ed2be8a5b04309f804e955fe736103f69cac5d56de6f48b0730e1b02b57'
assert rev(disk[K]) == stored(disk[K])
projection = edit(edit(ancient, stored(ancient), OLD_M), pin(K, stored(prior[K])), pin(K, stored(disk[K])))
assert f'after={digest(projection)}' in log and rev(projection) == stored(projection)
wording = (
    (b'Use least privilege and approved storage; replace secret values', b'Use least privilege and approved artifact stores; replace secret values'),
    (b'Check code, environment, configuration, universe, cutoff, seed, and output lineage', b'Check run identity, parentage, code/environment, universe, cutoff, seed, and output lineage'),
)
expected = projection
for old, new in wording:
    expected = edit(expected, old, new)
    print('ENGINEERING inherited wording', old.decode(), '->', new.decode())
assert expected == before[M] and rev(before[M]) == NEW_M
assert disk[T].startswith(b'---') and b'[[Manifests tracking security and licensing]]' in before[M]
assert any(p == G for p in disk)
assert b'configuration, universe, cutoffs, seed' in before[M] and b'protocol remains unimplemented and unexecuted' in before[M]
print('ENGINEERING historical pre/post raw sha256', digest(ancient), digest(projection), 'live content differs by exactly two accounted wording changes; recorded concept pin and protocol scope intact')

review = (P.parent / '.omo/evidence/wave3/task-12-diebold-mariano-review.md').read_text(encoding='utf-8')
for p in (S, V, C, J):
    old_record, issues = parse_record(P / p, P)
    assert not issues and old_record.revision_id == stored(prior[p]).decode() and old_record.revision_id in review
    print('SOURCES Wave 3 native parse clean', old_record.relative_path, old_record.revision_id)
assert disk[S] == edit(prior[S], stored(prior[S]), stored(disk[S])) + ROUTE
assert disk[V] == edit(edit(prior[V], stored(prior[V]), stored(disk[V])), pin(S, stored(prior[S])), pin(S, stored(disk[S]))) + ROUTE
for p in (S, V):
    assert rev(disk[p]) == stored(disk[p])
assert b'reports|claim-' in before[J] and b'review_depth: "excerpt"' in disk[V] and b'review_depth: "excerpt"' in before[J]
assert b'evidence_grade: "5"' in before[J] and b'claim_state: "reported"' in before[C]
sections = ('Bibliography', 'Assessment', 'Summary and use', 'Caveats', 'Loss-differential interpretation')


def verify_reviewed_note(raw):
    normalized = raw.replace(b'\r\n', b'\n')
    locator = re.search(rb'(?m)^original_version: .*?sha256:([a-f0-9]{64}); .*?, (\d+) bytes\.', disk[V])
    assert locator and (digest(normalized), len(normalized)) == (locator[1].decode(), int(locator[2])), 'reviewed-note digest or byte count mismatch'
    assert all(f'\n## {s}\n'.encode() in normalized and s.encode() in disk[V] for s in sections)
    return digest(normalized), len(normalized)


print('SOURCES same exact local note and locator', N, verify_reviewed_note(disk[N]), 'review scope', sections)
print('SOURCES source identity delta: backlink + self hash only; source revision delta: backlink + exact version_of + self hash only. Scope, locator, limitations, and review depth unchanged.')
try:
    verify_reviewed_note(edit(disk[N], b'Serial dependence in the loss differential is important', b'Serial dependence in the loss differential is immaterial'))
except AssertionError as error:
    assert str(error) == 'reviewed-note digest or byte count mismatch'
    print('CONTROL same locator with changed reviewed prose rejected:', error)
else:
    raise AssertionError('changed note accepted')

alloc = (E / 'st_01a257e1/reconciliation.txt').read_text(encoding='utf-8').split('source line 285: Sources/Diebold Mariano 1995.md', 1)[1].split('source line 286:', 1)[0]
for p in (S, V, C, J):
    assert f'{p} other present/registered forward=exact return=missing parse=ok' in alloc
    assert (b'\n- [[' + p[:-3].encode() + b'|') in disk[N].replace(b'\r\n', b'\n')

projected = {M: edit(before[M], OLD_M, NEW_M)}
for p in (C, J):
    raw = before[p]
    assert raw.endswith(b'\n') and b'\r' not in raw and ROUTE not in raw
    proposal = edit(raw, pin(V, stored(prior[V])), pin(V, stored(disk[V]))) + ROUTE
    if p == J:
        proposal = edit(proposal, b'assesses|' + pin(C, stored(prior[C])), b'assesses|' + pin(C, stored(projected[C])))
        proposal = edit(proposal, b'reports|' + pin(C, stored(prior[C])), b'reports|' + pin(C, stored(projected[C])))
    projected[p] = edit(proposal, stored(raw), rev(proposal))


def incoming(files, targets):
    result = []
    for path, raw in sorted(files.items()):
        for p in sorted(targets):
            # Count literal exact revision edges even when embedded in non-relation fields (e.g. gate anchors).
            for v in re.findall(re.escape(Path(p).stem.encode()) + rb'@(sha256:[a-f0-9]{64})', raw):
                result.append((path, p, v.decode()))
    return result


after = {**before, **projected}
for label, files in [('before', before), ('after', after)]:
    actual = incoming(files, OWN | {V, S, K})
    expected_edges = sorted([(M, K), (V, S), (C, V), (J, V), (J, C), (J, C)])
    assert sorted((a, b) for a, b, _ in actual) == expected_edges, actual
    for a, b, v in actual:
        assert v.encode() == (stored(prior[V]) if label == 'before' and b == V else stored(files[b]))
        print('REVERSE', label, Path(a).stem, '->', Path(b).stem, v)

protected = {p: digest(raw) for p, raw in disk.items() if p not in OWN}
protected.update({p.relative_to(R).as_posix(): digest(p.read_bytes()) for p in (R / 'Tools').glob('*.py')})
protected['Data/LLM research library inventory.csv'] = digest((R / 'Data/LLM research library inventory.csv').read_bytes())
idx = Path(git('rev-parse', '--path-format=absolute', '--git-path', 'index').decode().strip())
assert git('diff', '--cached', '--name-status', '--no-renames', '-z') == b''
print('GUARDS', len(protected), 'unowned files aggregate', digest(json.dumps(protected, sort_keys=True).encode()), 'CSV', protected['Data/LLM research library inventory.csv'], 'Git index', digest(idx.read_bytes()), 'HEAD', git('rev-parse', 'HEAD').decode().strip())
for p in COMPARE:
    print('FILE', p, 'prior', digest(prior[p]), 'before', digest(before[p]), 'after', digest(after[p]), 'old_rev', stored(before[p]).decode() if p != N else '-', 'new_rev', stored(after[p]).decode() if p != N else '-')

if phase == 'pre':
    records, diagnostics = native({R / p: raw for p, raw in projected.items()})
    assert len(records) == 254 and not diagnostics, diagnostics
    print('PROJECTED STRICT NATIVE 254 records, no diagnostics')
    for p, target, old in ((M, K, stored(prior[K])), (C, V, stored(prior[V])), (J, C, stored(prior[C]))):
        current = after[p]
        if p == J:
            bad = edit(edit(current, b'assesses|' + pin(target, stored(after[target])), b'assesses|' + pin(target, old)), b'reports|' + pin(target, stored(after[target])), b'reports|' + pin(target, old))
        else:
            bad = edit(current, pin(target, stored(after[target])), pin(target, old))
        bad = edit(bad, stored(bad), rev(bad))
        _, findings = native({R / q: raw for q, raw in {**projected, p: bad}.items()})
        stale = [item for item in findings if item.path == p and item.field == 'relations' and item.message == 'stale_revision: unresolved ' + pin(target, old).decode()]
        assert len(stale) == (2 if p == J else 1), findings
        print('CONTROL native stale exact pin rejected', json.dumps(asdict(stale[0])), 'count', len(stale))
    for p in sorted(OWN):
        print('PROJECTED FRONTMATTER', p)
        for line in projected[p].splitlines():
            if line.startswith((b'revision_id:', b'relations:')):
                print(line.decode())
else:
    assert all(disk[p] == projected[p] for p in OWN)
    for p in OWN | {S, V, K}:
        obj, errors = parse_record(R / p, R)
        assert not errors and obj.revision_id == stored(disk[p]).decode()
    result_bytes = (A / 'st_01a26111-strict-after.json').read_bytes()
    result = json.loads(result_bytes)
    assert result['valid'] and not result['diagnostics'] and len(result['records']) == 254
    old_rows, new_rows = ({row['path']: row for row in rep['records']} for rep in (baseline, result))
    assert old_rows.keys() == new_rows.keys()
    # The strict report exposes the computed revision even before the method header is fixed.
    assert {p for p in old_rows if old_rows[p] != new_rows[p]} == {C, J}
    for p in OWN:
        assert new_rows[p]['revision_id'].encode() == stored(disk[p])
    print('FINAL strict CLI report verified: 254 records, zero diagnostics, raw sha256', digest(result_bytes))
print('CHECK PASS', phase)
