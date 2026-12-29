from contextlib import redirect_stdout
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sys

here = Path(__file__).resolve().parent
with (here / 'reconciliation.txt').open('w', encoding='utf-8') as report, redirect_stdout(report):
    sys.argv = [str(here / 'reconcile.py'), str(here / 'strict-native.json')]
    state = runpy.run_path(sys.argv[0], run_name='__main__')
    root = state['root']
    from validate_llm_research_library import eligible_markdown
    eligible = eligible_markdown(root)
    by_name = defaultdict(list)
    for path in eligible:
        by_name[path.stem.casefold()].append(path.relative_to(root).as_posix())
    checked = Counter()
    for line in (here / 'reconciliation.txt').read_text(encoding='utf-8').splitlines() if False else ():
        pass
    route, read, raw = (state[k] for k in ('route', 'read', 'raw'))
    for row in raw:
        owner = row['path']
        if owner not in state['source_owners'] and not (owner.startswith('Markets/') and owner.count('/') == 2):
            continue
        ids = row['target_record_ids'].split(';') if row['target_record_ids'] else []
        pairs = [(owner, target) for rid in ids for target in state['index'][rid]]
        if owner.startswith('Markets/') and not ids:
            pairs.extend((owner, child) for child in state['histowners'] if Path(child).parent == Path(owner).parent)
        for source, target in pairs:
            for start, end in [(source, target), (target, source)]:
                if route(read(root/start), end) == 'short':
                    matches = by_name[Path(end).stem.casefold()]
                    checked['unique' if matches == [end] else 'ambiguous'] += 1
                    if matches != [end]: print('AMBIGUOUS', start, end, matches)
    print('SHORT BASENAME ROUTES', checked)
    native = state['report']
    assert state['missing_inventory'] <= state['diagnostic_gaps']
    assert len(state['market_hist']) == 30
    assert all(state['source_count'][k] == 0 and state['market_count'][k] == 0 for k in ('missing/no_row','missing/CSV_only'))
    print('RECONCILIATION CHECKS COMPLETED')
