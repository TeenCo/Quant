from pathlib import Path
import difflib, re, subprocess, sys

root = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
sys.path.insert(0, str(root/'Research/Tools'))
from llm_research_record_format import revision_for

spec = {
 '57c91a5f': 'Account for expired or discontinued contracts that were eligible at the time and log missing contract history. Predeclare how simultaneous macroeconomic or commodity releases will be controlled for or excluded; report sensitivity to that treatment.',
 '4ad8ba59': 'Define eligibility from the then-listed contracts, including subsequently expired or discontinued contracts; record missing contract history rather than selecting surviving series.',
 '4e970319': 'Select the fund from a dated eligible population that includes funds since closed or merged. Record closure and merger dates, available terminal NAV or consideration, and missing terminal history.',
 '35876689': 'Select from a dated eligible fund population including subsequent closures and mergers. Retain terminal NAV or consideration where available and log missing history without conditioning selection on survival.',
 '49f54ea7': 'Select from dated eligible funds including later closures and mergers. Log fund-level exits, successor mappings and missing terminal NAV or basket history separately from underlying-market closures.',
 'deae0d05': 'Select from dated eligible funds including later closures and mergers. Record fund exits and missing terminal basket or NAV coverage; do not select on present-day survival.',
 '625c8e81': 'Freeze dated dealer and feed eligibility, retaining historical exits, lost access and missing quotes in the coverage ledger. Before acquisition or use, establish rights separately for each dealer quote and rate feed; distinguish acquisition, analysis, local retention and redistribution. Unknown required permissions block that action.',
 '8686dbcf': 'Freeze historically eligible dealers and feeds and log discontinued coverage, failed access and missing quotes rather than reconstructing the sample from current providers.',
 'd54b1af5': 'VIX is not a directional forecast for the S&P 500.',
 'a109fe38': 'For a separate trading study, predeclare stress scenarios and report tail-risk summaries. Test whether apparent P&L is explained by equity beta, short crash insurance, leverage or a few tail dates before interpreting it as incremental strategy value.',
}
owner_folders = {'Commodities','ETFs','Forex','Options'}
# Restrict reverse discovery to repository Markdown. No private market-data paths are read.
paths = subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--','Research'], cwd=root).decode().split('\0')
old = {p:(root/p).read_text(encoding='utf-8') for p in sorted(set(paths)) if p.endswith('.md') and (root/p).is_file()}
new = old.copy()
rev = re.compile(r'^revision_id: "(sha256:[a-f0-9]{64})"$', re.M)
exact = re.compile(r'((?:concept|method|hypothesis)-[a-f0-9-]{36})@(sha256:[a-f0-9]{64})')
in_scope = lambda p: p.startswith('Research/Records/Markets/') and len(p.split('/')) == 5 and p.split('/')[3] in owner_folders
scoped = {Path(p).stem:p for p in old if in_scope(p)}
for short, safeguard in spec.items():
    p, = [p for rid,p in scoped.items() if '-'+short+'-' in rid]
    new[p] = old[p].rstrip('\n') + '\n\n## Standalone safeguard\n\n' + safeguard + '\n'

# Audit all repository Markdown pins before changing any candidate revisions.
incoming = {rid: [(p,h) for p,text in old.items() for i,h in exact.findall(text) if i == rid] for rid in scoped}
for rid,p in scoped.items():
    if p != new.get(p) and not new[p]:
        raise AssertionError(p)
    assert revision_for(old[p]) == rev.search(old[p])[1], p

def update(rid, active=()):
    assert rid not in active, active
    p = scoped[rid]
    text = exact.sub(lambda m: m[1]+'@'+update(m[1], (*active,rid)) if m[1] in scoped and m[2] == rev.search(old[scoped[m[1]]])[1] else m[0], new[p])
    return revision_for(text)

revs = {i:update(i) for i in scoped}
for rid,p in scoped.items():
    new[p] = exact.sub(lambda m: m[1]+'@'+revs[m[1]] if m[1] in scoped and m[2] == rev.search(old[scoped[m[1]]])[1] else m[0], new[p])
    new[p] = rev.sub(f'revision_id: "{revs[rid]}"', new[p])
changed = [p for p in new if new[p]!=old[p]]
for p in changed:
    assert in_scope(p) and revision_for(new[p]) == rev.search(new[p])[1], p
    assert re.findall(r'^(?:status|research_stage):.*$', old[p], re.M) == re.findall(r'^(?:status|research_stage):.*$', new[p], re.M)
    rid = Path(p).stem
    for dep,h in incoming[rid]:
        if not in_scope(dep):
            print('OUTSIDE EXACT DEPENDENT', dep, rid, h, file=sys.stderr)
        else:
            assert (rid,revs[rid]) in exact.findall(new[dep]), (rid,dep)
            print('REPIN', dep, rid, file=sys.stderr)
    owner, = [o for o in old if o.startswith('Research/Markets/'+p.split('/')[3]+'/') and re.search(r'\[\[(?:Records/Markets/[^/]+/)?'+rid+r'(?:\||\]\])',old[o])]
    base = Path(owner).stem
    assert re.search(r'\[\[(?:Markets/[^/]+/)?'+re.escape(base)+r'(?:\||\]\])',new[p]), (p,owner)
    print('BACKLINK', p, '<->', owner, file=sys.stderr)
    print(f'diff --git a/{p} b/{p}')
    sys.stdout.writelines(difflib.unified_diff(old[p].splitlines(True),new[p].splitlines(True),'a/'+p,'b/'+p,n=1))
print('CHANGED', len(changed), file=sys.stderr)
