from collections import Counter, defaultdict
from pathlib import Path
import csv, hashlib, json, re, sys

w = Path.cwd()
root = w / 'Research'
a = w / '.omo/evidence/task12-st_01a242e6'
b = w / '.omo/evidence/task-13'
sys.path.insert(0, str(root / 'Tools'))
from llm_research_record_format import parse_record

inv = root / 'Data/LLM research library inventory.csv'
def read(p): return p.read_text(encoding='utf-8-sig')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, strict=True))
def links(text):
    return {m.split('|', 1)[0].split('#', 1)[0].strip().removesuffix('.md') for m in re.findall(r'!?\[\[([^\]\n]+)\]\]', text)}
def route(text, path):
    dest = path.removesuffix('.md')
    ll = links(text)
    if dest in ll: return 'exact'
    if dest.rsplit('/', 1)[-1].casefold() in {k.casefold() for k in ll}: return 'short'
    return 'missing'

raw = rows(inv)
reg = {r['path']:r for r in raw}
print('CSV', len(raw), len(reg), sha(inv), Counter(r['migration_status'] for r in raw))
assert len(raw) == len(reg)
for p in [a/'inventory-additions.csv', a/'migration.txt', a/'finish.txt', a/'receipt.md', b/'recovery.txt', b/'record-drafts.txt', b/'rendered-drafts.txt', b/'task-13-llm-research-library.md']:
    print('RECOVERED', p.name, p.stat().st_size, sha(p))
migration = read(a/'migration.txt')
additions = rows(a/'inventory-additions.csv')
for r in additions:
    p = r['path']
    rec, diags = parse_record(root/p, root)
    print('T12 DELTA', p, 'in_candidate', p in reg, 'same_set_fields_as_record', rec is not None and rec.values['title'] == r['title'] and not diags, 'backlink', r['links_to_preserve'])
prior = set(re.findall(r'^Records/[^\n]+$', migration.split('\nunregistered\n')[1].split('\nPARSE ')[0], re.M))
new = set(re.findall(r'^ allocation (\S+) ABSENT', migration, re.M))
assert len(prior) == 21 and len(new) == 32

market = read(b/'recovery.txt')
market_hist = {p:(state,owner) for state,p,owner in re.findall(r'^(unregistered|registered|absent) (Records/.*\.md) <- (Markets/.*\.md)$', market,re.M)}
drafts = dict(re.findall(r'^([\w-]+)\|([^|\n]+)\|([^\n]+)\n\{', read(b/'record-drafts.txt'),re.M)) if False else {rid:(owner,title) for rid,owner,title in re.findall(r'^([\w-]+)\|([^|\n]+)\|([^\n]+)\n\{', read(b/'record-drafts.txt'),re.M)}
render = read(b/'rendered-drafts.txt')
renderids = set(re.findall(r'^record_id: "([\w-]+)"$', render, re.M))
assert renderids == set(drafts) and len(drafts) == 9
histowners = defaultdict(list)
for p, (state, owner) in market_hist.items(): histowners[owner].append(Path(p).stem)
assert all(set(ids) == set(reg[p]['target_record_ids'].split(';')) for p,ids in histowners.items())
assert all(drafts[Path(p).stem][0]+'.md' == owner for p,(state,owner) in market_hist.items() if state=='absent')

index = defaultdict(list)
for p in (root/'Records').rglob('*.md'):
    index[p.stem].append(p.relative_to(root).as_posix())
source_owners = set(re.findall(r'^original (Sources/.*\.md) \S+ \S+ [a-f\d]{64}$',migration,re.M))
source_count = Counter(); market_count = Counter(); source_routes = Counter(); market_routes = Counter()
missing_inventory = set()
for i,row in enumerate(raw,2):
    p = row['path']; ids = row['target_record_ids'].split(';') if row['target_record_ids'] else []
    if p in source_owners: bucket = 'source'; cnt=source_count; rcnt=source_routes
    elif p.startswith('Markets/') and p.count('/') == 2: bucket = 'market'; cnt=market_count; rcnt=market_routes
    else: continue
    note = read(root/p)
    print(f'{bucket} line {i}: {p} [{row["disposition"]},{row["migration_status"]}]')
    if not ids: assert row['disposition']=='retain'; cnt['overview/retain'] += 1
    for rid in ids:
        assumed = f'Records/{row["folder"]}/{rid}.md'
        matches = index[rid]
        assert len(matches) <= 1, (rid,matches)
        target = matches[0] if matches else assumed
        state = ('present/registered' if target in reg else 'present/no_row') if matches else ('missing/CSV_only' if target in reg else 'missing/no_row')
        cnt[state] += 1
        here = route(note, target)
        there = '-'; parser = '-'
        old = ('previous_gap' if target in prior else 'previously_absent' if rid in new else 'other') if bucket=='source' else market_hist[assumed][0]
        if not matches:
            rcnt['forward_to_missing/'+here] += 1
        else:
            there = route(read(root/target),p)
            rcnt['forward/'+here] += 1; rcnt['return/'+there] += 1
            rec, diags = parse_record(root/target, root)
            parser = '; '.join(f'{d.field}: {d.message}' for d in diags) or 'ok'
            if diags or rec.values['record_id'] != rid: cnt['parse_failure'] += 1
            if target not in reg: missing_inventory.add(target)
        print('  ', target, old, state, f'forward={here}', f'return={there}', f'parse={parser}')
    if bucket == 'market' and not ids:
        for child in sorted(histowners):
            if not child.startswith(row['folder']+'/'): continue
            forward = route(note,child); reverse = route(read(root/child),p)
            rcnt['overview→note/'+forward] += 1; rcnt['note→overview/'+reverse] += 1
            print(f'   overview route {child} forward={forward} return={reverse}')
print('SOURCE', source_count, source_routes)
print('MARKET', market_count, market_routes)
print('SOURCE prior-gap expanded',len(prior & missing_inventory),'new-gap',sum(Path(p).stem in new for p in missing_inventory))
report = json.loads(read(Path(sys.argv[1])))
hist = json.loads(read(b/'worktree-global.json'))
for tag,r in [('native',report),('task13 historic',hist)]:
    print(tag,r['valid'],len(r['records']),len(r['diagnostics']),Counter(d['field'] for d in r['diagnostics']))
diagnostic_gaps = {d['message'].split("'",2)[1] for d in report['diagnostics'] if d['message'].startswith('missing inventory row for ')}
print('native missing CSV by group',Counter('/'.join(p.split('/')[:2]) for p in diagnostic_gaps))
print('native gaps not in scoped mapping', sorted(diagnostic_gaps - missing_inventory))
print('scoped mapped gaps not in native', sorted(missing_inventory - diagnostic_gaps))
for d in report['diagnostics']:
    if not d['message'].startswith('missing inventory row for '): print('NATIVE NON-INVENTORY',d)
print('candidate CSV unchanged during reconciliation',sha(inv))
