from pathlib import Path

where = Path(__file__).resolve().parent
baseline = where.parent / 'run-controls.py'
exec(compile(baseline.read_text(encoding='utf-8').split('\nbefore = state()')[0], str(baseline), 'exec'))
HERE = where
actual_run = subprocess.run

def traced(argv, **kwargs):
    print(json.dumps({'cwd': str(kwargs['cwd']), 'argv': argv}), flush=True)
    return actual_run(argv, **kwargs)

subprocess.run = traced
before = state()
with tempfile.TemporaryDirectory(prefix='st_01a2622a-', dir=HERE) as tmp:
    scratch = Path(tmp)
    env = os.environ | {'TMP': tmp, 'TEMP': tmp, 'TMPDIR': tmp, 'PYTHONDONTWRITEBYTECODE': '1', 'GIT_OPTIONAL_LOCKS': '0'}
    for group in (h1, h2, h3):
        group()
        (HERE / f'{group.__name__}-cli.json').open('x', encoding='utf-8').write(json.dumps(rows, indent=2) + '\n')
        rows.clear()
    count = sum(p.is_file() for p in scratch.rglob('*'))
after = state()
receipt = {'scratch': str(scratch), 'files_before_cleanup': count, 'scratch_absent_after': not scratch.exists(), 'worktree_probe_equal': before == after, 'before': before, 'after': after}
(HERE / 'cleanup.json').open('x', encoding='utf-8').write(json.dumps(receipt, indent=2) + '\n')
print('cleanup', receipt['scratch_absent_after'], receipt['worktree_probe_equal'], count)
