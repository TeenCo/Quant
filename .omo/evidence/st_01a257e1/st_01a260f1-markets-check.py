"""Independent read-only Markets QA; emits all evidence to stdout."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

W = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
R = W / 'Research'
E = Path(__file__).resolve().parent
PREFLIGHT = E / 'st_01a25bd9-preflight-evidence.txt'
PIN = 'a2dc2fd1bdfbdfcb9f26e7455efdd73ec8f59473b5a7230a5187b54a82b76b89'
HEX = r'[0-9a-f]{64}'
WIKI = re.compile(r'\[\[([^|\]\n]+)(?:\|[^\]\n]+)?\]\]')
REV = re.compile(r'(?m)^revision_id: "(sha256:' + HEX + r')"$')
USES = re.compile(r'uses\|(method-[a-f0-9-]+@sha256:' + HEX + r')')
POST_ROW = re.compile(r'(?m)^PATH (Research/.+?\.md) .*?post norm sha256 (' + HEX + r')$')
sha = lambda b: hashlib.sha256(b).hexdigest()
normalize = lambda b: b.decode('utf-8').replace('\r\n', '\n')

def git(*args):
    argv = ['git', '--no-optional-locks', '-C', W.as_posix(), *args]
    print('GIT', json.dumps(argv))
    return subprocess.check_output(argv)

def replace_hunks(text, hunks, reverse=False):
    assert text.endswith('\n') and '\r' not in text
    lines = text[:-1].split('\n')
    cursor = 0
    for old, new in hunks:
        src, dst = (new, old) if reverse else (old, new)
        starts = [i for i in range(len(lines) - len(src) + 1) if lines[i:i+len(src)] == src]
        at, = starts
        assert at >= cursor
        lines[at:at+len(src)] = dst
        cursor = at + len(dst)
    return '\n'.join(lines) + '\n'

def route(source, target):
    dest = (R / (target + '.md')).resolve()
    return dest.is_file() and dest.is_relative_to(R.resolve()) and dest.relative_to(R.resolve()).as_posix() == target + '.md' and source.count('\n') > 0 and WIKI.findall(source).count(target) == 1

def pin_resolves(use, method):
    return use == method.values['record_id'] + '@' + method.revision_id

def main():
    patch = (E / 'markets-remediation.apply_patch').read_bytes()
    historical = (E / 'st_01a25bd9-preimages.py').read_bytes()
    assert sha(patch) == PIN
    print('PATCH', sha(patch), 'HISTORICAL_GUARD', sha(historical))
    parts = re.split(r'(?m)^\*\*\* Update File: (Research/.+?\.md)\n', patch.decode('utf-8'))
    assert len(parts) == 31 and len(set(parts[1::2])) == 15
    assert parts[0] == '*** Begin Patch\n' and parts[-1].endswith('*** End Patch\n')
    parts[-1] = parts[-1].removesuffix('*** End Patch\n')
    paths = parts[1::2]
    sys.path.insert(0, str(R / 'Tools'))
    from llm_research_record_format import parse_record, revision_for, _check_unknown_reasons

    preflight = normalize(PREFLIGHT.read_bytes())
    frozen_pre = {path: h for h, path in re.findall(r'(?m)^(' + HEX + r')  (Research/.+?\.md)$', preflight)}
    assert set(frozen_pre) == set(paths) and preflight.count(PIN) == 2
    frozen_post = dict(POST_ROW.findall(preflight))
    assert not frozen_post or set(frozen_post) == set(paths)
    print('PREFLIGHT', sha(PREFLIGHT.read_bytes()), 'raw preimage digests', len(frozen_pre), 'saved projected digests', len(frozen_post))
    post_log = E / 'markets-live-2026-12-10-postcheck.txt'
    companion = dict(POST_ROW.findall(normalize(post_log.read_bytes()))) if post_log.is_file() else {}
    print('COMPANION POSTCHECK', len(companion), 'digests (not a pre-run baseline)')
    before, after, parsed, staged, pin_expect, sent_expect, route_expect = {}, {}, {}, {}, {}, {}, []
    for p, section in zip(paths, parts[2::2], strict=True):
        fp = W / p
        assert fp.resolve().relative_to(W.resolve()).as_posix() == p
        add, remove, hunks = [], [], []
        assert section.startswith('@@\n')
        for block in section[3:].rstrip('\n').split('\n@@\n'):
            h = block.split('\n')
            assert all(row and row[0] in ' +- ' for row in h)
            hunks.append(([row[1:] for row in h if row[0] != '+'], [row[1:] for row in h if row[0] != '-']))
            add.extend(row[1:] for row in h if row[0] == '+')
            remove.extend(row[1:] for row in h if row[0] == '-')
        route_expect.extend((p, target) for line in add for target in WIKI.findall(line))
        old_pin, new_pin = USES.findall('\n'.join(remove)), USES.findall('\n'.join(add))
        if old_pin or new_pin:
            assert len(old_pin) == len(new_pin) == 1
            pin_expect[p] = old_pin[0], new_pin[0]
        for line in add:
            if line.startswith('unknowns: ') and 'implementation_locator|' in line:
                reason, = json.loads(line.removeprefix('unknowns: '))
                sent_expect[p] = reason
                assert 'unknowns: []' in remove
        raw = fp.read_bytes()
        live = normalize(raw)
        pre = replace_hunks(live, hunks, reverse=True)
        candidates = {'LF': pre.encode(), 'CRLF': pre.replace('\n', '\r\n').encode()}
        eligible_pre = [mode for mode, data in candidates.items() if sha(data) == frozen_pre[p]]
        anchored, = eligible_pre
        projected = replace_hunks(normalize(candidates[anchored]), hunks)
        digest = sha(live.encode())
        expected = frozen_post.get(p, sha(projected.encode()))
        print('DIGEST', digest, 'expected', expected, 'baseline', 'saved-pre-run' if frozen_post else 'reconstructed-guarded-preimage', 'preimage', frozen_pre[p], anchored, 'companion', ('match' if companion.get(p) == digest else 'missing/mismatch'), p)
        assert digest == expected, ('postimage drift', p, digest, expected)
        before[p], after[p] = pre, live
        if p.startswith('Research/Records/'):
            record, issues = parse_record(fp, R)
            assert record is not None and not issues, (p, issues)
            assert record.revision_id == revision_for(live) == REV.search(live)[1]
            assert revision_for(pre) == REV.search(pre)[1]
            parsed[p] = record
            print('PARSE', record.values['record_type'], record.revision_id, p)
    assert len(route_expect) == len(set(route_expect)) == 14
    for p, target in route_expect:
        assert route(after[p], target), (p, target)
        # Same real destination still exists when reading the guarded preimage source.
        assert (R / (target + '.md')).is_file() and not route(before[p], target), (p, target)
        print('ROUTE', p, '->', 'Research/' + target + '.md', 'live=resolved guarded-preimage=absent')
    by_id = {r.values['record_id']: (p, r) for p, r in parsed.items()}
    assert len(by_id) == len(parsed) == 8 and len(pin_expect) == 4
    for p, (old, new) in pin_expect.items():
        record = parsed[p]
        assert record.values['record_type'] == 'hypothesis'
        actual, = [ref for relation, ref in record.references if relation == 'uses']
        mp, method = by_id[new.split('@')[0]]
        assert method.values['record_type'] == 'method'
        assert method.values['record_id'] + '@' + REV.search(before[mp])[1] == old
        assert actual == new and pin_resolves(actual, method) and old not in after[p]
        assert not pin_resolves(old, method)
        print('EXACT PIN', p, old, '->', actual, 'stale-control=rejected')
    assert len(sent_expect) == 3
    for p, reason in sent_expect.items():
        vals = parsed[p].values
        assert vals['record_type'] == 'method' and vals['implementation_locator'] == 'not_applicable'
        assert [x for x in vals['unknowns'] if x.startswith('implementation_locator|')] == [reason]
        assert reason.startswith('implementation_locator|not_applicable|') and reason.split('|', 2)[2].strip()
        for reasons, expected_issue in [([], ('implementation_locator', 'not_applicable requires one matching unknowns reason')), ([reason, reason], ('unknowns', 'multiple reasons for field implementation_locator'))]:
            hits = []
            _check_unknown_reasons(dict(vals, unknowns=reasons), 'method', lambda f, m: hits.append((f, m)))
            assert hits == [expected_issue], (p, hits)
            print('SENTINEL NEGATIVE', p, json.dumps(hits))
        print('SENTINEL', p, reason)
    print('HEAD', git('rev-parse', 'HEAD').decode().strip())
    staged_all = git('diff', '--cached', '--name-status', '--no-renames', '-z').decode('utf-8').split('\0')
    assert staged_all.pop() == ''
    staged = dict((path, status) for status, path in zip(staged_all[::2], staged_all[1::2], strict=True))
    scoped = {p: staged[p] for p in paths if p in staged}
    print('INDEX total', len(staged), 'in patch scope', len(scoped), 'scoped entries', json.dumps(scoped), 'all entries', json.dumps(staged))
    assert not scoped
    print('COMPLETE: 15 normalized postimages, 14 routes, 8 records, 4 exact pins, 3 locator sentinels, index checked')

if __name__ == '__main__':
    main()
