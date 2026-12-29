import csv
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys

assert sys.argv[1:] == ['--apply']
root = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research')
file = root / 'Data/LLM research library inventory.csv'
index = root / 'index.md'
temp = Path(os.environ['LOCALAPPDATA']) / 'Temp'
raw = file.read_bytes()
index_raw = index.read_bytes()
hash_bytes = lambda b: hashlib.sha256(b).hexdigest()
assert hash_bytes(raw) == '5ce595c8c185b6a0fc22b2b71e10665a830a2aa625c01b8f919b41419435cfe0', 'CSV changed after initial observation: possible overlap; stop'
assert hash_bytes(index_raw) == '65cef5f600a647df07363a50e90a25b2d6c16eea44f8e05e6af7442a08fe2711', 'index changed after initial observation; stop'
field = 'links_to_preserve'
[row] = [r for r in csv.DictReader(io.StringIO(raw.decode('utf-8'), newline=''), strict=True) if r['path'] == 'index.md']
h = json.loads((temp / 'quant-st_01a241c2-task9-nav/csv-handoff.json').read_bytes())
[p] = [p for p in h['proposed'] if (p['path'], p['field']) == ('index.md', field)]
final = json.loads((temp / 'quant-st_01a242e8-task9-nav/verified.json').read_bytes())['index']
old = row[field].split(';')
product = re.findall(r'\[\[[^\[\]\r\n]+\]\]', index_raw.decode('utf-8'))
expected_old = ['[[Machine learning/Supervised learning|Supervised ML: losses, regularization, and target design]]', '[[Machine learning/Sequence models|Sequence models: LSTM equations and temporal alignment]]']
expected_new = [v.replace('Machine learning/', 'Machine Learning/') for v in expected_old] + ['[[Mathematics/Portfolio construction]]']
assert expected_old == final['stale_task9_csv_links'] and expected_new == final['present_in_index'] == final['csv_changes_remaining']
anchor = '[[Portfolio construction and estimation risk]]'
assert row[field] == p['before'] and hash_bytes(raw) != h['csv_sha256'] and h['applied_to_product_csv'] is False

def merge(replacements):
    for k in expected_old:
        assert old.count(k) == 1 and k not in product, k
    for k in replacements:
        assert k not in old and product.count(k) == 1, f'not a unique exact live token: {k}'
        target = k[2:-2].split('|', 1)[0]
        path = Path(target + '.md')
        for piece in path.parts:
            assert piece in {p.name for p in root.joinpath(*path.parts[:path.parts.index(piece)]).iterdir()}, target
        assert (root / path).is_file(), target
    assert old.count(anchor) == product.count(anchor) == 1
    assert product[product.index(anchor) + 1] == replacements[2]
    candidate = old.copy()
    for a, b in zip(expected_old, replacements[:2], strict=True):
        candidate[candidate.index(a)] = b
    candidate.insert(candidate.index(anchor) + 1, replacements[2])
    return candidate

wrong = expected_new.copy()
wrong[0] = expected_new[0].replace('Supervised learning|', 'Unsupervised learning|')
try:
    merge(wrong)
except AssertionError as e:
    rejected = str(e)
    assert rejected == f'not a unique exact live token: {wrong[0]}'
else:
    raise AssertionError('wrong target accepted')
candidate = merge(expected_new)
assert ';'.join(candidate) == p['after'], 'live-derived minimal delta differs from prior proposal'
assert (root / 'Sources/Bacry Mastromatteo Muzy 2015.md').is_file() and not (root / 'Sources/Bacry Et Al 2015.md').is_file()
old_bytes = row[field].encode('utf-8')
new_bytes = ';'.join(candidate).encode('utf-8')
assert b'"' not in old_bytes and b'"' not in new_bytes and raw.count(old_bytes) == 1
updated = raw.replace(old_bytes, new_bytes, 1)
snapshot = temp / 'quant-st_01a242e9-index-csv-c18671e2' / 'csv-before.snapshot'
with snapshot.open('xb') as f:
    f.write(raw)
assert file.read_bytes() == raw and index.read_bytes() == index_raw, 'inputs drifted during validation; do not apply'
file.write_bytes(updated)
assert file.read_bytes() == updated
print(json.dumps(dict(historical_whole_file_rejected=True, historical_sha=h['csv_sha256'], before_sha=hash_bytes(raw), after_sha=hash_bytes(updated), scoped_before_matches_handoff=True, old_proposal_is_not_exact_live_index=(candidate != product), bad_candidate=wrong[0], rejected=rejected, removals=expected_old, additions=expected_new, insertion_after=anchor, snapshot=snapshot.as_posix()), indent=2, ensure_ascii=True))
