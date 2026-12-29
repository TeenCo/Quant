import csv, sys
from pathlib import Path
r=Path('../quant-wt/llm-research-library-remediation/Research').resolve()
sys.path.insert(0,str(r/'Tools'))
from llm_research_record_format import parse_record
with (r/'Data/LLM research library inventory.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
byid={Path(d['path']).stem:d['path'] for d in rows if d['path'].startswith('Records/')}
pending=[d for d in rows if d['path'].startswith('Sources/') and d['migration_status']=='pending']
assert len(pending)==15
for i,d in enumerate(pending,1):
 print(f'\n=== {i:02} {d["path"]} ===\n{d}')
 print((r/d['path']).read_text(encoding='utf-8-sig'))
 for rid in filter(None,d['target_record_ids'].split(';')):
  q=byid[rid]; rec,errors=parse_record(r/q,r); assert rec and not errors and rec.values['record_id']==rid,(q,errors)
  print(f'\n--- {q} ---\n{(r/q).read_text(encoding="utf-8-sig")}')
