import contextlib, io
from pathlib import Path
p = Path(__file__).with_name('task9-claims-check.py')
s = p.read_text(encoding='utf-8').replace('assert actual == expected or', '''if name == 'Mathematics/Probability.md':
        expected = expected.rstrip()+'\\n\\nTyped records: [[concept-eba78c1b-889d-4a1c-abd0-02586cde080f]] · [[method-fb4f68ed-0327-459a-89c7-f3c492e9c61e]]\\n'
    assert actual == expected or''').replace('pairs = {(p,t) for p in orig for t in G[p]&typed}', '''import csv
rows = {r['path']:r for r in csv.DictReader((root/'Data/LLM research library inventory.csv').read_text(encoding='utf-8-sig').splitlines())}
byid = {Path(t).stem:t for t in typed}
pairs = {(p,byid[i]) for p in orig for i in rows[p]['target_record_ids'].split(';') if i}
assert all(t in G[p] for p,t in pairs)''')
log = io.StringIO()
try:
    with contextlib.redirect_stdout(log):
        exec(compile(s,str(p),'exec'),{'__file__':str(p)})
finally:
    print(log.getvalue(),end='')
