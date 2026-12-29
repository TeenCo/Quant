import json
import os
from pathlib import Path
import subprocess
import sys
import time
from collections import Counter

phase = sys.argv[1]
assert phase in {'before', 'after'}
root = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research')
reports = Path(os.environ['LOCALAPPDATA']) / 'Temp' / 'quant-st_01a242e9-index-csv-c18671e2'
if phase == 'before':
    reports.mkdir(exist_ok=False)
report = reports / f'strict-{phase}.json'
assert not report.exists()
cmd = ['py', '-3', '-B', str(root / 'Tools/validate_llm_research_library.py'), '--root', str(root), '--strict', '--report', str(report)]
start = time.perf_counter()
run = subprocess.run(cmd, capture_output=True, text=True)
elapsed = time.perf_counter() - start
value = json.loads(report.read_text(encoding='utf-8'))
issues = value['diagnostics']
linked_issues = [d for d in issues if d['path'] == 'index.md' or (d['path'] == 'Data/LLM research library inventory.csv' and ('index.md' in d['message'] or 'line 313' in d['message']))]
summary = dict(command=cmd, seconds=elapsed, exit=run.returncode, stdout=run.stdout, stderr=run.stderr, report=report.as_posix(), scope=value['safety_scope'], valid=value['valid'], records=len(value['records']), diagnostic_groups=dict(Counter(('missing inventory' if d['message'].startswith('missing inventory row for ') else d['field']) for d in issues)), index_row_diagnostics=linked_issues)
if phase == 'after':
    base = json.loads((reports / 'strict-before.json').read_text(encoding='utf-8'))
    def canonical(ds):
        return Counter(json.dumps(d, sort_keys=True) for d in ds)
    removed = canonical(base['diagnostics']) - canonical(issues)
    added = canonical(issues) - canonical(base['diagnostics'])
    summary.update(removed_diagnostics=list(removed.elements()), added_diagnostics=list(added.elements()))
print(json.dumps(summary, ensure_ascii=True, indent=2))
assert run.returncode == 1 and value['safety_scope'] == 'global' and not value['valid'] and not linked_issues
assert any(d['message'].startswith('missing inventory row for ') for d in issues)
if phase == 'after':
    assert not removed and not added
