# Task 8 independent adversarial review

Date: 2026-10-22. Reviewer: `st_01a16106`.

## Verdict: NEEDS-FIX

The register is structurally complete, but its 284 reservations are not yet a content-supported migration design. Do not accept checkbox 8 as content-reviewed on the strength of its counts. The inventory assigns execution identities to instructions, assigns a dataset identity to a generic HTTP procedure, leaves several consolidation owners ambiguous, and treats multi-publisher source directories as single bibliographic units. These are actionable register corrections, not requests to execute experiments or acquire data.

Reviewed worktree: `C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2`.

CSV: `Research/Data/LLM research library inventory.csv`. Every row number below is the physical CSV line, including header line 1; there are no embedded newlines in the CSV records. Markdown paths below are relative to that worktree's `Research/`.

Requirements read independently: `C:/Users/Dell/desktop/quant/.omo/plans/llm-research-library.md`, checkbox 8, lines 177-185, and subsequent domain tasks 9-14; `Research/Data/LLM research library schema.md`; `Research/context.md`. The worktree does not contain `Research/AGENTS.md`; the attempted read returned ENOENT. The root project guidance supplied to the reviewer was available. Existing `.omo/evidence/wave2/task-8.md` was read as an executor claim, not used as verification.

## Findings and proposed repairs

### 1. Unsupported execution and generic dataset identities

| CSV line | Markdown content and reserved identity | Correction |
| --- | --- | --- |
| 31 | `Engineering/Experiment reproducibility.md`: a manifest template, reproducibility levels, determinism discussion and checklist. No executed or concrete scheduled experiment, observed metrics, frozen specification, or execution artifact is identified. `run_result-36baa5f9-eae6-44e9-bc66-2e95d3a85ac8` is unsupported. | Keep `method-a8ba887f-f140-45cf-ad72-f2d49e4bf8e4` for the reproducibility procedure. Withdraw the run reservation from active migration targets, documenting why it was unused rather than retyping/recycling its UUID. Keep the manifest as supporting template prose. |
| 32 | `Engineering/Experiment tracking implementation notes.md`: "Log for every run", tool options, a minimal future run protocol, taxonomy and retention instructions. No particular execution is described. `run_result-88202ef9-0098-4cba-97a6-0e017ec0551e` has no content-supported execution scope. | Keep `method-2bf38767-1d9b-494c-b04b-6bf073c2f0c8` for tracking, with its boundary distinguished from line 31. Withdraw the run reservation with an unused-allocation receipt. |
| 2 | `Data/API quotas retries and raw snapshots.md`: generic request metadata, HTTP retry policy and a proposed mock-endpoint QC exercise. The illustrative YAML contains placeholders; there is no provider/product/query-defined dataset. `dataset-1fc18c38-313c-4f9d-a638-f93c2de6c7f0` is unsupported. | Keep `method-3d76f700-8674-4965-9ece-56fa37496d5c` for acquisition/retry handling. Preserve request fields and the unexecuted QC exercise inside the method/overview; withdraw the unbounded dataset reservation. |

The schema permits a `planned` run and a `not_started` dataset; absence of observations alone does not invalidate such records. The defect here is the absence of a particular execution/specification or bounded product/query to identify. "Draft with unknowns" cannot turn a general instructional topic into an execution or product. The existing task-8 evidence's general disclaimer about draft reservations does not supply these missing entities.

There are **zero approval reservations**, which is appropriate: no actual human decision is invented by this inventory.

### 2. Dataset and transformation allocations lack bounded ownership

Inspect and revise the rationales at lines **8, 141-144** before migration:

- Line 8, `Data/Exhaustive dataset inventory and transformation protocol.md`, reserves `dataset-3641b343-28df-4b33-b274-dd8d3accc94d` for a generic multi-provider protocol that also contains stale workspace status and LSE-specific operational references. Name an actual product/snapshot contract and original section if retaining that dataset reservation; otherwise retain only the method target. Add task 14 as owner of the dated workspace-status reconciliation without replacing the protocol or its history.
- Line 141, `Tools/Inventory LSE catalog.md`, reserves `dataset-0aa51b60-9c45-4954-9b3a-26ede22b1d63`; line 142, `Tools/Plan and run LSE reference exports.md`, reserves `dataset-6edd4a27-5560-4dec-acf2-c7bf75babd77`; line 143, `Tools/Run LSE daily series sync.md`, reserves `dataset-1c0e462a-ce4e-405d-9e8f-37f1572cb14d`; line 144, `Tools/Sample LSE endpoint schemas.md`, reserves `dataset-7d365fa8-9ee9-4616-805e-f3621db80a00`.
- These guides describe real output families, so a metadata snapshot or explicitly bounded collection record could be warranted. But the current rationales merely list types and initial headings. Specify whether each ID owns the catalog snapshot, queue metadata, observed samples, or acquired observations, with product/query/time boundary. The reference guide explicitly says products have different semantics/rights, and the sample guide covers multiple endpoint families; neither justifies silently treating all output as one uniform empirical dataset. Link to the dated finding notes, not to presumed fresh observations.
- Lines **29** (`Engineering/Data contracts and lineage.md`) and **38** (`Engineering/Schema domain temporal validation.md`) reserve transformations for generic boundary-contract and validation instructions with toy YAML/QC exercises. No exact input/output identities are identified. Keep concept/method targets; retain transformation IDs only if explicitly scoped as synthetic derivation examples with separately allocated input/output records. Do not imply an implemented/validated real transformation.

This is not a demand to populate unknown acquisition/QC facts. It is a demand to identify the entity before reserving a typed destination.

### 3. Merge rows can create duplicates rather than consolidate

Line **81**, `Mathematics/Portfolio construction.md`, is explicitly just a navigation alias to `Mathematics/Portfolio construction and estimation risk.md`. Its fresh `concept-9f83d080-ca86-42c7-981a-df26f33ad947` is not an independent concept. Line **80** already reserves the detailed note's concept and method. Change line 81 to `retain`, with no new identity, preserving the alias path/link; let line 80 own the definition. Alternatively specify a single canonical existing reserved target and unambiguous ownership, without authoring duplicate record files. Mere cross-linking to the same detailed overview is not consolidation.

Lines **147, 149, 151, 152** reserve new script methods from thin wrappers while lines **141, 142, 144, 143**, respectively, reserve guide methods covering those same operations. The wrappers say "See [guide]" rather than providing an additional independent procedure. Retain them as navigation aliases unless each guide is explicitly an orchestration method and each script method has a distinct implementation contract. Record that distinction and exact owner per target, not the repeated "script-specific method contract" sentence. Lines **145, 146, 148, 150** describe distinguishable analysis, sample planning, preflight and normalization operations; their method reservations can be valid, but their destination/owner must be explicit rather than treating a results note as a run guide.

Line **127**, `Sources/Financial ML field notes.md`, is a secondary reading map plus a validation checklist. Its method and warning claim overlap `Research/ML validation.md` (line **103**) and `Research/Overfitting controls.md` (line **108**). Name the canonical method/claim, and preserve the distinct book/Bailey reading leads, review limits and copyright boundary. Do not merge those leads into an unattributed empirical warning.

Line **132**, `Sources/Hawkes processes lead.md`, has four proposed questions, not an established result. Its "literature-attribution claim" needs an exact bounded statement and ownership distinct from `Sources/Bacry Mastromatteo Muzy 2015.md` (line **121**). Its event-clustering hypothesis overlaps `Markets/Order flow and event models.md` (line **72**) and the Hawkes exercises (lines **106**, **112**). Select one canonical bounded hypothesis or keep the lead map; preserve distinct questions rather than generating synonymous identities.

### 4. Source-directory splits underrepresent independently reusable sources

Lines **124, 130, 138, 139** each reserve exactly one `source`, one `source_revision`, one `claim`, and one `evidence_assessment`. Actual content covers:

| CSV line | Original note | Distinct publisher/product sections |
| --- | --- | --- |
| 124 | `Sources/Cross-market reference prices and public market data.md` | Treasury, ECB, BIS, CFTC, CME, Nasdaq, OCC, Kraken, Coinbase |
| 130 | `Sources/Global macro and national statistics sources.md` | IMF, OECD, Eurostat, UNData, RBI, INEGI |
| 138 | `Sources/Official alternative-data sources.md` | EIA, NOAA, Census, WPSR and MarineTraffic/Kpler; EIA/WPSR may share an organization but have distinct reviewed products |
| 139 | `Sources/Official satellite, transport and activity datasets.md` | FIRMS, Copernicus/CDS, NASS, GFW, FAA/OpenSky, LA port, plus explicitly less-reviewed STB/grid leads and six proposed hypotheses |

A library source for the authored directory itself can be a secondary synthesis, but cannot replace those original publisher identities or pretend its one reviewed revision covers all independently maintained official/vendor sources. State that narrower secondary scope if intended, and explicitly register which primary entities/claims will be migrated. Reuse canonical publisher/product identities across notes; do not allocate another EIA or NOAA simply because it appears in another directory. Keep different review depths, rights, release-clock statements and claims separate. Preserve line 139's permission-gated and untested hypotheses as leads, not evidence assessments of alpha.

This is missing **later-domain migration scope**, not missing filesystem paths: task 12 needs source/revision identities and claim-specific locators, and task 11 needs consequential field/clock ownership. The present register allocates zero `variable` identities and does not name which existing data-field sections will become variables or remain supporting schema prose. Zero variables is not automatically a violation; the absence of an explicit decision for those sections is an unresolved handoff.

### 5. Several generic splits do not name the reusable unit

Examples: lines **77** (`Mathematics/Linear algebra.md`) and **83** (`Mathematics/Regression covariance and PCA.md`) both contain OLS projection, covariance/PCA and shrinkage material but each independently reserves one generic concept and method. Name distinct scopes and shared canonical targets rather than reproducing the same broad topic in two new files.

Lines **106** (`Research/Microstructure exercises.md`) and **112** (`Research/Research exercises.md`) contain six heterogeneous exercises apiece, yet each reserves one hypothesis/specification pair. Name the exact exercise selected and explicitly retain the others in the original overview, or allocate separately bounded designs. A single "all exercises" hypothesis/specification is not independently reusable. Lines **88**, **107**, **111** are more naturally bounded design leads; keep their proposed/draft state and do not fabricate execution outcomes.

## Confirmed by independent checks

All 154 Markdown files were loaded via the file reader into memory. Content inspection included every folder and disposition, all source-note identities/collection boundaries, all six dataset and both run allocations, all merges/refreshes, all eight market overviews and focused market examples. Manual first/middle/last checks included CSV lines 2, 77-83 and 155. Full original bodies were inspected for the concrete findings above; output-heavy source collections were additionally inspected by bounded source headings and claim/rights summaries after a combined display was truncated.

The independent Python standard-library check used `csv.DictReader`, `pathlib.Path.rglob`, `uuid.UUID`, `re`, `unicodedata` and `hashlib`, without trusting executor counts. Eligible paths exclude `.obsidian`, `_generated`, and `Tests/fixtures`. It compared actual files, not an archived manifest.

```text
CSV bytes (UTF-8): 110876
eligible Markdown paths=154; CSV records=154; unique paths=154
missing=[]; extra=[]; duplicate paths=[]
NFC/case-fold path collisions=0
rows sorted=True
dispositions: split=108 retain=30 refresh=4 merge=11 append_only=1
target allocations=284; distinct target IDs=284
invalid full-type prefixes=0; invalid UUID4=0; non-RFC4122 variants=0
empty split/merge targets=0
original split/merge paths still exist=True
literal original wiki-link sequence mismatches=0
all migration statuses={'pending'}
```

Type totals:

```text
method=92 concept=75 hypothesis=24 claim=21
source=19 source_revision=19 evidence_assessment=19
dataset=6 experiment_specification=5 transformation=2 run_result=2
variable=0 approval=0
```

Folder totals: Data 14; Econometrics 11; Economics 2; Engineering 10; Machine Learning 12; Markets 22; Mathematics 14; root 4; Research 32; Sources 21; Tools 12.

Independent hashes match the executor's published receipts:

```text
SHA256(sorted path strings joined with LF, no final LF)
cf36cf7f3acbb39ba229bec345448da4f29be79080cf925b173e10de7e7a5461
SHA256(sorted target IDs joined with LF, no final LF)
a98eee557a6925904dc54333e3398842d0df9961cfe475431eac30d5355e8dae
```

The register accurately preserves literal wiki-links, including aliases and existing questionable spellings. All split/merge rationales promise original overview/lossless-reference retention, and the actual original files exist. Replacement backlinks, recoverability after an actual migration, and rerun ID persistence are not yet empirically demonstrated: no replacements or inventory generator were exercised by this review.

The eight market overviews are reasonably retained navigation. Focused notes preserve particular instrument/calendar/cost caveats: FX value dates, perpetual funding settlement, ETF stale NAV and daily reset, equity filing clocks/actions, futures contract-ledger versus adjusted-chart P&L, bond marks/duration, commodity location/grade and options synchronized quotes/event variance. Proposed diagnostics are not observed market results.

The four refresh rows 12-15 correctly warn against current-completeness inference. Preserve dated findings immutably identifiable; line 12 contains actual bounded sample/QC observations and line 14 actual acquisition checkpoints, unlike the generic run reservations. Assign future extraction/refresh ownership explicitly: task 14 specifically names the pilot and exhaustive protocol, not carte blanche to refresh every dated finding from new network queries.

## Command/API receipts and limits

1. `git -C <worktree> status --short; git -C <worktree> diff --name-only` completed with exit code 0. Tracked modifications were only the inherited data-card template, `Research/Plan.md`, and `Research/context.md`. Untracked `.omo`, inventory/schema/templates/tests/tool/cache paths belonged to existing or parallel work; they were not cleaned or attributed to the inventory author.
2. A strict CLI attempt using `python -B <worktree>/Research/Tools/validate_llm_research_library.py --root <worktree>/Research --strict` exited 2 because `--report` is mandatory. This is a failed invocation, not a passing validation claim. To respect this review's single-output scope, no extra report file was created.
3. Instead, with bytecode writing disabled, the existing validator API was invoked directly in memory: `validator.scan(base / "Research", strict=True)`. Actual output: `records=0 diagnostics=0`. It exercises current structural inventory integration, not semantic correctness or replacement validity.
4. Inspection of validator `_inventory` at lines 50-91 confirmed path/disposition/required-cell/within-row-ID checks exist. It does not evaluate semantic scope or cross-row target ownership; zero diagnostics cannot settle the findings above.
5. The full tests were not run: no code was changed, and concurrent test/parser work belongs to other owners. No acquisition, raw JSONL/Parquet inspection, SQLite access, external research, or network call was made.

No exact corrected replacement count is asserted. At least the three allocations in finding 1 are unwarranted as currently scoped; some merges reduce targets while source-directory decomposition may increase them. Reconcile content scopes first, then recompute the count. Do not regenerate retained valid UUIDs or rewrite a withdrawn UUID into a different type.

## Cleanup and ownership receipt

The reviewer created only `.omo/evidence/wave2/task-8-review.md`. No product file, CSV row, original Markdown note, fixture, generated record, raw-data path, or protected app state was edited. Existing parallel `__pycache__`/test/tool artifacts were left untouched. Verification Git commands were short-lived background sessions, not persistent watchers/services; no commit, stage, revert or destructive cleanup was performed.

The executor's exclusive write ownership cannot be independently proven from shared Git status alone: untracked `.omo` and concurrent changes have other owners. The observed tracked diff contains no `.obsidian`, `log.md`, or raw-data-path changes. A separate protected-path diff receipt is recorded below after completion. This scoped evidence supports untouched tracked protected paths; it does not claim a complete audit of private untracked payload bytes.
