from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys

E = Path(__file__).resolve().parent
ROOT = Path(r'C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research')
CSV = 'Data/LLM research library inventory.csv'
CODEX = Path.home() / 'AppData/Roaming/npm/node_modules/@openai/codex/node_modules/@openai/codex-win32-x64/vendor/x86_64-pc-windows-msvc/bin/codex.exe'
sys.path.insert(0, str(ROOT / 'Tools'))
from llm_research_record_format import parse_record, revision_for
from validate_llm_research_library import eligible_markdown, scan


def save(name, text):
    (E / name).write_bytes(text.encode('utf-8'))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decode(data):
    return data.decode('utf-8').replace('\r\n', '\n')


def body(text):
    return text.split('\n---\n', 1)[-1]


def links(text):
    return [m.split('|', 1)[0].split('#', 1)[0].strip().removesuffix('.md') for m in re.findall(r'(?<!!)\[\[([^\]\n]+)\]\]', text)]


def route(text, owner):
    targets = links(text)
    stem = owner.removesuffix('.md')
    if stem in targets:
        return 'exact'
    if stem.rsplit('/', 1)[-1] in targets:
        return 'short'
    return 'missing'


def revision(text, digest):
    return re.sub(r'^revision_id: "sha256:[0-9a-f]{64}"$', f'revision_id: "{digest}"', text, count=1, flags=re.M)


def diagnostic_counts(problems):
    return dict(Counter(d.field for d in problems))


def main():
    observed = decode((E.parent / 'st_01a257e1/reconciliation.txt').read_bytes())
    section = {}
    owner = None
    for line in observed.splitlines():
        m = re.match(r'^source line \d+: (Sources/.+\.md) \[', line)
        if m:
            owner = m[1]
            section[owner] = {}
        m = re.match(r'^\s+(Records/\S+\.md) \S+ \S+ forward=(\w+) return=(\w+) parse=ok$', line)
        if owner and m:
            section[owner][m[1]] = (m[2], m[3])
    assert len(section) == 21 and sum(map(len, section.values())) == 78
    archived = {path: (owner, fwd, ret) for owner, routes in section.items() for path, (fwd, ret) in routes.items()}
    assert len(archived) == 78

    eligible = eligible_markdown(ROOT)
    originals = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in eligible}
    texts = {p: decode(b) for p, b in originals.items()}
    inventory = (ROOT / CSV).read_bytes()
    rows = {r['path']: r for r in csv.DictReader(decode(inventory).splitlines())}
    baseline, diags = scan(ROOT, strict=True)
    by_id = {r.values['record_id']: r for r in baseline}
    by_path = {r.relative_path: r for r in baseline}
    assert len(baseline) == len(by_id) == len(by_path)
    missing = {}
    for owner, expected in section.items():
        paths = {by_id[i].relative_path for i in rows[owner]['target_record_ids'].split(';') if i}
        assert paths == set(expected), (owner, paths, expected)
        for p, (fwd, ret) in expected.items():
            rec, problems = parse_record(ROOT / p, ROOT)
            assert not problems and rec.values['record_id'] == Path(p).stem, (p, problems)
            assert (route(body(texts[owner]), p), route(body(texts[p]), owner)) == (fwd, ret), (owner, p)
            if fwd == 'short':
                assert sum(Path(path).stem.casefold() == Path(p).stem.casefold() for path in originals) == 1
            if ret == 'short':
                assert sum(Path(path).stem.casefold() == Path(owner).stem.casefold() for path in originals) == 1
            if ret == 'missing':
                missing[p] = owner
    assert len(missing) == 43
    print(f'LIVE: {len(section)} source notes, {len(archived)} allocations, {len(missing)} missing returns on {len(set(missing.values()))} notes; inventory SHA-256 {sha(inventory)}')

    additions = {p: f'[[{owner.removesuffix(".md")}|Originating vault note]].' for p, owner in missing.items()}
    assert all(texts[p].endswith('\n') and not texts[p].endswith('\n\n') for p in additions)
    old_refs = {f'{r.values["record_id"]}@{r.revision_id}': r.relative_path for r in baseline}
    fields = ('relations', 'reviewed_revisions')
    tokens = {}
    for r in baseline:
        tokens[r.relative_path] = {t.rsplit('|', 1)[-1] for field in fields for t in r.values.get(field, []) if t.rsplit('|', 1)[-1] in old_refs}
    dependents = defaultdict(set)
    for p, refs in tokens.items():
        for ref in refs:
            dependents[old_refs[ref]].add(p)
    closure = set(additions)
    while extra := set().union(*(dependents[p] for p in closure)) - closure:
        closure.update(extra)
    kinds = defaultdict(list)
    after, repins, new_refs = {}, {}, {}
    in_progress = set()

    def rewrite(p):
        if p in after:
            return
        assert p not in in_progress, f'pin cycle {p}'
        in_progress.add(p)
        text = texts[p]
        changes = {}
        for ref in sorted(tokens[p]):
            q = old_refs[ref]
            if q in closure:
                rewrite(q)
                changes[ref] = new_refs[q]
        for before, updated in changes.items():
            def swap(m):
                return m[0].replace(before + '"', updated + '"')
            text = re.sub(r'^(?:relations|reviewed_revisions): .+$', swap, text, flags=re.M)
            assert before not in '\n'.join(line for line in text.splitlines() if line.startswith(('relations: ', 'reviewed_revisions: ')))
        if p in additions:
            text += '\n' + additions[p] + '\n'
        digest = revision_for(text)
        rec = by_path[p]
        assert digest and digest != rec.revision_id
        after[p] = revision(text, digest)
        new_refs[p] = f'{rec.values["record_id"]}@{digest}'
        repins[p] = changes
        kinds[rec.values['record_type']].append(p)
        in_progress.remove(p)

    for p in sorted(closure):
        rewrite(p)
    extra = set(after) - set(additions)
    outside = sorted(p for p in after if not p.startswith('Records/Sources/'))
    old_changed = {ref for ref, p in old_refs.items() if p in after}
    old_pin_pattern = re.compile('|'.join(map(re.escape, sorted(old_changed))))
    residual = [(p, sorted(set(old_pin_pattern.findall(after.get(p, text))))) for p, text in texts.items() if old_pin_pattern.search(after.get(p, text))]
    print(f'PIN CLOSURE: {len(after)} changed record digests; {sum(map(len, repins.values()))} inbound field references (unique per file); {len(extra)} repin-only files; outside Records/Sources: {outside}; residual exact strings in eligible Markdown: {residual}')
    assert not residual

    # Use whole-record context in each hunk so drift cannot silently invalidate a precomputed digest.
    patch_lines = ['*** Begin Patch']
    for p, text in sorted(after.items()):
        previous = texts[p].split('\n')[:-1]
        updated = text.split('\n')[:-1]
        assert text.endswith('\n') and texts[p].endswith('\n')
        patch_lines.extend([f'*** Update File: Research/{p}', '@@'])
        for old, new in zip(previous, updated):
            if old == new:
                patch_lines.append(' ' + old)
            else:
                patch_lines.extend(['-' + old, '+' + new])
        patch_lines.extend('+' + ln for ln in updated[len(previous):])
        patch_lines.append('*** End of File')
    patch_lines.append('*** End Patch')
    payload = '\n'.join(patch_lines) + '\n'
    save('source-return-links.apply_patch', payload)
    print(f'PAYLOAD SHA-256 {sha(payload.encode("utf-8"))}')

    with TemporaryDirectory(dir=E) as sandbox:
        work = Path(sandbox)
        test_root = work / 'Research'
        for p, b in {**originals, CSV: inventory}.items():
            dest = test_root / p
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(b)
        base_copy, base_diags = scan(test_root, strict=True)
        assert len(base_copy) == len(baseline) and base_diags == diags
        save('baseline-diagnostics.json', json.dumps([asdict(d) for d in diags], indent=2) + '\n')
        print(f'STRICT BASELINE: {len(baseline)} records; {len(diags)} diagnostics {diagnostic_counts(diags)}')

        def native(patch):
            return subprocess.run([str(CODEX), '--codex-run-as-apply-patch', patch], cwd=work, capture_output=True, text=True, encoding='utf-8', timeout=30)

        # Changed early hunk, with a valid new digest before attempting the patch.
        p = sorted(after)[0]
        drift = texts[p].replace('title: ', 'title: ', 1) + '\nQA synthetic drift.\n'
        drift = revision(drift, revision_for(drift))
        (test_root / p).write_bytes(drift.encode('utf-8'))
        result = native(payload)
        print(f'DRIFT CONTROL native exit={result.returncode}: {result.stderr.strip() or result.stdout.strip()}')
        assert result.returncode != 0 and Path(p).name in (result.stdout + result.stderr), result
        assert all((test_root / q).read_bytes() == (drift.encode('utf-8') if q == p else b) for q, b in originals.items())
        (test_root / p).write_bytes(originals[p])

        result = native(payload)
        save('native-apply.txt', f'exit={result.returncode}\n{result.stdout}{result.stderr}')
        assert result.returncode == 0, result
        seen_changed = {p for p, b in originals.items() if (test_root / p).read_bytes() != b}
        assert seen_changed == set(after) and (test_root / CSV).read_bytes() == inventory
        assert {p.relative_to(test_root).as_posix() for p in test_root.rglob('*') if p.is_file()} == set(originals) | {CSV}
        for p, expected_text in after.items():
            assert decode((test_root / p).read_bytes()) == expected_text
            assert body(expected_text) == body(texts[p]) + ('\n' + additions[p] + '\n' if p in additions else '')
            rec, problems = parse_record(test_root / p, test_root)
            assert not problems and rec.revision_id == new_refs[p].split('@', 1)[1], (p, problems)
            assert {k: v for k, v in rec.values.items() if k not in fields + ('revision_id',)} == {k: v for k, v in by_path[p].values.items() if k not in fields + ('revision_id',)}
            for f in fields:
                assert rec.values.get(f, []) == [t[:len(t) - len(t.rsplit('|', 1)[-1])] + repins[p].get(t.rsplit('|', 1)[-1], t.rsplit('|', 1)[-1]) for t in by_path[p].values.get(f, [])]

        results = []
        def check_routes(allow_missing=()):
            missing_now = set()
            for p, (owner, fwd, ret) in sorted(archived.items()):
                target = decode((test_root / p).read_bytes())
                expected = 'exact' if p in additions else ret
                observed = route(body(target), owner)
                assert (test_root / owner).is_file() and route(body(decode((test_root / owner).read_bytes())), p) == fwd
                if expected != observed:
                    assert expected == 'exact' and observed == 'missing'
                    missing_now.add(p)
                if p in additions and p not in allow_missing:
                    assert links(body(target)).count(owner.removesuffix('.md')) == 1
                if not allow_missing:
                    results.append((p, owner, fwd, ret, observed))
            assert missing_now == set(allow_missing)

        check_routes()
        post, post_diags = scan(test_root, strict=True)
        save('patched-diagnostics.json', json.dumps([asdict(d) for d in post_diags], indent=2) + '\n')
        assert post_diags == diags and len(post) == len(baseline)
        print(f'PATCHED: native exit=0; 43/43 direct exact returns, 35 other return routes preserved; {len(post_diags)} strict diagnostics exactly unchanged {diagnostic_counts(post_diags)}')
        print(f'UNCHANGED CSV: {sha((test_root / CSV).read_bytes())}; byte-identical with baseline')

        # On the actual patched surface, remove one link and prove the route check detects it.
        p = next(p for p in sorted(additions) if dependents[p])
        record_path = test_root / p
        saved = record_path.read_bytes()
        record_path.write_bytes(after[p].removesuffix('\n' + additions[p] + '\n').encode('utf-8'))
        check_routes(allow_missing=(p,))
        print(f'OMITTED LINK CONTROL: exactly one missing return detected: {p} -> {missing[p]}')
        record_path.write_bytes(saved)

        # Backlink-only controls put the actual added line into the baseline record.
        p = next(p for p in sorted(additions) if dependents[p])
        record_path = test_root / p
        for q in after:
            (test_root / q).write_bytes(originals[q])
        bare = texts[p] + '\n' + additions[p] + '\n'
        record_path.write_bytes(bare.encode('utf-8'))
        _, errs = parse_record(record_path, test_root)
        assert [d.field for d in errs] == ['revision_id'] and 'content digest mismatch' in errs[0].message
        print(f'DIGEST CONTROL: Markdown-only change rejected on {p}; {errs[0].message}')
        record_path.write_bytes(revision(bare, revision_for(bare)).encode('utf-8'))
        _, stale = scan(test_root, strict=True)
        old = next(ref for ref, q in old_refs.items() if q == p)
        direct_stale = [d for d in stale if d.message == f'stale_revision: unresolved {old}']
        assert {d.path for d in direct_stale} == dependents[p] and direct_stale
        print(f'STALE PIN CONTROL: rehash alone leaves {len(direct_stale)} stale pin diagnostics: {[d.path for d in direct_stale]}')

    assert all((ROOT / p).read_bytes() == b for p, b in originals.items())
    assert {p.relative_to(ROOT).as_posix() for p in eligible_markdown(ROOT)} == set(originals)
    assert (ROOT / CSV).read_bytes() == inventory
    print(f'LIVE READ-ONLY CHECK: {len(originals)} eligible Markdown preimages and CSV byte-identical from start to finish')
    source_revisions = [r for r in baseline if r.values['record_type'] == 'source_revision']
    assert len(source_revisions) == 19 and all(r.relative_path in archived for r in source_revisions)
    print(f'LIVE SOURCE REVISIONS: {len(source_revisions)}, all status draft; existing declarations {Counter(str(r.values.get("export_content", "absent")) for r in source_revisions)}')
    assert all(r.values['status'] == 'draft' for r in source_revisions)
    save('routes.tsv', 'record\towner\tforward\tbefore\tafter\n' + '\n'.join('\t'.join(row) for row in results) + '\n')
    save('repins.json', json.dumps({p: {'old': by_path[p].revision_id, 'new': new_refs[p].split('@', 1)[1], 'link_owner': missing.get(p), 'pin_replacements': repins[p]} for p in sorted(after)}, indent=2) + '\n')
    save('authored-review-index.tsv', 'file\tsource note\taccess\tstatus\texport_content\tsha256\n' + '\n'.join('\t'.join([r.relative_path, archived[r.relative_path][0], str(r.values['access']), str(r.values['status']), str(r.values.get('export_content', '(absent)')), sha(originals[r.relative_path])]) for r in source_revisions) + '\n')


if __name__ == '__main__':
    main()
