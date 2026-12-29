import csv, hashlib, json, re, subprocess, sys
from collections import Counter, defaultdict, deque
from pathlib import Path

root = Path('Research')
assert root.is_dir() and Path.cwd().name == 'llm-research-library-remediation'
evidence = Path(__file__).resolve().parent
original_dirs = {'Research', 'Data', 'Engineering', 'Tools'}
inv = 'Data/LLM research library inventory.csv'
def git(*args):
    return subprocess.run(['git','--no-optional-locks',*args], check=True, capture_output=True).stdout

def csvrows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def lane(path):
    p = path.split('/')
    folder = p[1] if len(p)>2 and p[0]=='Records' else p[0]
    return '10' if folder=='Research' else '11' if folder in original_dirs else 'other'

files = {p.relative_to(root).as_posix(): p for p in root.rglob('*.md') if not {'.obsidian','_generated','Tests'} & set(p.relative_to(root).parts[:-1])}
text = {k:p.read_text(encoding='utf-8-sig') for k,p in files.items()}
rows = defaultdict(list)
for line,row in enumerate(csvrows(root/inv),2):
    rows[row['path']].append((line,row))
head = set(git('ls-tree','-r','--name-only','-z','HEAD','--','Research/Research','Research/Data','Research/Engineering','Research/Tools').decode().split('\0'))
report = json.loads((evidence/'scoped-native.json').read_text(encoding='utf-8'))
ids = defaultdict(list)
all_allocations = defaultdict(set)
for r in report['records']:
    ids[r['record_id']].append(r)
for path, entries in rows.items():
    for _,row in entries:
        for id_ in row['target_record_ids'].split(';'):
            if id_.strip(): all_allocations[id_.strip()].add(path)

wiki = re.compile(r'\[\[([^\]\n]+)\]\]')
md = re.compile(r'(?<!!)\[[^\[\]\n]+\]\(([^)\s]+)\)')
stems = defaultdict(list)
for k in files: stems[Path(k).stem.casefold()].append(k)

def resolve(token, source):
    path=token.split('|',1)[0].split('#',1)[0].strip()
    if not path: return [source]
    if '/' not in path: return stems[re.sub(r'\.md$','',path).casefold()]
    path=path.removesuffix('.md')+'.md'
    return [path] if path in files else []

def links(s):
    return [(i,m.group(1)) for i,line in enumerate(s.splitlines(),1) for m in wiki.finditer(line)]

def body(s):
    return s.split('\n---\n',1)[1] if s.startswith('---\n') and '\n---\n' in s else s

def field(s,k):
    m=re.search(r'^'+k+r': (.*)$',s,re.M)
    if not m: return None
    try: return json.loads(m[1])
    except ValueError: return m[1]

graph={k:{dest for _,w in links(body(s)) for dest in resolve(w,k) if len(resolve(w,k))==1} for k,s in text.items()}
parent={'index.md':None}; q=deque(parent)
while q:
    k=q.popleft()
    for dest in sorted(graph[k]):
        if dest not in parent: parent[dest]=k; q.append(dest)

def route(k):
    if k not in parent: return 'NO INDEX ROUTE'
    r = [k]
    while parent[r[-1]] is not None: r.append(parent[r[-1]])
    return ' -> '.join(reversed(r))

print('HEAD',git('rev-parse','HEAD').decode().strip())
start=git('diff','--cached','--name-only','-z')
print('Staged at audit start:',len(start.split(b'\0'))-1)
counts=Counter(); issues=defaultdict(list)
def issue(path,problem):
    issues[lane(path)].append((path,problem))
    print('FINDING',path,problem)

def audit_links(path,s,kind):
    for i,token in links(s):
        result=resolve(token,path)
        if len(result)!=1: issue(path,f'{kind}:{i} [[{token}]] resolves to {result}')

for k in sorted(p.removeprefix('Research/') for p in head if p.endswith('.md') and p.removeprefix('Research/') not in files):
    issue(k,'tracked HEAD Markdown missing')
originals=sorted(k for k in files if k.split('/')[0] in original_dirs)
for k in originals:
    task=lane(k); counts[task,'original']+=1
    if len(rows[k])!=1:
        issue(k,f'expected one inventory row; got {rows[k]}')
        continue
    line,r=rows[k][0]; disp=r['disposition']; status=r['migration_status']; counts[task,disp,status]+=1
    print(f'T{task} CSV:{line} {disp}/{status} {k}; {route(k)}')
    if r['folder']!=str(Path(k).parent).replace('\\','/') or not r['title'] or not r['rationale']:
        issue(k,f'row {line} missing/mismatched folder/title/rationale')
    if disp not in {'retain','refresh','split','merge'} or status not in {'migrated','blocked'}:
        issue(k,f'row {line} unexpected disposition/status: {disp}/{status}')
    if k not in parent: issue(k,'no index wiki route')
    targets=[x.strip() for x in r['target_record_ids'].split(';') if x.strip()]
    if bool(targets)!=(disp in {'split','merge'}): issue(k,f'row {line} disposition/target mismatch')
    for id_ in targets:
        counts[task,'allocation_reference']+=1
        found=ids[id_]
        if len(found)!=1: issue(k,f'row {line} unresolved/nonunique allocation {id_}: {found}'); continue
        record=found[0]; dest=record['path']
        if Path(dest).stem!=id_ or field(text[dest],'record_id')!=id_ or field(text[dest],'revision_id')!=record['revision_id'] or field(text[dest],'record_type')!=record['record_type'] or not id_.startswith(record['record_type']+'-'):
            issue(k,f'identity/revision mismatch {record}')
        if len(rows[dest])!=1: issue(k,f'target {dest}: inventory row count {len(rows[dest])}')
        if dest not in graph[k]: issue(k,f'missing direct forward link to {dest}')
        # Merged original is a retained wrapper; route from canonical method may be via its owning overview.
        via=sorted(graph[dest] & {x for x in graph if k in graph[x]})
        if k not in graph[dest] and (disp!='merge' or not via): issue(k,f'missing return link from {dest}; one-hop intermediary: {via}')
        print('  ',dest,record['revision_id'],'forward=',dest in graph[k],'return=', 'direct' if k in graph[dest] else via)
    if disp=='merge':
        loc=root/k.removesuffix('.md')
        if not loc.is_file() or loc.name not in text[k]: issue(k,f'missing original script locator {loc}')
    if 'Research/'+k in head:
        counts[task,'HEAD_original']+=1
        old=git('show','HEAD:Research/'+k).decode('utf-8-sig').replace('\r\n','\n').rstrip()
        expected=old.replace('[[Markets/Market data|data]]','[[Research/Market data|data]]') if k=='Research/Research workflow.md' else old
        if text[k].rstrip().startswith(expected): counts[task,'HEAD_prefix_preserved']+=1
        else:
            from difflib import unified_diff
            prefix=text[k].split('\n## Library records',1)[0]
            delta=list(unified_diff(expected.splitlines(),prefix.rstrip().splitlines(),n=1))
            print('PRESERVATION_DELTA',k,'\n'+'\n'.join(delta))
    audit_links(k,text[k],'Markdown')
    for col in ('links_to_preserve','rationale'):
        audit_links(k,r[col],f'CSV row {line} {col}')
    # Preserved-link tokens must also exist in the original (a wrapper's self link is inventory-only).
    for _,token in links(r['links_to_preserve']):
        if '[['+token+']]' not in text[k] and resolve(token,k)!=[k]:
            if not any(dest in graph[k] for dest in resolve(token,k)):
                issue(k,f'CSV row {line} no corresponding Markdown route for [[{token}]]')

for k, s in text.items():
    if k.startswith('Records/') and lane(k)!='other':
        audit_links(k,s,'Markdown')
        if len(rows[k])!=1: issue(k,f'expected one typed inventory row; got {rows[k]}')
        for line,r in rows[k]:
            for col in ('rationale','links_to_preserve'): audit_links(k,r[col],f'CSV row {line} {col}')
        if not all_allocations[field(s,'record_id')]: issue(k,'typed note has no allocated original')
        counts[lane(k),'typed',field(s,'record_type'),field(s,'status')]+=1
        kind=field(s,'record_type')
        if kind in {'hypothesis','experiment_specification','claim','run_result','approval','dataset','variable','transformation'}:
            keys=['status','origin','research_stage','specification_state','relations','falsifier','selection_controls','exposure_history','holdout_policy','costs','cost_capacity','decision_gates','falsifier_equivalence','claim_state','scientific_outcome','decision'] if kind not in {'dataset','variable','transformation'} else ['status','access','rights_basis','retrieved_at','advertised_coverage','acquired_coverage','time_semantics','qc_performed','qc_findings','acquisition_state','fitness','fitness_use','unknowns']
            print('STATE',k,json.dumps({key:field(s,key) for key in keys if field(s,key) is not None},ensure_ascii=False))

handoff=Path('C:/Users/Dell/AppData/Local/Temp/quant-st_01a241b7-task11')
for r in csvrows(handoff/'inventory-status-updates.csv'):
    actual=[x['migration_status'] for _,x in rows[r['path']]]
    print('HANDOFF STATUS',r['path'],actual)
    if actual!=[r['migration_status']]: issue(r['path'],f'handoff status expected {r["migration_status"]}, got {actual}')
for r in csvrows(handoff/'inventory-additions.csv'):
    actual=[x for _,x in rows[r['path']]]
    print('HANDOFF ADDITION',r['path'],actual==[r])
    if actual!=[r]: issue(r['path'],'handoff row absent or altered')
for r in csvrows(handoff/'inventory-link-corrections.csv'):
    actual=[x[r['field']] for _,x in rows[r['path']]]
    print('HANDOFF CORRECTION',r['path'],r['field'],actual==[r['new_value']])
    if actual!=[r['new_value']]: issue(r['path'],f'handoff correction absent in {r["field"]}')

w='Research/Research workflow.md'; old='[[Markets/Market data|data]]'; new='[[Research/Market data|data]]'
for description, str_ in [('body',text[w]),('links_to_preserve',rows[w][0][1]['links_to_preserve'])]:
    print('WORKFLOW',description,'old',str_.count(old),'new',str_.count(new),resolve(new[2:-2],w))
    if old in str_ or str_.count(new)!=1 or resolve(new[2:-2],w)!=['Research/Market data.md']: issue(w,description+' bad correction')
for prefix,entries in sorted(rows.items()):
    if lane(prefix)!='other' and prefix not in files: issue(prefix,f'CSV row(s) name absent note: {[n for n,_ in entries]}')

diag=Counter()
for d in report['diagnostics']:
    m=re.search(r"(?:missing|orphan) inventory row for '([^']+)'",d['message'])
    p=m[1] if m else d['path']; t=lane(p)
    diag[(t,'inventory' if m else d['field'])]+=1
    print('NATIVE',t,d)
print('NATIVE COUNTS',dict(diag))
print('COUNTS',dict(sorted(counts.items())))
print('FINDINGS',json.dumps(issues,ensure_ascii=False))
end=git('diff','--cached','--name-only','-z')
print('Staged at audit end:',len(end.split(b'\0'))-1, 'unchanged',start==end)
print('INVENTORY SHA256',hashlib.sha256((root/inv).read_bytes()).hexdigest())
sys.exit(1 if issues or not report['valid'] or bool(start or end) else 0)
