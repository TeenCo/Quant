"""Isolate access and precision controls from global approval diagnostics."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from cli_driver import ResearchLibraryTests, TOOLS, BUILDER, INSTANT, MARKER, COPY

with TemporaryDirectory(prefix='f2-h2h3-controls-') as tmp:
    base = Path(tmp)
    fixture = ResearchLibraryTests()
    fixture.root = base / 'vault'
    fixture.root.mkdir()
    for variant in ('unknown-rights', 'unknown-precision', 'restricted'):
        changes = {'hypothesis': {'research_stage': 'testing'}, 'dataset': {'availability_precision': INSTANT}, 'source_revision': {'export_content': 'permitted'}}
        if variant == 'unknown-rights':
            changes['dataset'].update(access='unknown', rights_basis='unknown', unknowns=['access|unknown|Permission not known.', 'rights_basis|unknown|Permission not known.'])
        elif variant == 'unknown-precision':
            changes['dataset'].update(availability_precision='unknown', unknowns=['availability_precision|unknown|Availability clock not known.'])
        else:
            changes['source_revision'].update(access='restricted', export_content='forbidden_copy', access_limitations=COPY)
        refs = fixture.chain(changes)
        if variant == 'restricted':
            changes['evidence_assessment'] = {'relations': ['assesses|' + refs['claim'], 'supports|' + refs['claim'], 'based_on|' + refs['source_revision']]}
            refs = fixture.chain(changes)
        (fixture.root / 'approval.md').unlink()
        focus = refs['source_revision' if variant == 'restricted' else 'dataset']
        for kind in (('source_revision', 'claim', 'evidence_assessment') if variant == 'restricted' else ('dataset',)):
            out = base / (variant + '-' + kind)
            rid, rev = refs[kind].split('@')
            args = [sys.executable, '-B', str(TOOLS / BUILDER), '--root', str(fixture.root), '--out', str(out), '--record-id', rid, '--revision', rev]
            name = out.name
            print(f'{name} invocation: {subprocess.list2cmdline(args)}', flush=True)
            run = subprocess.run(args, capture_output=True, text=True, check=False, timeout=15)
            packets = list(out.rglob('*.json'))
            print(f'{name} exit={run.returncode}; stdout={run.stdout.strip()!r}; stderr={run.stderr.strip()!r}; artifacts={len(packets)}', flush=True)
            for path in packets:
                text = path.read_text(encoding='utf-8')
                p = json.loads(text)
                snapshots = [s for s in p['snapshots'] if s['record_id']==focus.split('@')[0]]
                print(f'{name} packet=' + json.dumps(dict(focus=focus, focus_snapshots=len(snapshots), focus_fields=[line for s in snapshots for line in s['content'].splitlines() if line.startswith(('availability_precision:', 'retrieved_at:', 'access:'))], focus_edges=[e for e in p['references'] if e['to']==focus], marker_in_packet=MARKER in text, exclusions=p['exclusions'])), flush=True)
print(f'cleanup absent={not base.exists()}: {base}', flush=True)
