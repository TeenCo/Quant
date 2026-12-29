from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
import csv
import io
import json
import re
import sys

E = Path(__file__).resolve().parent
A = E.parent / 'st_01a257e1'
W = E.parents[2].parent / 'quant-wt/llm-research-library-remediation'
ROOT = W / 'Research'
TARGET = 'Research/Data/LLM research library inventory.csv'
INV = W / TARGET
PRE = 'cdcaf3276bb8e5bbf444215f673e2ba06e0c2d27f53f87582666321fb1ca7dea'
S = W / '.omo/evidence/task12-st_01a242e6'
M = W / '.omo/evidence/task-13'
PATCH = E / 'register-77.apply_patch'
sys.path.insert(0, str(ROOT / 'Tools'))
from validate_llm_research_library import INVENTORY_COLUMNS, eligible_markdown, scan
from llm_research_record_format import identity_type


def digest(raw):
    return sha256(raw).hexdigest()


def text(path):
    return path.read_text(encoding='utf-8-sig')


def csv_rows(raw):
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8'), newline=''), strict=True)
    assert tuple(reader.fieldnames or ()) == INVENTORY_COLUMNS
    rows = list(reader)
    assert all(None not in r and None not in r.values() for r in rows)
    return rows


def render(row):
    s = io.StringIO(newline='')
    csv.DictWriter(s, fieldnames=INVENTORY_COLUMNS, lineterminator='\n').writerow(row)
    return s.getvalue().encode('utf-8')


def gap_set(messages):
    return {m.removeprefix('missing inventory row for ')[1:-1] for m in messages if m.startswith('missing inventory row for ')}


def replay(base, patch):
    if (len(base), digest(base)) != (169468, PRE):
        raise ValueError('preimage byte length or SHA-256 mismatch')
    lines = patch.split(b'\n')
    if lines[:3] != [b'*** Begin Patch', b'*** Update File: ' + TARGET.encode(), b'@@'] or lines[-3:] != [b'*** End of File', b'*** End Patch', b'']:
        raise ValueError('unexpected patch target or framing')
    body = lines[3:-3]
    before = [line[1:] for line in body if line.startswith(b' ')]
    added = [line[1:] for line in body if line.startswith(b'+')]
    if not before or len(added) != 77 or body != [b' ' + line for line in before] + [b'+' + line for line in added]:
        raise ValueError('patch must add exactly 77 lines after context only')
    if not base.endswith(b'\n'.join(before) + b'\n'):
        raise ValueError('EOF context does not match')
    return base + b'\n'.join(added) + b'\n'


def fail_control(label, action):
    try:
        action()
    except ValueError as ex:
        print(f'{label}: rejected ({ex})')
    else:
        raise AssertionError(f'{label}: accepted invalid input')


def main():
    pre = INV.read_bytes()
    assert (len(pre), digest(pre)) == (169468, PRE)
    assert not pre.startswith(b'\xef\xbb\xbf') and b'\r' not in pre and pre.endswith(b'\n')
    originals = csv_rows(pre)
    reg = {r['path']:r for r in originals}
    assert len(reg) == len(originals) == 331
    allocated = defaultdict(list)
    for row in originals:
        for rid in filter(None, row['target_record_ids'].split(';')):
            allocated[rid].append(row['path'])

    scoped = {}
    for line in text(A / 'reconciliation.txt').splitlines():
        owner_match = re.match(r'^(source|market) line \d+: (.+\.md) \[', line)
        if owner_match:
            owner = owner_match[2]
        m = re.match(r'^\s+(Records/.+?\.md) \S+ present/no_row ', line)
        if m:
            assert m[1] not in scoped
            scoped[m[1]] = owner
    archived = json.loads(text(A / 'strict-native.json'))['diagnostics']
    archived_gaps = gap_set(d['message'] for d in archived)
    live_records, live = scan(ROOT)
    live_gaps = gap_set(d.message for d in live)
    assert set(scoped) == archived_gaps == live_gaps and len(live_gaps) == 77
    eligible = eligible_markdown(ROOT)
    assert {p.relative_to(ROOT).as_posix() for p in eligible} - set(reg) == live_gaps
    other = [d for d in live if not d.message.startswith('missing inventory row for ')]
    assert len(other) == 3 and [asdict(d) for d in other] == [d for d in archived if d['field'] != 'path']
    by_path = {r.relative_path:r for r in live_records}
    id_counts = Counter(r.values['record_id'] for r in live_records)
    print('PREIMAGE:', digest(pre), len(pre), 'bytes;', len(originals), 'rows;', dict(Counter(r['migration_status'] for r in originals)))
    print('PREIMAGE FORMAT: UTF-8, no BOM, LF-only, terminal LF')
    print('LIVE VS EVIDENCE: 77 paths match live native scan, eligible Markdown set difference, archived strict report and scoped log')

    checkpoints = {}
    for line in text(S / 'migration.txt').splitlines():
        m = re.match(r'^original (Sources/.+\.md) \S+ \S+ [a-f0-9]{64}$', line)
        if m:
            checkpoint_owner = m[1]
        m = re.match(r'^ allocation (\S+) (ABSENT|Records/.+?\.md) ', line)
        if m:
            assert m[1] not in checkpoints
            checkpoints[m[1]] = (checkpoint_owner, m[2])
    market_history = {p:o for _,p,o in re.findall(r'^(unregistered|absent|registered) (Records/Markets/.+\.md) <- (Markets/.+\.md)$', text(M / 'recovery.txt'), re.M)}
    exact_raw = (S / 'inventory-additions.csv').read_bytes()
    assert digest(exact_raw) == 'b2f7d11abaa7bc0811dab684afc4b30e5c9246df8003ecdc2bbed8d36cd35580'
    exact = {r['path']:(r, ln) for r,ln in zip(csv_rows(exact_raw), exact_raw.splitlines()[1:], strict=True)}
    assert len(exact) == 3 and set(exact) <= live_gaps
    source_model = reg['Records/Sources/source-a832409e-d076-4e76-b571-ad2db3367182.md']
    market_model = reg['Records/Markets/ETFs/concept-1f853308-a183-4b75-a838-907d2e2f34b3.md']
    for model in (source_model, market_model):
        assert (model['disposition'], model['target_record_ids'], model['migration_status']) == ('retain', '', 'migrated')
    assert market_model['links_to_preserve'] == ''

    expected = {}
    lines = []
    owner_audit = ['path\trecord_id\trecord_type\tallocating_note\trow_origin\tlinks_to_preserve\n']
    counts = Counter()
    for path in scoped:  # scoped inventory owner order, then allocator target ID order
        record = by_path[path]
        rid, kind, title = (record.values[k] for k in ('record_id', 'record_type', 'title'))
        p = PurePosixPath(path)
        owner, = allocated[rid]
        assert scoped[path] == owner and (ROOT / owner).is_file()
        assert id_counts[rid] == 1 and p.stem == rid and kind == identity_type(rid)
        assert reg[owner]['disposition'] in {'split', 'merge'} and reg[owner]['migration_status'] == 'pending'
        assert p.parent.as_posix() == 'Records/' + reg[owner]['folder']
        if p.parts[1] == 'Sources':
            assert checkpoints[rid] in {(owner, path), (owner, 'ABSENT')}
            origin = 'source-derived'
            model = source_model
            rationale = f'Typed {kind} allocated by {owner}; register the existing record without changing its scope or grade.'
            link = '[[' + owner.removesuffix('.md') + ']]'
        else:
            assert p.parts[1] == 'Markets' and market_history[path] == owner
            origin = 'market-derived'
            model = market_model
            rationale = f'Typed {kind} allocated by {owner}; register the existing record without changing its fields or routes.'
            link = market_model['links_to_preserve']
        row = dict(path=path, title=title, folder=p.parent.as_posix(), disposition=model['disposition'],
                   target_record_ids=model['target_record_ids'], rationale=rationale, links_to_preserve=link,
                   migration_status=model['migration_status'])
        if path in exact:
            recovered, raw = exact[path]
            assert recovered == row | {'rationale': 'Existing bounded source-chain record; register without changing its scope or grade.'}
            row = recovered
            ln = raw + b'\n'
            origin = 'source-recovered'
        else:
            ln = render(row)
        assert ln.count(b'\n') == 1 and b'\r' not in ln
        expected[path] = row
        lines.append(ln)
        counts[origin] += 1
        owner_audit.append('\t'.join((path, rid, kind, owner, origin, link)) + '\n')
    assert counts == {'source-derived':50,'source-recovered':3,'market-derived':24}

    patch = (b'*** Begin Patch\n*** Update File: ' + TARGET.encode() + b'\n@@\n' +
             b''.join(b' ' + l + b'\n' for l in pre.split(b'\n')[-4:-1]) +
             b''.join(b'+' + l for l in lines) + b'*** End of File\n*** End Patch\n')
    if sys.argv[1:] == ['--verify']:
        assert PATCH.read_bytes() == patch, 'saved patch differs from independently regenerated payload'
    else:
        assert not sys.argv[1:]
        PATCH.write_bytes(patch)
    saved = PATCH.read_bytes()
    post = replay(pre, saved)

    def check_post(candidate):
        post_rows = csv_rows(candidate)
        paths = [r['path'] for r in post_rows]
        if len(paths) != len(set(paths)) or len(paths) != len({p.casefold() for p in paths}):
            raise ValueError('duplicate inventory path')
        if set(paths[len(originals):]) != live_gaps:
            raise ValueError('addition path set differs from exact omissions')
        for row in post_rows[len(originals):]:
            if row != expected[row['path']]:
                raise ValueError('row metadata differs from live identity or allocation')
        if post_rows[:len(originals)] != originals or not candidate.startswith(pre):
            raise ValueError('existing CSV rows, ordering or bytes changed')
        return post_rows

    post_rows = check_post(post)
    assert post == pre + b''.join(lines) and len(post_rows) == 408
    assert {row['path']:row for row in post_rows if not row['path'].startswith('Records/')} == {p:r for p,r in reg.items() if not p.startswith('Records/')}
    for _, raw in exact.values():
        assert (raw + b'\n') in post[len(pre):]
    assert not post.startswith(b'\xef\xbb\xbf') and b'\r' not in post and post.endswith(b'\n')
    print('PATCH SHA256:', digest(saved))
    print('POSTIMAGE:', digest(post), len(post), 'bytes;', len(post_rows), 'rows;', dict(Counter(r['migration_status'] for r in post_rows)))
    print('VERIFIED ADDITIONS:', dict(counts), '; all 331 existing rows byte-identical and in original order')
    print('OWNERS: all unique live allocators match the scoped log and separate historical allocations; Sources owner links, Markets blank link cells')
    print('EXACT RECOVERY: three recovered serialized records match byte-for-byte except CRLF to LF')

    fail_control('ADV-STALE same-length changed preimage bytes', lambda: replay(pre.replace(b'title', b'Title', 1), saved))
    fail_control('ADV-REAPPLY already patched preimage', lambda: replay(post, saved))
    fail_control('ADV-DUP same row count, duplicate path replaces an omission', lambda: check_post(pre + lines[1] + b''.join(lines[1:])))
    fail_control('ADV-PATH same row count, unapproved path replaces an omission', lambda: check_post(pre + lines[0].replace(b'Records/', b'Records/Unexpected/', 1) + b''.join(lines[1:])))
    source_line = next(ln for ln in lines if ln.startswith(b'Records/Sources/'))
    source_path = next(p for p in expected if p.startswith('Records/Sources/'))
    wrong_owner = expected[source_path] | {'links_to_preserve': '[[Sources/Financial ML field notes]]'}
    assert wrong_owner != expected[source_path]
    fail_control('ADV-OWNER correct path, wrong source allocator link', lambda: check_post(post.replace(source_line, render(wrong_owner), 1)))
    market_line = next(ln for ln in lines if ln.startswith(b'Records/Markets/'))
    market_path = next(p for p in expected if p.startswith('Records/Markets/'))
    wrong_lane = expected[market_path] | {'links_to_preserve': '[[' + scoped[market_path].removesuffix('.md') + ']]'}
    fail_control('ADV-LANE source-style backlink injected into market row', lambda: check_post(post.replace(market_line, render(wrong_lane), 1)))
    owner_path = scoped[source_path]
    assert reg[owner_path]['migration_status'] == 'pending'
    fail_control('ADV-STATUS registration used to flip original-note status', lambda: check_post(post.replace(render(reg[owner_path]), render(reg[owner_path] | {'migration_status': 'migrated'}), 1)))

    with TemporaryDirectory(prefix='registration-qa-') as d:
        fixture = Path(d).resolve() / 'Research'
        assert not fixture.is_relative_to(W)
        for source in eligible:
            dest = fixture / source.relative_to(ROOT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(source.read_bytes())
        fixture_inv = fixture / INV.relative_to(ROOT)
        fixture_inv.parent.mkdir(parents=True, exist_ok=True)
        fixture_inv.write_bytes(post)
        after_records, after = scan(fixture)
        assert len(live_records) == len(after_records)
        assert list(after) == other and not gap_set(d.message for d in after)
        assert fixture_inv.read_bytes() == post
    print('NATIVE STRICT: baseline',len(live_records),'records;',len(live),'diagnostics -> fixture',len(after_records),'records;',len(after),'diagnostics')
    for d in after:
        print('UNRELATED RESIDUAL:', d.path, d.field, d.message)
    assert INV.read_bytes() == pre
    print('CANDIDATE CSV unchanged at', PRE)
    print('ALL REGISTRATION CHECKS PASSED')
    if sys.argv[1:] != ['--verify']:
        (E / 'allocation-audit.tsv').write_bytes(''.join(owner_audit).encode('utf-8'))
        (E / 'registration-guard.json').write_bytes((json.dumps(dict(target=TARGET,
            preimage=dict(sha256=PRE, bytes=len(pre), rows=len(originals)),
            postimage=dict(sha256=digest(post), bytes=len(post), rows=len(post_rows)),
            patch=dict(file=PATCH.name, sha256=digest(saved)), added=dict(counts),
            encoding='UTF-8 without BOM; LF; final LF', scope='CSV registration only'), indent=2) + '\n').encode('utf-8'))
        (E / 'fixture-diagnostics.json').write_bytes((json.dumps(dict(records=len(after_records), valid=not after,
            diagnostics=[asdict(d) for d in after]), indent=2) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
