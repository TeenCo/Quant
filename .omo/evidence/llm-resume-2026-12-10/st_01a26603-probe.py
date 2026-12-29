from pathlib import Path
import ast,json,re,subprocess,sys
E=Path(__file__).parent
W=Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
sys.path.insert(0,str(W/'Research/Tools'))
from llm_research_record_format import revision_for
spec=next(ast.literal_eval(n.value) for n in ast.parse((E/'task13-workspace-patch.py').read_text(encoding='utf8')).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='spec')
paths=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--','Research'],cwd=W).decode().split('\0')))
notes={p:(W/p).read_text(encoding='utf8') for p in paths if p.endswith('.md') and (W/p).is_file()}
receipts={n:json.loads((E/(n+'-strict.json')).read_text(encoding='utf8')) for n in ('workspace-caveats','task9-integrated')}
for n,r in receipts.items(): print(n,r['requested_paths'],r['safety_scope'],len(r['records']),r['valid'],r['diagnostics'])
expected={r['path']:r['revision_id'] for r in receipts['workspace-caveats']['records']}
ids={Path(p).stem:p for p in notes if p.startswith('Research/Records/Markets/')}
selected={next(i for i in ids if '-'+s+'-' in i):text for s,text in spec.items()}
pins=[]
for p,text in notes.items():
 for m in re.finditer(r'((?:concept|method|hypothesis)-[a-f0-9-]{36})@(sha256:[a-f0-9]{64})',text):
  if m[1] in selected:
   assert m[2]==expected[ids[m[1]][9:]]==revision_for(notes[ids[m[1]]]), (p,m[0])
   pins.append((p,m[0])); print('PIN',p,m[0])
assert len(pins)==6
changed=set(ids[i] for i in selected)|{p for p,_ in pins}
for p in sorted(changed):
 text=notes[p]; h=revision_for(text)
 assert h==expected[p[9:]] and f'revision_id: "{h}"' in text,p
 caveat=selected.get(Path(p).stem)
 assert caveat is None or '\n## Standalone safeguard\n\n'+caveat+'\n' in text,p
 print('RECORD',p,'|',caveat or 'pin-only dependent')
assert len(changed)==11
for p,n in [('Mathematics/Statistics.md',3),('Mathematics/Calculus and optimization.md',40),('Econometrics/Causal inference.md',22),('Machine Learning/Reinforcement learning.md',30)]:
 print('FOUNDATION',p,n,notes['Research/'+p].splitlines()[n-1])
