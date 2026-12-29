"""Rebuild the candidate twice and prepare a Markdown + packet only QA copy."""
import csv, hashlib, json, shutil, subprocess, sys
from pathlib import Path
from collections import Counter

out = Path(__file__).resolve().parent
base = out.parents[3]
vault = base.parent / 'quant-wt/llm-research-library-remediation/Research'
canonical = vault / '_generated/llm_research_library'
packet, = (canonical / 'packets').glob('*.json')
data = json.loads(packet.read_bytes())
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def protected():
    return {name: digest(base / 'Research/.obsidian' / name)
            for name in ['graph.json', 'workspace.json']}

before = protected()
inventory = list(csv.DictReader((vault / 'Data/LLM research library inventory.csv').open(encoding='utf-8-sig')))
paths = {row['path'] for row in inventory}
actual = {p.relative_to(vault).as_posix() for p in vault.rglob('*.md')
          if not set(p.relative_to(vault).parts) & {'Tests', '_generated', '.obsidian'}}
assert len(paths) == len(inventory) and paths == actual, paths ^ actual
print(Counter(row['migration_status'] for row in inventory), list(data), flush=True)

print({k:str(v)[:140] for k,v in data.items()},flush=True)
report=json.loads((out/'strict.json').read_bytes())
assert report['valid'] and not report['diagnostics']
pins={r['record_id']:r['revision_id'] for r in report['records']}
rid='hypothesis-f054b03c-5f70-45ac-b4b7-527c7d835dbc'
assert data['caveats'] and not data['exclusions']
checks={}
for name in ['a','b']:
    dest=out/name
    cmd=[sys.executable,'-B',str(vault/'Tools/build_llm_research_index.py'),'--root',str(vault),'--out',str(dest)]
    for args,src in [([],canonical/'index.json'),(['--record-id',rid,'--revision',pins[rid]],packet)]:
        subprocess.run(cmd+args,check=True)
        built=dest/src.relative_to(canonical)
        print(built,built.exists(),flush=True)
        assert digest(built)==digest(src)
        checks[str(built.relative_to(out))]=digest(built)
stage=out/'Obsidian-QA'
stage.mkdir()
for rel in sorted(paths | {packet.relative_to(vault).as_posix()}):
    target=stage/rel
    target.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(vault/rel,target)
files={p.relative_to(stage).as_posix():digest(p) for p in stage.rglob('*') if p.is_file()}
assert set(files)==paths | {packet.relative_to(vault).as_posix()}
assert all(digest(vault/k)==h for k,h in files.items())
assert protected()==before
receipt=dict(records=len(pins),status=Counter(r['migration_status'] for r in inventory),builds=checks,protected_before=before,protected_after=protected(),stage=files)
(out/'receipt.json').write_text(json.dumps(receipt,indent=2))
print(len(files),len(pins))
