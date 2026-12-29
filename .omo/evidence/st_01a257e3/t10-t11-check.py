import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from t10_t11_revisions import ROOT, CONCEPT, METHOD, DATASET, revision_for, revisions
from validate_llm_research_library import eligible_markdown, scan

INDEX = 'index.md'
CARD = 'Data/Data dictionary and provenance card.md'
INVENTORY = ROOT / 'Data/LLM research library inventory.csv'
TEMPLATES = ['Research/Hypothesis and experiment record templates.md', 'Research/LLM research record templates.md']
SPLITS = [(CONCEPT, 'Engineering/Manifests tracking security and licensing.md'), (DATASET, 'Tools/Run LSE daily series sync.md')]
base = Path(__file__).parent
inv_before = hashlib.sha256(INVENTORY.read_bytes()).hexdigest()
files = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in eligible_markdown(ROOT)}
text = {k: v.decode('utf-8-sig').replace('\r\n', '\n') for k, v in files.items()}
old, new = dict(text), dict(text)

# Apply the delivered payload, not a separately reconstructed proposed edit.
payload = (base / 't10-t11-narrow.apply_patch').read_text(encoding='utf-8').splitlines()
assert payload[0] == '*** Begin Patch' and payload[-1] == '*** End Patch'
paths = []
for block in '\n'.join(payload[1:-1]).split('*** Update File: ')[1:]:
    path, *hunks = block.split('\n@@\n')
    assert path.startswith('Research/')
    p = path.removeprefix('Research/')
    paths.append(p)
    for h in hunks:
        lines = h.splitlines()
        assert all(l and l[0] in ' +-' for l in lines)
        src = '\n'.join(l[1:] for l in lines if not l.startswith('+'))
        dst = '\n'.join(l[1:] for l in lines if not l.startswith('-'))
        assert new[p].count(src) == 1, (p, src)
        new[p] = new[p].replace(src, dst, 1)
assert set(paths) == {INDEX, CARD, CONCEPT, METHOD, DATASET} and len(paths) == 5
print('PAYLOAD', len(paths), 'Markdown updates, all contexts match uniquely:', ', '.join(paths))


def links(document, keys):
    if document.startswith('---\n'):
        document = document.split('\n---\n', 1)[1]
    for raw in re.findall(r'\[\[([^\]\n]+)\]\]', document):
        target = raw.split('|', 1)[0].split('#', 1)[0].removesuffix('.md')
        hits = [p for p in keys if p.casefold() == (target + '.md').casefold()] if '/' in target else [p for p in keys if Path(p).stem.casefold() == target.casefold()]
        if len(hits) == 1:
            yield hits[0]


g0, g1 = [{k: set(links(s, docs)) for k, s in docs.items()} for docs in (old, new)]
for t in TEMPLATES:
    a, b = [[p for p, targets in graph.items() if t in targets] for graph in (g0, g1)]
    assert a == [] and b == [INDEX] and old[t] == new[t]
    print('T10', t, 'inbound before=', a, 'after=', b, 'original unchanged')
for typed, source in SPLITS:
    assert typed in g0[source] and typed in g1[source]
    assert source not in g0[typed] and source in g1[typed]
    print('T11', typed, 'direct backlink before=False after=True:', source, '(forward retained)')


def check_clock(label, document):
    # February 12, 2025 is in New York standard time (UTC-05:00).
    zones = {'UTC': timezone.utc, 'America/New_York': timezone(-timedelta(hours=5))}
    v = {name: datetime.fromisoformat(stamp).replace(tzinfo=zones[zone]).astimezone(timezone.utc)
         for name, stamp, zone in re.findall(r'^\| `([^`]+)` \| [^|]+\| (2025-02-12 \d\d:\d\d:\d\d) (UTC|America/New_York) \|', document, re.M)}
    event, pub, receipt, ready, cutoff = [v[k + '_time'] for k in ('event', 'publication', 'receipt', 'processing', 'decision')]
    order = event <= pub <= receipt <= ready
    eligible = order and ready <= cutoff
    print('CLOCK', label, {k: stamp.isoformat() for k, stamp in v.items()}, 'chronology=', order, 'receipt_minus_publication_s=', (receipt-pub).total_seconds(), 'ready_minus_cutoff_s=', (ready-cutoff).total_seconds(), 'eligible=', eligible)
    return order, eligible


assert check_clock('before', old[CARD]) == (False, False)
assert check_clock('after', new[CARD]) == (True, False)
revisions()
for p in (CONCEPT, DATASET, METHOD):
    assert f'revision_id: "{revision_for(new[p])}"' in new[p]
    ident = Path(p).stem
    pattern = re.compile(re.escape(ident) + r'@sha256:[a-f0-9]{64}')
    hits = [[(k, m) for k, s in docs.items() for m in pattern.findall(s)] for docs in (old, new)]
    expected = [[(METHOD, ident + '@' + revision_for(docs[p]))] if p == CONCEPT else [] for docs in (old, new)]
    assert hits == expected, hits
    print('EXACT REFERENCES', ident, 'before=', hits[0], 'after=', hits[1])


real_read = Path.read_bytes

def validate(overrides):
    def read(path):
        if path in overrides:
            return overrides[path].encode('utf-8')
        return real_read(path)
    with patch.object(Path, 'read_bytes', read):
        records, diagnostics = scan(ROOT, strict=True)
    return records, diagnostics


baseline_records, baseline = validate({})
overlay = {ROOT / p: new[p] for p in paths}
post_records, post = validate(overlay)
assert len(baseline_records) == len(post_records)
assert baseline == post
assert not any(d.path in paths or any(repr(p) in d.message for p in paths) for d in post)
prior = json.loads((base / 'scoped-native.json').read_text(encoding='utf-8'))
from dataclasses import asdict
print('STRICT native scan records=', len(post_records), 'global diagnostics before=', len(baseline), 'after=', len(post), 'exact diagnostic equality=True; prior diagnostic list equals current=', prior['diagnostics'] == [asdict(d) for d in post])
errors = validate({**overlay, ROOT / METHOD: old[METHOD]})[1]
added = [d for d in errors if d not in post]
assert len(added) == 1 and added[0].path == METHOD and added[0].field == 'relations' and 'stale_revision:' in added[0].message
print('NEGATIVE original method pin against patched concept:', added[0])
assert inv_before == hashlib.sha256(INVENTORY.read_bytes()).hexdigest()
assert all((ROOT / p).read_bytes() == files[p] for p in paths)
print('READ ONLY: candidate edited-path and inventory bytes unchanged; inventory SHA256', inv_before)
print('PASS: all focused checks')
