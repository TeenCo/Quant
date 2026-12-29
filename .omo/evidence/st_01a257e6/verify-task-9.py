from collections import Counter
import codecs
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys

A = Path(sys.argv[1])
root = Path('Research')
inventory = root / 'Data/LLM research library inventory.csv'
before = '5ce595c8c185b6a0fc22b2b71e10665a830a2aa625c01b8f919b41419435cfe0'
after = 'cdcaf3276bb8e5bbf444215f673e2ba06e0c2d27f53f87582666321fb1ca7dea'
ml = ('[[Machine Learning/Supervised learning|Supervised ML: losses, regularization, and target design]]',
      '[[Machine Learning/Sequence models|Sequence models: LSTM equations and temporal alignment]]')
anchor = '[[Portfolio construction and estimation risk]]'
portfolio = '[[Mathematics/Portfolio construction]]'
source = '[[Sources/Cboe VIX methodology and data|Cboe VIX methodology and data source assessment]]'

def digest(b):
    return hashlib.sha256(b).hexdigest()

b = inventory.read_bytes()
metrics = (digest(b), len(b), b.startswith((codecs.BOM_UTF8, codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE, codecs.BOM_UTF32_BE)), b.count(b'\r\n'), b.count(b'\r'), b.count(b'\n'))
print('CSV sha256, bytes, BOM, CRLF, CR, LF:', metrics)
assert metrics == (after, 169468, False, 0, 0, 332)
r = csv.DictReader(io.StringIO(b.decode('utf-8'), newline=''), strict=True)
rows = [(r.line_num, d) for d in r]
assert len(rows) == 331 and len({d['path'] for _, d in rows}) == 331
[(n, row)] = [(n, d) for n, d in rows if d['path'] == 'index.md']
field = row['links_to_preserve']
links = field.split(';')
print(f'CSV: {len(rows)} unique paths, index row ends at line {n}, links_to_preserve contains {len(links)} links')

changes = [(t, t.replace('Machine Learning/', 'Machine learning/')) for t in ml]
changes.append((anchor + ';' + portfolio, anchor))
lines = b.splitlines(keepends=True)
assert lines[n - 1].startswith(b'index.md,')
line = lines[n - 1]
old_line, old_field = line, field
for new, old in changes:
    assert old_field.count(new) == 1 and old_line.count(new.encode()) == 1
    old_line = old_line.replace(new.encode(), old.encode(), 1)
    old_field = old_field.replace(new, old, 1)
assert old_field.count(source) == field.count(source) == 1
for new, old in reversed(changes):
    assert old_field.count(old) == 1 and old_line.count(old.encode()) == 1
    old_line = old_line.replace(old.encode(), new.encode(), 1)
    old_field = old_field.replace(old, new, 1)
assert old_line == line and old_field == field
for new, old in changes:
    old_line = old_line.replace(new.encode(), old.encode(), 1)
restored = b''.join(lines[:n - 1] + [old_line] + lines[n:])
print('Inverse three edits SHA256:', digest(restored))
assert digest(restored) == before

index_lines = (root / 'index.md').read_text(encoding='utf-8').splitlines()

def exact_target(token):
    name = token[2:-2].split('|', 1)[0] + '.md'
    p = root
    for segment in name.split('/'):
        matches = [d for d in p.iterdir() if d.name == segment]
        if len(matches) != 1:
            return None
        p = matches[0]
    return p.as_posix() if p.is_file() else None

def link_requirements(tokens):
    return all(tokens.count(t) == 1 for t in (*ml, portfolio, anchor, source)) and tokens[tokens.index(anchor)+1:tokens.index(anchor)+2] == [portfolio]

index_tokens = [t for text in index_lines for t in re.findall(r'\[\[[^\]]+\]\]', text)]
assert link_requirements(links) and link_requirements(index_tokens)
for t in (*ml, portfolio, source):
    [line_no] = [i for i, text in enumerate(index_lines, 1) if t in text]
    target = exact_target(t)
    assert target
    print(f'index.md:{line_no} / CSV:{n}: {t} -> {target}')
assert any(anchor + ' · ' + portfolio in text for text in index_lines)
for new, old in changes[:2]:
    assert old not in links and old not in index_tokens
    assert exact_target(old) is None
    mutated = [old if t == new else t for t in links]
    assert not link_requirements(mutated)
    print(f'Control rejected old casing: {old} (case-exact target absent)')
for surface, tokens in [('index.md', index_tokens), ('CSV', links)]:
    assert not link_requirements([t for t in tokens if t != portfolio])
    print(f'Control rejected missing portfolio link in {surface} although target exists')

inventory_path = 'Data/LLM research library inventory.csv'

def report(p):
    raw = p.read_bytes()
    obj = json.loads(raw)
    ds = obj['diagnostics']
    assert raw and not obj['valid'] and obj['audit_root'] == 'Research' and obj['safety_scope'] == 'global'
    omissions = [d for d in ds if d['path'] == inventory_path and d['field'] == 'path' and d['message'].startswith('missing inventory row for ')]
    locators = [d for d in ds if d['field'] == 'implementation_locator']
    assert len(ds) == 80 and len(omissions) == 77 and len(locators) == 3
    signature = Counter((d['path'], d['record_id'], d['field'], d['message']) for d in ds)
    assert len(signature) == len(ds)
    print(f'{p.as_posix()}: bytes={len(raw)}, sha256={digest(raw)}, selected={len(obj["records"])}, valid={obj["valid"]}, scope={obj["safety_scope"]}, inventory_omissions={len(omissions)}, locator_diagnostics={len(locators)}, other=0')
    return obj, signature, locators, omissions

base_path = Path('C:/Users/Dell/AppData/Local/Temp/quant-st_01a257e2-task9.XWErNb/c3-baseline.json')
external = Path('C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e1/strict-native.json')
base, baseline, locator, omissions = report(base_path)
previous, prev_sig, _, _ = report(external)
assert prev_sig == baseline
folders = ['Mathematics', 'Economics', 'Econometrics', 'Machine Learning']
for name, prefixes in [('task-9-validation.json', [f'Research/{d}' for d in folders]), ('task-9-expanded.json', [f'Research/{d}' for d in folders] + [f'Research/Records/{d}' for d in folders])]:
    obj, sig, _, _ = report(A / name)
    assert sig == baseline and obj['requested_paths'] == prefixes
    projected = [r for r in previous['records'] if any(('Research/' + r['path']).startswith(p + '/') for p in prefixes)]
    assert obj['records'] == projected
    print('Selected by requested folder:', {p: sum(('Research/' + r['path']).startswith(p + '/') for r in obj['records']) for p in prefixes})
    print('Exact diagnostic multiset equals both independent baseline artifacts; 0 added, 0 removed. Exact selected list equals projected full baseline.')
print('Omissions by record lane:', dict(Counter(d['message'].split('/')[1] for d in omissions)))
for d in locator:
    print(f'{d["path"]} [{d["field"]}]: {d["message"]}')
assert inventory.read_bytes() == b
print('Live inventory unchanged while checking; all assertions passed.')
