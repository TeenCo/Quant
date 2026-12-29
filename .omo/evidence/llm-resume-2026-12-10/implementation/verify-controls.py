"""Replay the exact baseline driver against the candidate using preserved synthetic archives."""
import json
from pathlib import Path
from types import FunctionType

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / 'run-controls.py'
# Load the original independent fixture/CLI implementation, stopping before its runner.
source, runner = ORIGINAL.read_text(encoding='utf-8').split('\nbefore = state()\n', 1)
ns = {'__file__': str(Path(__file__).resolve())}
exec(compile(source, str(ORIGINAL), 'exec'), ns)
original_run: FunctionType = ns['run']
seeds = {'H2-date-to-precise': 'h2', 'H2-legacy-to-precise': 'h2', 'H3-legacy-to-veto': 'h3'}


def run(case: str, root: Path, verb: str, item: str = '', out: Path | None = None) -> None:
    """Retain the real denied seed invocation, then preload its original verified bytes for fallback."""
    original_run(case, root, verb, item, out)
    stem, _, suffix = case.rpartition('-')
    if suffix != 'seed' or stem not in seeds:
        return
    assert out is not None and ns['rows'][case]['exit'] == 1 and not ns['rows'][case]['after']
    artifact = HERE.parent / (seeds[stem] + '-cli.json')
    row = json.loads(artifact.read_bytes())[case]
    for name, manifest in row['manifests'].items():
        path = out / name
        assert path.is_relative_to(ns['scratch']) and manifest['roots'] == [item]
        data = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
        assert ns['sha'](data) == row['after'][name]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        ns['rows'][case]['prepatch_seed'] = {'artifact': str(artifact), 'case': case, 'path': name, 'verified_hash': row['after'][name]}


ns['run'] = run
exec(compile('before = state()\n' + runner, str(ORIGINAL), 'exec'), ns)
