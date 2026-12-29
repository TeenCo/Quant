# Task 8 manual QA matrix — 2026-10-23

Initial verdict: **FAIL — NEEDS-FIX**, as recorded in the read-only QA below. Repair follow-up: **PASS for task-8 inventory scope** after CSV edits and independent verification. The historical failed observations are retained as a record of the initial QA; the corrected current result is in `task-8.md` and the follow-up matrix below.

## manualQa

### surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
| --- | --- | --- | --- | --- | --- |
| S1 | Plan task 8: exhaustive path set, typed persistent IDs, pending migration | CLI-shaped CSV/path data | `python -B -c "import csv,pathlib,uuid,re,collections; root=pathlib.Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2/Research'); rows=list(csv.DictReader((root/'Data/LLM research library inventory.csv').open(encoding='utf-8',newline=''))); paths=[p.relative_to(root).as_posix() for p in root.rglob('*.md') if not ({'.obsidian','_generated','fixtures'} & set(p.relative_to(root).parts))]; ids=[i for r in rows for i in r['target_record_ids'].split(';') if i]; wanted=['Data/API quotas retries and raw snapshots.md','Engineering/Experiment reproducibility.md','Engineering/Experiment tracking implementation notes.md','Mathematics/Portfolio construction.md','Tools/inventory_lse_catalog.py.md','Sources/Global macro and national statistics sources.md']; print('paths actual/register/missing/extra:',len(paths),len(rows),len(set(paths)-set(r['path'] for r in rows)),len(set(r['path'] for r in rows)-set(paths))); print('ids total/unique:',len(ids),len(set(ids))); print('statuses:',dict(collections.Counter(r['migration_status'] for r in rows))); print('semantic rows:'); [print(r['path'],'=>',r['disposition'],r['target_record_ids']) for r in rows if r['path'] in wanted]; assert len(paths)==len(rows)==len(set(r['path'] for r in rows)); assert len(ids)==len(set(ids)); assert all(i.rsplit('-',5)[0] in {'concept','method','hypothesis','claim','source','source_revision','evidence_assessment','dataset','experiment_specification','transformation','run_result','variable','approval'} and uuid.UUID(i.split('-',1)[1]).version==4 for i in ids); assert all(r['migration_status']=='pending' for r in rows)"` | PASS: 154 paths/rows, 0 missing/extra, 284 unique UUIDv4 IDs, all pending. | A1, A2 |
| S2 | Review findings 1 and 3 | CSV rows for generic dataset, two run results, portfolio alias and script alias versus their original notes | `functions.read` of `Research/Data/API quotas retries and raw snapshots.md`, `Research/Engineering/Experiment reproducibility.md`, `Research/Engineering/Experiment tracking implementation notes.md`, `Research/Mathematics/Portfolio construction.md` (inventory line 81), `Research/Tools/inventory_lse_catalog.py.md`, and corresponding inventory rows; S1 prints six representative rows | FAIL: unsupported dataset/run allocations and duplicate alias allocations remain. | A1, A2, A3 |
| S3 | Review findings 2, 4 and 5 | Original Markdown notes and CSV rows 8, 29, 38, 77, 83, 106, 112, 124, 130, 138–144 | `functions.read` of original protocol, engineering contracts/validation, mathematics, exercises, four source directories and four LSE run guides, compared to matching inventory rows | FAIL: unbounded dataset/transformation and multi-publisher identities; no bounded exercise targets or field/clock ownership. | A1, A3 |
| S4 | Plan task 8 original-note preservation and protected files | Git worktree | `git -C C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2 diff --check && git -C C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2 status --short -- Research/log.md Research/.obsidian lse_catalog_snapshot lse_daily_series lse_reference_exports` | PASS: exit 0, no output from either command. This is not an audit of untracked private data bytes. | A4 |

### adversarialCases

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
| --- | --- | --- | --- | --- | --- |
| A-1 | Review finding 1 | Instruction masquerading as run/result | Do not reserve execution IDs for checklists without a bounded execution | FAIL: `run_result-36baa5f9-eae6-44e9-bc66-2e95d3a85ac8` and `run_result-88202ef9-0098-4cba-97a6-0e017ec0551e` remain. | A1, A2, A3 |
| A-2 | Review findings 1–2 | Generic method masquerading as dataset/transformation | Reserve dataset for a bounded product/snapshot and transformation for specific input/output; otherwise withdraw unused IDs | FAIL: generic API/protocol dataset and both toy-contract transformation IDs remain; LSE guide dataset boundaries remain vague. | A1, A3 |
| A-3 | Review finding 3 | Navigation alias creating duplicate definition | Alias should retain original link/path and use one canonical guide/portfolio identity | FAIL: portfolio alias and four guide-wrapper pairs still allocate duplicate identities. | A1, A2, A3 |
| A-4 | Review finding 4 | Multi-publisher source flattening and permissions | Allocate independently reusable primary source/revision scopes; separate GFW and OpenSky permission constraints and untested hypotheses | FAIL: each four multi-publisher directories still has one undifferentiated source/revision/claim/assessment tuple. | A1, A3 |
| A-5 | Review finding 5 | Mixed exercise scope | Identify exactly one exercise per hypothesis/specification pair or allocate distinct bounded pairs | FAIL: rows 106 and 112 still use generic all-exercise rationales. | A1, A3 |
| A-6 | Plan task 8 inventory integrity | Missing/duplicate path or recycled UUID | 154 exact paths and unique UUID4 allocations | PASS for present register only; no regenerated register or negative fixture run. | A2 |
| A-7 | Protected paths | Incidental protected edits | Protected paths unchanged by this QA pass | PASS for tracked paths/status. | A4 |
| A-8 | Network, browser, GUI, HTTP and tmux interaction | Untriggered channel | Not applicable: task changes a local CSV migration register, with no HTTP endpoint, terminal UI, browser or desktop GUI behavior. | not_applicable | A1 |

### artifactRefs

| Id | Kind | Description | Path |
| --- | --- | --- | --- |
| A1 | CSV | Actual inventory with still-present semantic allocations | `Research/Data/LLM research library inventory.csv` |
| A2 | CLI receipt | Read-only Python command output in this QA run: `paths actual/register/missing/extra: 154 154 0 0`, `ids total/unique: 284 284`, `statuses: {'pending': 154}`, six problematic semantic rows printed | This QA session's command transcript; command reproduced verbatim in S1 |
| A3 | Original-note evidence | Read-only inspected source Markdown files enumerated in S2/S3, plus independent review identifying each physical CSV line | `Research/` and `.omo/evidence/wave2/task-8-review.md` |
| A4 | Git receipt | `diff --check` and protected status exit 0 with no output | This QA session's command transcript; command reproduced verbatim in S4 |

## Remaining gap

The statements above describe the initial QA before repairs and are superseded by the repair follow-up below.

## Repair follow-up — 2026-10-23

### surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
| --- | --- | --- | --- | --- | --- |
| R1 | Plan task 8: exact path set, pending status, typed persistent IDs | Actual CSV and vault paths | Independent `python -B -c` using `csv.DictReader`, `pathlib.rglob`, `uuid.UUID`, and `collections.Counter`; enumerated eligible Markdown excluding `.obsidian`, `_generated`, and fixtures | PASS: 154 paths/rows, no missing/extra/duplicate paths; 275 active references, 266 distinct UUIDv4 IDs; nine repeated references are documented canonical ownership; all 154 pending. | B1 |
| R2 | Review findings 1–3 | CSV identities and representative original notes | Same Python pass checked withdrawn UUIDs absent; inspected source-note text for API retry policy, reproducibility/tracking procedures, and portfolio alias | PASS: unsupported run/dataset IDs and generic protocol dataset withdrawn; alias has no identity; original explanatory content remains. | B1, B2 |
| R3 | Review findings 2, 4–5 | Dataset, transformation, source, exercise, and handoff rationales | Same Python pass sampled API note, engineering procedure notes, portfolio alias, research exercises, microstructure exercises, and official satellite/activity note; matched rationales to their cited scopes | PASS: toy transformations withdrawn; LSE scopes bounded to dated snapshot/sample/pilot artifacts; publisher/product distinctions, permission-gated leads, and one exercise per selected hypothesis/specification pair stated. | B1, B2 |
| R4 | Plan task 8: working-tree hygiene/protected paths | Git worktree | `git -C C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2 diff --check`; `git -C C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2 status --short -- Research/log.md Research/.obsidian lse_catalog_snapshot lse_daily_series lse_reference_exports` | PASS: both exit 0, no output. Scope is tracked status, not private untracked payload bytes. | B1 |

### adversarialCases — current repair result

| Scenario | Expected behavior | Verdict |
| --- | --- | --- |
| Instruction masquerading as a run/result | Reusable method remains; unused run UUIDs are withdrawn and never recycled. | PASS |
| Generic method masquerading as dataset/transformation | Only bounded dated entities retain dataset IDs; synthetic examples do not retain transformation IDs. | PASS |
| Navigation alias/wrapper duplication | Alias retains path/link; wrappers reference explicit canonical guide owners rather than allocating new IDs. | PASS |
| Multi-publisher source flattening | Secondary directory scope is explicit; primary publisher/products, clocks, review depth, shared identity reuse, and permission constraints are named for later migration. | PASS |
| Mixed exercise scope | Each selected hypothesis/specification pair identifies one exercise; remaining exercises stay in overview. | PASS |
| Exact path/status/UUID integrity | 154 exact paths, valid UUIDv4/RFC4122, all pending; repeated canonical-owner references are intentional and enumerated. | PASS |
| Protected paths | No tracked changes reported in protected path status. | PASS |

### artifactRefs

| Id | Kind | Description | Path |
| --- | --- | --- | --- |
| B1 | Command receipt | Independent Python inventory checks; `git diff --check`; protected-path `git status`. Python result: 154 paths, 275 target refs/266 distinct UUIDs, zero invalid/withdrawn active IDs, 154 pending. | Current session command transcript; verification details summarized in `.omo/evidence/wave2/task-8.md` |
| B2 | Content evidence | Representative original-note content inspected against corrected row rationales. | `Research/` and `Research/Data/LLM research library inventory.csv` |

No acquisition, source-note edit, external write, commit, validator/schema/test edit, log/app-state edit, or service startup occurred. Task 11 variable/clock ownership and task 12 primary-source record migration remain later handoffs, not blockers to the corrected pending inventory register.
