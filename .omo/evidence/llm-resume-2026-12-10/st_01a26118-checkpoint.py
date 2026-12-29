import csv, hashlib, re, subprocess, sys
from pathlib import Path
R=Path('Research').resolve(); assert R.parent.name=='llm-research-library-remediation'
sys.path.insert(0,str(R/'Tools'))
from llm_research_record_format import parse_record,revision_for
with (R/'Data/LLM research library inventory.csv').open(encoding='utf-8-sig',newline='') as f: rows={r['path']:r for r in csv.DictReader(f)}
for stem in sys.argv[1:]:
    owner='Markets/'+stem+'.md'; note=(R/owner).read_text(encoding='utf-8'); ids=rows[owner]['target_record_ids'].split(';'); assert len(ids)==3
    git=subprocess.check_output(['git','--no-optional-locks','show','HEAD:Research/'+owner]).decode().replace('\r\n','\n'); assert git.rstrip('\n')==note.partition('\n## Typed library records')[0].rstrip('\n')
    pins=set()
    for rid in ids:
        p=R/'Records/Markets'/f'{rid}.md'; text=p.read_text(encoding='utf-8'); rec,d=parse_record(p,R); assert not d,d
        assert rec.values['record_id']==rid and revision_for(text)==rec.revision_id
        assert f'[[{owner[:-3]}]]' in text and f'[[Records/Markets/{rid}|' in note
        assert all(ref in pins for _,ref in rec.references); pins.add(rid+'@'+rec.revision_id)
        assert rec.values['status']=='draft' and (not rid.startswith('hypothesis-') or rec.values['research_stage']=='proposed')
        print('VERIFIED',owner,p.relative_to(R).as_posix(),rec.revision_id,hashlib.sha256(p.read_bytes()).hexdigest(),rec.references)
        if rid.startswith('concept-3247'): assert hashlib.sha256(p.read_bytes()).hexdigest()=='a36490b3a2ac72f2478e80a72db5200854fc2cd8f8efa2446aab7d0e0de5e7e9'
    print('PASS preserved original; 3 exact IDs, revision pins and reciprocal routes',owner)
