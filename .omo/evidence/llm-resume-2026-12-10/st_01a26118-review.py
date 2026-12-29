import csv, sys
from pathlib import Path
R=Path('Research').resolve()
assert R.parent.name=='llm-research-library-remediation'
with (R/'Data/LLM research library inventory.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=[row for row in csv.DictReader(f) if row['path'].startswith('Markets/')]
paths={p.stem:p for p in (R/'Records/Markets').rglob('*.md')}
for row in rows:
    p=R/row['path']; print('ORIGINAL',row['path'],row['migration_status'])
    for i,line in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
        if line and not line.startswith(('- [[Records/', '- [[concept-', '- [[method-', '- [[hypothesis-')): print(i,line)
    for rid in filter(None,row['target_record_ids'].split(';')):
        print('ALLOCATION',rid, paths.get(rid,'ABSENT'))
        if rid not in paths: continue
        for i,line in enumerate(paths[rid].read_text(encoding='utf-8-sig').splitlines(),1):
            if line.partition(':')[0] in ('definition','assumptions','exclusions','scope','universe','inputs','steps','failure_modes','decision_rule_time','data_requirements','availability_constraints','stop_rules','cost_capacity','validation_design') or '[[' in line: print(i,line)
