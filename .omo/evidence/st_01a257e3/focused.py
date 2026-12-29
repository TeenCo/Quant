import csv, json, re, subprocess
from collections import deque, Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
r=Path('Research'); assert Path.cwd().name=='llm-research-library-remediation'
files={p.relative_to(r).as_posix():p for p in r.rglob('*.md') if not {'.obsidian','_generated','Tests'} & set(p.relative_to(r).parts[:-1])}
wiki=re.compile(r'\[\[([^\]\n]+)\]\]')
texts={k:p.read_text(encoding='utf-8-sig') for k,p in files.items()}
def tokens(s):
    if s.startswith('---\n') and '\n---\n' in s:s=s.split('\n---\n',1)[1]
    for m in wiki.finditer(s):
        t=m[1].split('|')[0].split('#')[0].removesuffix('.md')
        hits=[k for k in files if k==t+'.md'] if '/' in t else [k for k in files if Path(k).stem.casefold()==t.casefold()]
        if len(hits)==1:yield hits[0]
g={k:set(tokens(s)) for k,s in texts.items()}
def route(a,b):
    q=deque([(a,)]); seen={a}
    while q:
        path=q.popleft()
        if path[-1]==b:return ' -> '.join(path)
        for target in sorted(g[path[-1]]-seen): seen.add(target); q.append((*path,target))
    return 'NONE'
for x in ('Research/Hypothesis and experiment record templates.md','Research/LLM research record templates.md'):
    print('TEMPLATE', x, 'inbound', [k for k,v in g.items() if x in v], 'outbound', sorted(g[x]))
with (r/'Data/LLM research library inventory.csv').open(encoding='utf-8-sig', newline='') as f:
    for n,row in enumerate(csv.DictReader(f),2):
        if row['disposition']=='merge' and row['path'].startswith('Tools/'):
            for t in row['target_record_ids'].split(';'):
                src='Records/Tools/'+t+'.md'; dest=row['path']
                print('MERGE',n,'return',route(src,dest),'from',src,'to',dest)
p='Data/Data dictionary and provenance card.md'; clocks={}
for i,line in enumerate(texts[p].splitlines(),1):
    m=re.search(r'^\| `([^`]+)` .*?\| (2025-02-12 \d\d:\d\d:\d\d) (UTC|America/New_York) \|',line)
    if m:
        # New York standard time on 2025-02-12 is UTC-05:00.
        stamp=datetime.fromisoformat(m[2]).replace(tzinfo=timezone(timedelta(hours=-5 if m[3]=='America/New_York' else 0))).astimezone(timezone.utc)
        clocks[m[1]]=stamp; print('CLOCK',p,i,m[1],stamp.isoformat())
lag=(clocks['receipt_time']-clocks['publication_time']).total_seconds(); print('receipt minus publication, seconds:',lag)
for k,s in sorted(texts.items()):
    if k.startswith('Research/') and ('template' in k or k.endswith(('Edge validation.md','Overfitting controls.md'))):
        for n,line in enumerate(s.splitlines(),1):
            if re.search(r'null|inconclusive|fictional|failed experiments|no effect|not executable',line,re.I): print('NULL GUIDANCE', k,n,line)
report=json.loads((Path(__file__).parent/'scoped-native.json').read_text(encoding='utf-8'))
print('NATIVE selected',len(report['records']),Counter(p['path'].split('/')[1] for p in report['records']))
print('NATIVE counts',Counter((m[1].split('/')[1] if m[1].startswith('Records/') else m[1].split('/')[0]) if (m:=re.search(r"inventory row for '([^']+)'",d['message'])) else 'NON-INVENTORY' for d in report['diagnostics']))
# Names only; do not open non-document files or any raw/provider payload.
proc=subprocess.run(['git','--no-optional-locks','status','--porcelain=v1','-z','--untracked-files=all','--','Research'],capture_output=True,check=True)
changed=[x.decode('utf-8') for x in proc.stdout.split(b'\0') if x]; print('Changed vault path suffixes',Counter(Path(x[3:]).suffix for x in changed))
for x in changed:
    if Path(x[3:]).suffix not in {'.md','.py'}:print('NON-MD/PY PATH',x)
print('Focused audit exit criterion: negative receipt-publication lag')
raise SystemExit(lag<0)
