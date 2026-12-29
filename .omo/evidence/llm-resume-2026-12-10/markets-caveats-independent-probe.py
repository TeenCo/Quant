from hashlib import sha256
from pathlib import Path
import json
import sys
from unittest.mock import patch

E = Path(__file__).resolve().parent
R = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research')
sys.path.insert(0, str(R / 'Tools'))
from llm_research_record_format import parse_record
from validate_llm_research_library import scan

pairs = [('execution','d64beaec-5878-442e-bfd1-0e74d3a0022e','f8f9d4a0-f91a-44f3-9fca-87b9139b74a5','Execution costs and market impact','Impact curve and capacity sensitivity'),('microstructure','895d8fe3-c5c5-4bf3-8133-3a7724e2410a','ca0ba6f9-37ef-45c9-a4d5-110087114f29','Market microstructure','Queue and adverse-selection tradeoff'),('book','85316cff-ee43-44dc-af81-02b6474047be','9ef8aaef-4b56-49e6-80b7-66c2e98630ed','Order book data and event-time reconstruction','Latency alignment'),('flow','977e3a0f-673e-4752-b545-47f0de2bec3a','6a3e07f5-41ea-40a8-8776-56f56b39a801','Order flow and event models','Practical fit/evaluation checklist')]
reports = [json.loads((E / name).read_text(encoding='utf-8-sig')) for name in ('markets-registration-strict.json', 'markets-caveats-strict.json')]
indices = [{r['record_id']: r['revision_id'] for r in report['records']} for report in reports]
print('Coordinator diagnostics:', reports[1]['diagnostics'])
records, issues = scan(R, strict=True)
print('Independent strict:', len(records), 'records, diagnostics:', issues)
assert not issues and not reports[1]['diagnostics']

def canonical(text):
    lines = text.replace('\r\n','\n').split('\n')
    own, = [i for i in range(1,lines.index('---',1)) if lines[i].startswith('revision_id:')]
    return 'sha256:' + sha256('\n'.join(lines[:own] + lines[own+1:]).encode()).hexdigest()

for label, mid, hid, owner, heading in pairs:
    print('\nCASE', label)
    mid, hid = 'method-'+mid, 'hypothesis-'+hid
    m, h = (R / 'Records/Markets' / (rid+'.md') for rid in (mid,hid))
    source = (R / 'Markets' / (owner+'.md')).read_text(encoding='utf-8').splitlines()
    at, = [i for i,line in enumerate(source) if line.startswith('#') and line.lstrip('# ').strip() == heading]
    print('Original:', owner+'.md:'+str(at+1))
    print(source[at]); print('\n'.join(source[at+1:next((i for i in range(at+1,len(source)) if source[i].startswith('#')),len(source))]).strip())
    for p in (m,h):
        rec, ds = parse_record(p,R)
        assert rec and not ds, ds
        text = p.read_bytes().decode('utf-8')
        assert rec.values['record_id'] == p.stem and rec.values['record_type'] == p.stem.split('-')[0]
        assert canonical(text) == rec.revision_id == rec.values['revision_id'] == indices[1][p.stem]
        print(rec.relative_path, rec.revision_id)
        if p == m:
            for field in ('assumptions','steps','failure_modes','validation_checks'):
                print(field, rec.values[field])
            current = rec.revision_id
        else:
            print('relations', rec.references)
            assert [pin for rel,pin in rec.references if pin.split('@')[0] == mid] == [mid+'@'+current]
    historical = indices[0][mid]
    assert historical != current
    good = mid+'@'+current
    bad = mid+'@'+historical
    assert text.count(good) == text.count(rec.revision_id) == 1
    changed = text.replace(good, bad)
    changed = changed.replace(rec.revision_id, canonical(changed))
    original_reader = Path.read_bytes
    with patch.object(Path,'read_bytes',lambda p: changed.encode() if p == h else original_reader(p)):
        _, ds = scan(R, strict=True)
    print('Historical control:', ds)
    assert len(ds) == 1 and ds[0].path == rec.relative_path and ds[0].field == 'relations' and ds[0].message == 'stale_revision: unresolved '+bad, ds
print('\nPASS: 8 current digests, 4 exact pins, 4 historical controls')
