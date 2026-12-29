import csv
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import re

root = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research')
file = root / 'Data/LLM research library inventory.csv'
raw = file.read_bytes()
sha = hashlib.sha256(raw).hexdigest()
reader = csv.DictReader(io.StringIO(raw.decode('utf-8'), newline=''), strict=True)
rows = list(reader)
[(line, row)] = [(n,r) for n,r in enumerate(rows,2) if r['path']=='index.md']
field = 'links_to_preserve'
h = json.loads((Path(os.environ['LOCALAPPDATA']) / 'Temp/quant-st_01a241c2-task9-nav/csv-handoff.json').read_bytes())
[p] = [p for p in h['proposed'] if (p['path'],p['field'])==('index.md',field)]
current = row[field].split(';')
product = re.findall(r'\[\[[^\[\]\r\n]+\]\]', (root/'index.md').read_text(encoding='utf-8'))
old = ['[[Machine learning/Supervised learning|Supervised ML: losses, regularization, and target design]]', '[[Machine learning/Sequence models|Sequence models: LSTM equations and temporal alignment]]']
new = [x.replace('Machine learning/', 'Machine Learning/') for x in old] + ['[[Mathematics/Portfolio construction]]']
anchor = '[[Portfolio construction and estimation risk]]'

def check(add):
    for k in old:
        assert current.count(k) == 1 and k not in product, k
    for k in add:
        if k in current or product.count(k) != 1:
            raise ValueError(f'not a unique exact live token: {k}')
        parent = root
        for piece in Path(k[2:-2].split('|',1)[0]+'.md').parts:
            assert piece in {x.name for x in parent.iterdir()}, piece
            parent /= piece
        assert parent.is_file()
    assert product[product.index(anchor)+1] == add[2]
    tokens = current.copy()
    for a,b in zip(old, add[:2], strict=True):
        tokens[tokens.index(a)] = b
    tokens.insert(tokens.index(anchor)+1, add[2])
    return tokens

assert sha == '5ce595c8c185b6a0fc22b2b71e10665a830a2aa625c01b8f919b41419435cfe0'
assert sha != h['csv_sha256'] and row[field] == p['before']
new_tokens = check(new)
assert Counter(new_tokens) == Counter(p['after'].split(';')) and ';'.join(new_tokens) != p['after']
wrong = new.copy()
wrong[0] = new[0].replace('Supervised learning|', 'Unsupervised learning|')
try:
    check(wrong)
except ValueError as result:
    rejected = str(result)
    assert rejected == f'not a unique exact live token: {wrong[0]}'
else:
    raise AssertionError('incorrect target accepted')
assert not (root/'Sources/Bacry Et Al 2015.md').is_file()
assert (root/'Sources/Bacry Mastromatteo Muzy 2015.md').is_file()
assert file.read_bytes() == raw
print(json.dumps(dict(csv_sha=sha, historical_sha=h['csv_sha256'], historical_hash_equal=False, exact_before_cell_equal=True, validated_in_memory=True, incorrect_target_rejected=rejected, live_csv_written=False, row=line, row_count=len(rows), remove=old, add=new, insert_after=anchor, unmatched_live=list((Counter(product)-Counter(new_tokens)).elements()), unmatched_candidate=list((Counter(new_tokens)-Counter(product)).elements())), ensure_ascii=False, indent=2))
