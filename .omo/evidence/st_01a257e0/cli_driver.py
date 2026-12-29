"""Evidence-only runner. All product invocations use a temporary synthetic vault."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys

WORK = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
TOOLS = WORK / 'Research/Tools'
TESTS = WORK / 'Research/Tests'
sys.path.insert(0, str(TESTS))
from test_llm_research_library import ResearchLibraryTests

MARKER = 'SYNTHETIC-COPY-MARKER'
COPY = ['Copy exceeds permission: ' + MARKER]
DATE = 'Availability only known by calendar date: 2026-10-20.'
INSTANT = 'timestamp|2026-10-20T12:34:56Z'
RETRIEVED = '2026-10-21T00:00:00Z'
BUILDER = 'build_llm_research_index.py'
VALIDATOR = 'validate_llm_research_library.py'

def log(s):
    print(s, flush=True)

def git(*args):
    return subprocess.check_output(['git', '--no-optional-locks', '-C', str(WORK), *args])

def fingerprint():
    files = [TOOLS / name for name in (BUILDER, VALIDATOR, 'llm_research_record_format.py')]
    files += [TESTS / name for name in ('test_llm_packet_builder.py', 'test_llm_research_library.py', 'fixtures/valid/chain.json')]
    return {p.relative_to(WORK).as_posix(): sha256(p.read_bytes()).hexdigest() for p in files}

def main():
    head = git('rev-parse', 'HEAD').decode().strip()
    gitargs = ('status', '--porcelain=v1', '-z', '--untracked-files=all')
    status = git(*gitargs)
    hashes = fingerprint()
    log('worktree=' + str(WORK) + ' HEAD=' + head)
    log('before sha256=' + json.dumps(hashes, sort_keys=True))
    with TemporaryDirectory(prefix='f2-h2h3-st01a257e0-') as tmp:
        sandbox = Path(tmp)
        fixture = ResearchLibraryTests()
        fixture.root = sandbox / 'vault'
        fixture.root.mkdir()

        def chain(dataset=None, source=None, based_on_source=False):
            changes = {'dataset': dataset or {}, 'source_revision': source or {}}
            if based_on_source:
                refs = fixture.chain(changes)
                changes['evidence_assessment'] = {'relations': [
                    'assesses|' + refs['claim'], 'supports|' + refs['claim'], 'based_on|' + refs['source_revision']]}
            return fixture.chain(changes)

        def invoke(label, argv):
            command = [sys.executable, '-B', *map(str, argv)]
            log(f'{label} invocation: {subprocess.list2cmdline(command)}')
            run = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
            log(f'{label} exit={run.returncode}; stdout={run.stdout.strip()!r}; stderr={run.stderr.strip()!r}')

        def build(label, ref='', focus='', out=None):
            out = out if out is not None else sandbox / label
            args = [TOOLS / BUILDER, '--root', fixture.root, '--out', out]
            if ref:
                rid, rev = ref.split('@')
                args += ['--record-id', rid, '--revision', rev]
            before = {p: sha256(p.read_bytes()).hexdigest() for p in out.rglob('*.json')}
            invoke(label, args)
            after = {p: sha256(p.read_bytes()).hexdigest() for p in out.rglob('*.json')}
            log(f'{label} JSON artifacts before={len(before)} after={len(after)} preexisting_unchanged={all(after.get(p)==h for p,h in before.items())}')
            for path in sorted(after):
                text = path.read_text(encoding='utf-8')
                packet = json.loads(text)
                content = [snap['content'] for snap in packet['snapshots'] if snap['record_id'] == focus.split('@')[0]]
                fields = sorted(line for record in content for line in record.splitlines() if line.split(':',1)[0] in {'access','rights_basis','retrieved_at','availability_precision','export_content','time_semantics','advertised_coverage','acquired_coverage'})
                edges = [[r['relation'], r['status'], r['to']] for r in packet['references'] if r['to']==focus]
                log(f'{label} packet=' + json.dumps(dict(path=str(path.relative_to(out)), content_sha256=after[path], roots=packet['roots'], focus=focus, focus_snapshot_count=len(content), focus_fields=fields, focus_edges=edges, exclusions=packet['exclusions'], marker_in_packet=MARKER in text), sort_keys=True))
            return out

        def validate(label, focus):
            dest = sandbox / (label + '.json')
            invoke(label, [TOOLS / VALIDATOR, '--root', fixture.root, '--strict', '--report', dest])
            report = json.loads(dest.read_text(encoding='utf-8'))
            log(f'{label} report=' + json.dumps(dict(valid=report['valid'], focus=[r for r in report['records'] if r['record_id']==focus.split('@')[0]], diagnostics=report['diagnostics'], marker_in_report=MARKER in dest.read_text(encoding='utf-8')), sort_keys=True))

        refs = chain({'time_semantics': DATE}, {'access_limitations': COPY})
        build('H2-legacy-root', refs['dataset'], refs['dataset'])
        legacy_src = refs['source_revision']
        legacy_out = build('H3-prose-root', legacy_src, legacy_src)
        date = {'availability_precision': 'date_only', 'time_semantics': DATE}
        refs = chain(date, {'export_content': 'permitted'})
        old_dataset = refs['dataset']
        validate('H2-date-validator', old_dataset)
        date_out = build('H2-date-root', old_dataset, old_dataset)
        build('H2-date-index', focus=old_dataset)
        build('H2-date-exploratory', refs['claim'], old_dataset)
        build('H2-date-strict', refs['evidence_assessment'], old_dataset)
        build('H2-date-approval', refs['approval'], old_dataset)
        precise = {'availability_precision': INSTANT, 'time_semantics': 'One availability instant.'}
        refs = chain(precise, {'export_content': 'permitted'})
        precise_dataset = refs['dataset']
        precise_out = build('H2-timestamp-root', precise_dataset, precise_dataset)
        build('H2-date-archive', old_dataset, old_dataset, date_out)
        chain(date, {'export_content': 'permitted'})
        build('H2-current-date-override', precise_dataset, precise_dataset, precise_out)
        for label, changes in [('H2-timestamp-date-token', {'availability_precision': 'timestamp|2026-10-20', 'time_semantics': DATE}),
                               ('H2-timestamp-retrieval-alias', {'availability_precision': 'timestamp|' + RETRIEVED}),
                               ('H2-unknown-rights', precise | {'access': 'unknown', 'rights_basis': 'unknown', 'unknowns': ['access|unknown|Permission not known.', 'rights_basis|unknown|Permission not known.']})]:
            refs = chain(changes, {'export_content': 'permitted'})
            build(label, refs['dataset'], refs['dataset'])

        refs = chain(precise, {'export_content': 'permitted', 'review_depth': 'metadata'}, True)
        old_src = refs['source_revision']
        src_out = build('H3-metadata-root', old_src, old_src)
        for access in ('shareable', 'local_only', 'restricted'):
            refs = chain(precise, {'export_content': 'forbidden_copy', 'access': access, 'access_limitations': COPY}, True)
            source = refs['source_revision']
            if access != 'restricted':
                validate('H3-' + access + '-validator', source)
            for kind in ('source_revision', 'claim', 'evidence_assessment'):
                build(f'H3-{access}-{kind}', refs[kind], source)
            if access != 'restricted':
                build('H3-current-' + access + '-override', old_src, old_src, src_out)
            if access == 'local_only':
                build('H3-legacy-archive', legacy_src, legacy_src, legacy_out)
                build('H3-local_only-index', focus=source)
                build('H3-local_only-approval', refs['approval'], source)
        for filename in ('test_llm_research_library.py', 'test_llm_packet_builder.py'):
            invoke(filename, ['-m', 'unittest', 'discover', '-s', TESTS, '-p', filename, '-q'])
    log(f'cleanup absent={not sandbox.exists()}: {sandbox}')
    log(f'worktree SHA-256 receipt unchanged={hashes == fingerprint()}; HEAD unchanged={head == git("rev-parse", "HEAD").decode().strip()}; git status unchanged={status == git(*gitargs)}')

if __name__ == '__main__':
    main()
