"""Offline CLI QA. Generates and repins artificial Markdown, without importing product code."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
TOOLS = WORK / 'Research/Tools'
FIX = WORK / 'Research/Tests/fixtures/valid'
CHAIN = json.loads((FIX / 'chain.json').read_text(encoding='utf-8'))
BASE = {k: json.loads(v) for k, v in (line.split(': ', 1) for line in (FIX / 'concept.md').read_text(encoding='utf-8').split('---')[1].strip().splitlines())}
for key in ('definition', 'assumptions', 'exclusions', 'revision_id'):
    del BASE[key]
CLOCK = 'timestamp|2026-10-19T13:45:00Z'
RETRIEVED = '2026-10-21T00:00:00Z'
MARKER = 'ST_01A26110_SYNTHETIC_COPY_SENTINEL'
rows = {}

def sha(data):
    return 'sha256:' + hashlib.sha256(data).hexdigest()

def git(*args):
    return subprocess.check_output(['git', '--no-optional-locks', *args], cwd=WORK)

def state():
    index = Path(os.fsdecode(git('rev-parse', '--path-format=absolute', '--git-path', 'index').strip()))
    status = git('status', '--porcelain=v1', '-z', '--untracked-files=all')
    files = sorted([*TOOLS.glob('*llm*.py'), *FIX.glob('*'), *(FIX.parent.parent.glob('test_llm*.py'))])
    return {'head': git('rev-parse', 'HEAD').decode().strip(), 'status_sha256': sha(status),
            'status_entry_count': len(status.rstrip(b'\0').split(b'\0')), 'index_sha256': sha(index.read_bytes()),
            'staged_paths': git('diff', '--cached', '--name-only', '-z').decode().split('\0')[:-1],
            'scoped_tool_and_test_hashes': {p.relative_to(WORK).as_posix(): sha(p.read_bytes()) for p in files}}

def ident(kind):
    return kind + '-72461310-8aa1-40c1-ad12-b440f991ab2c'

def fixture(root, names, overrides=None, history=False, assess_source=False, anchor_assessment=False):
    root.mkdir(exist_ok=True, parents=True)
    refs, texts = {}, {}
    for spec in CHAIN:
        kind = spec['type']
        if names is not None and kind not in names:
            continue
        values = BASE | {k.removesuffix('[]'): [] if k.endswith('[]') else 'Synthetic QA metadata.' for k in spec['keys'].split()} | spec['overrides']
        values |= {'record_id': ident(kind), 'record_type': kind, 'title': 'QA ' + kind}
        if kind == 'source_revision':
            values['export_content'] = 'permitted'
        if kind == 'dataset':
            values.update(availability_precision=CLOCK, time_semantics='Observation day 2026-10-19; retrieval timestamp is capture only.', advertised_coverage='2026-10-19', acquired_coverage='2026-10-19')
        if kind == 'hypothesis' and history:
            values['research_stage'] = 'evaluated'
        links = spec['relations'] | ({'based_on': ['source_revision']} if (kind == 'evidence_assessment' and assess_source) else {})
        values['relations'] = [f'{rel}|{refs[t]}' for rel, targets in links.items() for t in targets if t in refs]
        if kind == 'approval':
            values['reviewed_revisions'] = sorted(refs.values())
            values['gate_findings'] = [f'{gate}|passed|' + refs['evidence_assessment' if gate == 'signal' and anchor_assessment else 'run_result'] for gate in ('data', 'signal', 'robustness', 'implementation', 'monitoring')]
        values.update((overrides or {}).get(kind, {}))
        if values.get('availability_precision') is None:
            values.pop('availability_precision', None)
        if values.get('export_content') is None:
            values.pop('export_content', None)
        body = f'Synthetic fixture {kind}.\n' + (MARKER + '\n' if values.get('export_content') == 'forbidden_copy' else '')
        text = '---\n' + ''.join(f'{k}: {json.dumps(v)}\n' for k, v in values.items()) + '---\n' + body
        rev = sha(text.encode())
        text = text[:4] + f'revision_id: "{rev}"\n' + text[4:]
        (root / f'{kind}.md').write_text(text, encoding='utf-8', newline='\n')
        refs[kind] = ident(kind) + '@' + rev
        texts[kind] = text
    return refs, texts

def run(case, root, verb, item='', out=None):
    assert root.is_relative_to(scratch)
    if verb == 'validate':
        report = scratch / f'{case}-validator.json'
        cmd = [sys.executable, '-B', str(TOOLS / 'validate_llm_research_library.py'), '--root', str(root), '--report', str(report)]
    else:
        out = out or scratch / f'{case}-out'
        assert out.is_relative_to(scratch)
        cmd = [sys.executable, '-B', str(TOOLS / 'build_llm_research_index.py'), '--root', str(root), '--out', str(out)]
        if item:
            rid, rev = item.split('@', 1)
            cmd += ['--record-id', rid, '--revision', rev]
    before = {p.relative_to(out).as_posix(): sha(p.read_bytes()) for p in out.rglob('*.json')} if out else {}
    p = subprocess.run(cmd, cwd=WORK, env=env, capture_output=True, text=True, timeout=30)
    result = {'argv': cmd, 'exit': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr}
    if verb == 'validate':
        result['report'] = json.loads(report.read_bytes()) if report.exists() else None
    else:
        result['before'] = before
        result['after'] = {p.relative_to(out).as_posix(): sha(p.read_bytes()) for p in out.rglob('*.json')}
        result['manifests'] = {p.relative_to(out).as_posix(): json.loads(p.read_bytes()) for p in out.rglob('*.json')}
        result['marker_in_artifacts'] = any(MARKER.encode() in p.read_bytes() for p in out.rglob('*.json'))
    rows[case] = result

def h1():
    for name, p, outcome, history, anchor in [('H1-boundary', '0.05', 'supportive', False, False), ('H1-honest-history', '0.42', 'null', True, False), ('H1-approved-null', '0.42', 'null', False, False), ('H1-mislabeled-assessment', '0.42', 'supportive', False, True)]:
        root = scratch / name
        refs, texts = fixture(root, None if not history else {s['type'] for s in CHAIN} - {'approval'},
                              {'run_result': {'gate_findings': [f'signal|p_test|primary|{p}|positive'], 'scientific_outcome': outcome}}, history=history, anchor_assessment=anchor)
        run(name, root, 'validate')
        rows[name]['fixture_refs'] = refs
        rows[name]['fixture_inputs'] = {k: texts[k] for k in ('experiment_specification', 'run_result', 'evidence_assessment', 'hypothesis', 'approval') if k in texts}
        if name == 'H1-boundary':
            out = scratch / 'archive-output'
            run('H1-archive-seed', root, 'packet', refs['approval'], out)
            empty = scratch / 'empty-synthetic-vault'
            empty.mkdir()
            run('H1-empty-live-index', empty, 'packet')
            run('H1-archive-only', empty, 'packet', refs['approval'], out)

def h2():
    for mode, fields in [('timestamp', {}), ('date-only', {'availability_precision': 'date_only'}), ('legacy', {'availability_precision': None}), ('retrieval-as-availability', {'availability_precision': 'timestamp|' + RETRIEVED}), ('unknown-rights', {'access': 'unknown', 'rights_basis': 'unknown', 'unknowns': ['access|unknown|QA unknown access.', 'rights_basis|unknown|QA unknown rights.']})]:
        name = 'H2-' + mode
        root = scratch / name
        refs, texts = fixture(root, {'source', 'source_revision', 'dataset', 'variable'}, {'dataset': fields})
        run(name + '-validate', root, 'validate')
        rows[name + '-validate']['dataset_fixture'] = texts['dataset']
        run(name + '-root', root, 'packet', refs['dataset'])
        if mode in {'date-only', 'timestamp'}:
            run(name + '-index', root, 'packet')
            run(name + '-dep', root, 'packet', refs['variable'])
            chain = scratch / (name + '-complete-chain')
            arefs, _ = fixture(chain, None, {'dataset': fields})
            run(name + '-approval-validate', chain, 'validate')
            run(name + '-approval-packet', chain, 'packet', arefs['approval'])
    for label, old, current in [('precise-to-date', CLOCK, 'date_only'), ('date-to-precise', 'date_only', CLOCK), ('legacy-to-precise', None, CLOCK)]:
        root, out = scratch / label, scratch / (label + '-out')
        refs, _ = fixture(root, {'source', 'source_revision', 'dataset'}, {'dataset': {'availability_precision': old}})
        run('H2-' + label + '-seed', root, 'packet', refs['dataset'], out)
        fixture(root, {'source', 'source_revision', 'dataset'}, {'dataset': {'availability_precision': current}})
        run('H2-' + label + '-old', root, 'packet', refs['dataset'], out)

def h3():
    names = {'source', 'source_revision', 'claim', 'evidence_assessment'}
    for mode, fields in [('permitted', {}), ('restricted', {'access': 'restricted'}), ('conflict', {'export_content': 'forbidden_copy'}), ('local-veto', {'access': 'local_only', 'export_content': 'forbidden_copy'}), ('legacy', {'export_content': None})]:
        name = 'H3-' + mode
        root = scratch / name
        refs, texts = fixture(root, names, {'source_revision': fields}, assess_source=True)
        run(name + '-validate', root, 'validate')
        rows[name + '-validate']['fixture_inputs'] = {k: texts[k] for k in ('source_revision', 'claim', 'evidence_assessment')}
        for suffix, kind in [('root','source_revision'), ('explore','claim'), ('strict','evidence_assessment'), ('index','')]:
            run(name + '-' + suffix, root, 'packet', refs[kind] if kind else '')
    for label, old in [('permitted-to-veto', 'permitted'), ('legacy-to-veto', None)]:
        root, out = scratch / label, scratch / (label + '-out')
        refs, _ = fixture(root, names, {'source_revision': {'export_content': old}}, assess_source=True)
        run('H3-' + label + '-seed', root, 'packet', refs['source_revision'], out)
        fixture(root, names, {'source_revision': {'access': 'local_only', 'export_content': 'forbidden_copy'}}, assess_source=True)
        run('H3-' + label + '-old', root, 'packet', refs['source_revision'], out)

before = state()
with tempfile.TemporaryDirectory(prefix='st_01a26110-cli-') as name:
    scratch = Path(name)
    env = os.environ | {'TMP': name, 'TEMP': name, 'TMPDIR': name, 'PYTHONDONTWRITEBYTECODE': '1', 'GIT_OPTIONAL_LOCKS': '0'}
    for group in (h1, h2, h3):
        group()
        (HERE / f'{group.__name__}-cli.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
        print(group.__name__, len(rows), flush=True)
        rows.clear()
    count = sum(1 for p in scratch.rglob('*') if p.is_file())
after = state()
receipt = {'scratch': str(scratch), 'files_under_scratch_before_removal': count, 'scratch_absent_after': not scratch.exists(), 'worktree_probe_equal': before == after, 'before': before, 'after': after}
(HERE / 'cleanup-probe.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print('cleanup:', receipt['scratch_absent_after'], receipt['worktree_probe_equal'], count, flush=True)
