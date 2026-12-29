import csv
import hashlib
import io
import json
import re
from pathlib import Path
from collections import Counter

root = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research')
file = root / 'Data/LLM research library inventory.csv'
index = root / 'index.md'
handoff = Path('C:/Users/Dell/AppData/Local/Temp/quant-st_01a241c2-task9-nav/csv-handoff.json')
raw = file.read_bytes()
reader = csv.DictReader(io.StringIO(raw.decode('utf-8'), newline=''), strict=True)
rows = list(reader)
ix = [(n, r) for n, r in enumerate(rows, 2) if r['path'] == 'index.md']
assert len(ix) == 1, ix
number, row = ix[0]
field = 'links_to_preserve'
h = json.loads(handoff.read_text(encoding='utf-8'))
[p] = [p for p in h['proposed'] if p['path'] == 'index.md' and p['field'] == field]
current = row[field].split(';')
product = re.findall(r'\[\[[^\[\]\r\n]+\]\]', index.read_text(encoding='utf-8'))
new = p['after'].split(';')
sha = hashlib.sha256(raw).hexdigest()
print(json.dumps(dict(sha=sha, historical_sha=h['csv_sha256'], index_sha=hashlib.sha256(index.read_bytes()).hexdigest(), rows=len(rows), row_number=number, before_matches_handoff=row[field]==p['before'], after_equals_product=new==product, counts=[len(current),len(product),len(new)], product_minus_current=list((Counter(product)-Counter(current)).elements()), current_minus_product=list((Counter(current)-Counter(product)).elements()), product_minus_handoff_after=list((Counter(product)-Counter(new)).elements()), handoff_after_minus_product=list((Counter(new)-Counter(product)).elements()), row_without_links={k:v for k,v in row.items() if k!=field}, workflow_links=[re.findall(r'\[\[[^\[\]]*Market data[^\[\]]*\]\]', r[field]) for r in rows if r['path']=='Research/Research workflow.md'], raw_len=len(raw), crlf=raw.count(b'\r\n'), lf=raw.count(b'\n')), ensure_ascii=True, indent=2))
