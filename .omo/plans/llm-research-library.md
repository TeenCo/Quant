# llm-research-library - Work Plan

## Execution scope as of 2026-12-25

The owner selected local migration and verification only. Publication tasks 18 through 21 and IS-11 are outside this run. Preserve their historical instructions below. No staging, commits, pushes or PRs.

## TL;DR (For humans)
**Who this is for and what changes for them:** The project owner and future LLM research agents will use a granular, evidence-linked library to turn ideas from user input, internet research, and model reasoning into testable hypotheses while keeping evidence, uncertainty, and data limits visible.

**What you'll get:** A Markdown-first record system, note inventory and migration, dependency-free validation and packet-generation tools, and reproducible checks. After every verified implementation wave, one green commit will be pushed to a dedicated `TeenCo/Quant` feature branch.

**Why this approach:** Keeping authored Markdown authoritative preserves Obsidian usability and existing material; stable IDs, claim-specific provenance, and generated packets make it machine-consumable without making a database or model service the source of truth. Wave-end commits and pushes provide remote checkpoints while leaving `main` unchanged.

**What it will NOT do:** It will not build an LLM service, vector or graph database, or backtesting engine. It will not acquire or add raw LSE data to any wave commit, rewrite history, force-push, or push directly to `main`.

**Effort:** XL
<!-- Effort is exactly ONE band, never hours/days. Quick = single edit, minutes of agent work; Short = one focused change, a few files; Medium = multi-file feature in one session; Large = several waves, one long session; XL = multi-session or architectural work. A written duration is rewritten to a band. -->
**Risk:** High - the vault migration needs exact evidence/version links, and the existing baseline already tracks LSE payload files; every wave therefore needs a strict path allowlist.
**Decisions to sanity-check:** Library first; Markdown-first canonical records; human approval for a final validated-edge label; use one dedicated `ulw/llm-research-library` branch and keep `main` unchanged.

Your next move: Review the complete plan; execution remains a separate explicit step.

---

> TL;DR (machine): XL effort, high migration/provenance and Git staging risk, typed Markdown records, deterministic validation and derived packets, one allowlisted commit/push per green wave to a feature branch, no data acquisition or runtime services.

## Scope
### Affected user and ideal state
<!-- From the draft ledger: who this touches and how they use the result, then one IS row per property with its reason, then one GAP row per difference with its reason. Every todo below closes a GAP row; ## Success criteria proves every IS row. -->
**Affected users:** The project owner/researcher contributes ideas and audits evidence; future LLM agents retrieve records and propose research; maintainers need actionable diagnostics; the human approver needs decisions tied to exact revisions; and the data custodian needs private payloads excluded from generated context. Today they have a human-oriented Obsidian curriculum, templates, and local acquisition tooling; after the work they will have a granular, typed, provenance-preserving library that remains human-readable and can produce static, locally stored context packets.

| Row | Statement | Reason |
| --- | --- | --- |
| IS-1 | Reusable concepts, claims, sources, datasets, methods, hypotheses, experiments, and results have typed records, stable IDs, and explicit relations. | LLMs and future tools need exact retrievable units rather than relying on broad prose pages or title matching. |
| IS-2 | Each evidence assessment identifies the exact claim and source/run revision, relation, scope, grade, limitations, origin, and assessor. | A citation or model-generated suggestion must not masquerade as independent support. |
| IS-3 | Hypotheses connect origin, mechanism, prediction, falsifier, data requirements, timing, costs, validation design, and eventual outcomes. | The intended path is idea → research → credible test, not an unsupported alpha assertion. |
| IS-4 | Dataset and variable records distinguish rights, coverage, acquisition, QC, availability clocks, units, revisions, and research fitness. | Successful access or ingestion does not establish completeness, point-in-time suitability, or tradability. |
| IS-5 | Static research packets return exact record revisions with supporting and contrary evidence, caveats, and unresolved references. | Future LLM context must remain auditable without a retrieval service in this phase. |
| IS-6 | Existing research remains navigable in Obsidian; broad overviews and useful content are preserved during atomization. | The owner still authors and audits the library, and migration must not lose material. |
| IS-7 | Indexes, chunks, and packets are deterministic derived views; old packet references resolve to their captured revision or fail explicitly. | Reorganization must not silently change the evidence behind a past research decision. |
| IS-8 | Validators identify the file, record, field, and repairable cause of malformed records, duplicate IDs, dangling relations, or ambiguous paths. | Maintainers need precise repairs instead of guessing where an LLM-facing inconsistency originated. |
| IS-9 | A final validated-edge approval references exact evidence revisions and is invalidated or flagged stale when they change. | Human approval must not silently carry forward to changed evidence. |
| IS-10 | Records with unknown or restricted rights are excluded from generated packets; raw LSE rows remain outside the vault. | Data exposure and redistribution restrictions must survive future LLM use. |
| IS-11 | Every completed implementation wave has one tested commit pushed to the agreed remote feature branch, while `main` remains unchanged. | The user requested a remote checkpoint after each wave without publishing unfinished work on the default branch. |
| GAP-1 | The project charter and progress plan still present interns as the primary audience. | The user has shifted the primary consumer to LLM-assisted research. |
| GAP-2 | Source and data templates are prose-oriented; there is no canonical record ontology, metadata grammar, type-specific contract, or stable ID policy. | Machine consumers need consistent identity, types, fields, and relation semantics. |
| GAP-3 | Wiki-links and the index are manually maintained without a repeatable validator or retrieval-packet checks. | Broken or ambiguous references can silently degrade retrieval. |
| GAP-4 | Inputs, claims, evidence assessments, hypotheses, experiments, and results are not represented as a linked research lifecycle. | Agents need to distinguish idea origin, evidence, tests, nulls, and conclusions. |
| GAP-5 | LSE acquisition is incomplete and the local manifests have advanced beyond saved prose checkpoints. | Research consumers must not mistake historical notes or task completion for current coverage and fitness. |
| GAP-6 | No LLM retrieval or backtest runtime exists. | These are explicitly deferred by the accepted library-first scope; their record handoff contracts still need definition. |
| GAP-7 | Licensing and privacy guidance is prose rather than a validated packet-exposure rule. | Unknown or restricted data must not flow into generated context. |
| GAP-8 | Notes and citations lack stable revision identities independent of paths and titles. | Moving or updating a note must not silently retarget a citation. |
| GAP-9 | No policy defines revision snapshots, stale generated views, or stale human approvals. | Historical packets and approvals must resolve to exact versions or fail visibly. |
| GAP-10 | The plan forbids commits and has no wave-end staging or push gate. | The requested remote checkpoints require a safe, tested, allowlisted Git workflow. |

### Must have
- Keep Markdown as the authoritative authored record; use stable record IDs independent of filenames and revision IDs derived by one documented deterministic rule.
- Define allowed record types, required fields, statuses, relation types and target types, explicit unknown states, and the distinction between citation, reporting, support, refutation, limitation, derivation, and testing.
- Inventory every Markdown note under the `Research` vault with a retain/split/merge/refresh disposition; retain broad overviews where useful and never split every paragraph mechanically.
- Build only dependency-free local validation and deterministic static index/context-packet tools; tests use synthetic records and no LLM or network calls.
- Keep all raw LSE data outside `Research`; read local SQLite manifests only when updating acquisition status.
- Preserve existing source grading, append-only log, licensing, point-in-time, and reproducibility conventions.
- After each defined implementation wave, run that wave's tests, stage only its explicit allowlist, create one buildable commit, and push it to `origin/ulw/llm-research-library`.
### Must NOT have (guardrails, anti-slop, scope boundaries)
- Do not build a hosted service, vector/graph database, API/MCP runtime, external model call, or executable backtest/trading system.
- Do not acquire, export, copy, publish, or redistribute LSE rows, credentials, or other restricted payloads; do not infer alpha from retrieval or source grades.
- Do not delete authored research or rewrite prior `Research/log.md` entries; do not label an edge validated without the required gates and human approval.
- Do not add an external runtime dependency or paid service. Create commits and push only through publish-gate todos 18-21 after their tests and allowlist checks pass; do not commit or push during this plan audit.
- Do not modify the observed user-edited `Research/.obsidian/graph.json` or `Research/.obsidian/workspace.json`; their origin is unverified. Keep all edits within the scoped Markdown and new tool/test paths.
- Do not use a validator to authenticate a human; it may check the presence of approval metadata and the exact approved revisions only.
- Do not push to `main`, force-push, rewrite history, use `git add -A`, or push any change outside the wave's allowlist.
- Never stage `.obsidian`, `.omo`, `.venv`, archived-chat JSON, credentials/secrets, `lse_catalog_snapshot/`, `lse_daily_series/`, or `lse_reference_exports/`; generated packets are pushable only when every included record is explicitly `shareable`.
- Do not stage, merge, or push the pre-existing uncommitted `ulw/llm-research-library-wave3` worktree during this plan amendment. At future execution, use its task-owned changes only if the execution session designates that worktree and the staged paths match the wave allowlist; otherwise leave it untouched and stop for owner review.

## Verification strategy
> Zero human intervention - all verification is agent-executed.
- Test decision: **tests-after** with Python standard-library `unittest`; do not add dependencies. Tests assert machine-consumed fields and behavior, never prose wording.
- Core commands: `python -m unittest discover -s Research/Tests -p "test_*.py" -v`; `python Research/Tools/validate_llm_research_library.py --root Research --strict --report <attemptDir>/library-validation.json`; and `python Research/Tools/build_llm_research_index.py --root Research --out <attemptDir>/generated-library`.
- Failure fixtures cover malformed frontmatter, duplicate IDs, dangling/type-incompatible relations, case-fold path collisions, unknown rights, restricted packet inclusion, stale revision/approval, missing required hypothesis fields, and unresolved historical references.
- Success fixtures cover exact-ID packet assembly with source revisions, conflicting evidence, caveats, deterministic rebuilds, and complete inventory-to-file reconciliation. Restricted fixtures are synthetic only.
- Evidence: `<attemptDir>/task-<N>-llm-research-library.md` (attemptDir = result.currentAttemptDir from `agentToolkit.status()` in a JS eval cell; use `.omo/evidence/ulw/<session>/<goalId>/a<attempt>` and, outside ulw-loop, `.omo/evidence/`).

## Execution strategy
### Parallel execution waves
> Target 5-8 todos per wave. Fewer than 3 (except the final) means you under-split.
| Wave | Todos | Work |
| --- | --- | --- |
| 1 | 1-6, publish gate 18 | Reframe purpose; define ontology/metadata/templates; build validator and test harness. |
| 2 | 7-9, publish gate 19 | Build packet tooling, inventory the vault, migrate quantitative foundations. |
| 3 | 10-14, publish gate 20 | Migrate remaining research domains and reconcile LSE status from local manifests. |
| 4 | 15-17, publish gate 21 | Rebuild derived views, update navigation/log, and run closeout QA. |

### Remote and wave-end commit/push gates

At this audit, `origin` resolves to `https://github.com/TeenCo/Quant.git`; local `main` and live `origin/main` both point to `54c665de834d17ef08a2bfafd5c1e65f18d7a154`, and the only remote branch is `main`. The root worktree has user-modified `.obsidian` state and untracked `.omo/` planner artifacts. A separate worktree on `ulw/llm-research-library-wave3` contains uncommitted implementation files. A read-only inventory found 14,993 tracked paths under `lse_daily_series/`, one under `lse_reference_exports/`, provider/catalog artifacts under `lse_catalog_snapshot/`, and two archived-chat JSON files. The root `.gitignore` is empty. These are planning-time facts, not permissions to stage or alter those paths.

During the October 24, 2026 review, the validator in the existing dirty wave-three worktree was inspected and its CLI did not define `--check-staged-allowlist`; it requires `--report`. Todo 6 is therefore reopened and must implement and test this gate prerequisite before todo 18 can run. This is an observation only: do not edit or stage the dirty worktree as part of this plan audit.

Use one remote feature ref, `ulw/llm-research-library`, and leave `main` unchanged. The timed-out branch-choice prompt resolved to the recommended single-feature-branch option under the user's instruction to proceed on best judgment. The execution coordinator must use the designated task-owned worktree and push its `HEAD` to the feature ref with an explicit refspec; the local branch name may remain `ulw/llm-research-library-wave3` if that is the designated worktree. Do not rename, delete, or merge the existing dirty worktree automatically. If the task-owned worktree cannot be identified or its diff does not map to the wave allowlist, stop before staging.

Each publish gate below is a separate pending task. Execute each wave in a clean, dedicated worktree based on the previous verified feature-branch commit (wave 1 starts at the audited `main` SHA); do not implement or publish from a shared dirty worktree. Existing task outputs may be transferred only as reviewed, wave-specific changes, and the pre-existing dirty wave-three worktree must remain untouched. If a file contains mixed-wave edits, transfer only the task-owned hunks into the clean wave worktree and verify that later-wave hunks are absent; if ownership cannot be separated confidently, stop rather than staging the whole file.

Before staging, require an empty index. Generate a NUL-delimited path allowlist from only the wave's task-owned outputs; stage with `git add --pathspec-from-file=<attemptDir>/wave-N-paths.nul --pathspec-file-nul`; run `git diff --cached --check`; and run `python Research/Tools/validate_llm_research_library.py --root Research --check-staged-allowlist <attemptDir>/wave-N-paths.nul --report <attemptDir>/wave-N-staged-allowlist.json`. The validator's allowlist mode, including tests for it, is part of todo 6; `--report` is required for this CLI. Never use `git add -A`; verify `git diff --cached --name-only -z` exactly matches the allowlist before committing.

The staged index is the candidate commit. Record its tree with `git write-tree`; after staging, require `git diff --exit-code` to confirm no unstaged tracked changes and `git ls-files --others --exclude-standard` to return no untracked files. Run the wave's complete tests, strict validator, and relevant QA from that same candidate worktree after staging; then require the tree hash to remain unchanged and repeat both clean-worktree checks before commit. After commit, require `git rev-parse HEAD^{tree}` to equal the recorded candidate tree before pushing. Thus the tested source snapshot must be byte-for-byte the committed snapshot, not merely the same set of path names. Any generated test output belongs outside the repository. Do not resolve mixed-wave edits by testing an unstaged working tree or by silently changing the candidate after tests.

The allowlist must reject `.obsidian/`, `.omo/`, `.venv/`, archived-chat JSON files, credentials/secrets, `lse_catalog_snapshot/`, `lse_daily_series/`, `lse_reference_exports/`, and raw JSONL/SQLite/Parquet payloads. Generated packets may be pushed only if every included record is explicitly `shareable`; `local_only`, `restricted`, or `unknown` records must not enter a pushed artifact. The existing LSE payloads are already present in the audited base commit; this plan does not add, modify, purge, or rewrite their history.

| Wave | Publish task | Required checks before commit | Commit subject | Push and verification |
| --- | --- | --- | --- | --- |
| 1 | Todo 18 after todos 1-6 | Wave 1 tests, strict validation of wave-owned records, allowlist exact match | `Alpha 0(LLM library wave 1)` | First push: `git push --set-upstream origin HEAD:refs/heads/ulw/llm-research-library`; verify live feature-ref SHA equals local `git rev-parse HEAD`. |
| 2 | Todo 19 after todos 7-9 | Unit tests, packet fixtures, inventory reconciliation, allowlist exact match | `Alpha 0(LLM library wave 2)` | `git push origin HEAD:refs/heads/ulw/llm-research-library`; verify the remote SHA matches. |
| 3 | Todo 20 after todos 10-14 | Unit tests, migration validator, read-only LSE documentation reconciliation, allowlist exact match | `Alpha 0(LLM library wave 3)` | `git push origin HEAD:refs/heads/ulw/llm-research-library`; verify the remote SHA matches. |
| 4 | Todo 21 after todos 15-17 | Full tests, strict validator, staged-vault QA, closeout audit, allowlist exact match | `Alpha 0(LLM library wave 4)` | `git push origin HEAD:refs/heads/ulw/llm-research-library`; verify the remote SHA matches. |

Before the first publish task, refresh the remote refs without pruning; require `git remote get-url origin` to match the requested URL, verify `main` is unchanged, and require that no unexpected remote feature ref already exists. If the feature ref is already present later, fetch it and allow only a fast-forward from the last recorded wave commit. After each push, require `git ls-remote origin refs/heads/ulw/llm-research-library` to equal the committed `HEAD` before the next wave starts. If tests fail, a staged path is outside the allowlist, the remote moves/diverges, authentication/branch protection rejects the push, or the feature ref is unexpectedly occupied, do not force-push, rebase automatically, delete state, or start the next wave; preserve the local worktree/commit, report the exact stop point, and ask the owner. Any remediation is a new tested wave with its own publish task. No commit or push occurs during this planning audit.

### Dependency matrix
| Todo | Depends on | Blocks | Can parallelize with |
| --- | --- | --- | --- |
| 1 | — | 16 | 2 |
| 2 | — | 3-8 | 1 |
| 3 | 2 | 4-8 | 1 |
| 4 | 2-3 | 6, 10-13 | 5 |
| 5 | 2-3 | 6-7, 10-13 | 4 |
| 6 | 2-5 | 7-9, 10-21 | — |
| 7 | 2-6, 18 | 9, 15-17, 19-21 | 8 |
| 8 | 2-5, 18 | 9-13, 17, 19-21 | 7 |
| 9 | 6, 8, 18 | 10-17, 19-21 | — |
| 10 | 6, 8, 19 | 15-17, 20-21 | 11-13 |
| 11 | 6, 8, 19 | 14-17, 20-21 | 10, 12-13 |
| 12 | 4, 6, 8, 19 | 15-17, 20-21 | 10-11, 13 |
| 13 | 6, 8, 19 | 14-17, 20-21 | 10-12 |
| 14 | 11, 13, 19 | 15-17, 20-21 | 10, 12 |
| 15 | 7, 9-14, 20 | 16-17, 21 | — |
| 16 | 1, 14-15, 20 | 17, 21 | — |
| 17 | 6-16, 20 | 21 | — |
| 18 | 1-6 | 9, 19 | — |
| 19 | 7-9, 18 | 10-14, 20 | — |
| 20 | 10-14, 19 | 15-17, 21 | — |
| 21 | 15-17, 20 | final verification | — |

## Todos
> Implementation + Test = ONE todo. Never separate.
<!-- APPEND TASK BATCHES BELOW THIS LINE WITH edit/apply_patch - never rewrite the headers above. -->
- [x] 1. Reframe the vault purpose for LLM research
  What to do / Must NOT do: Update the purpose and audience in `Research/context.md` and `Research/Plan.md`; describe LLM-assisted research as primary and retain useful educational content as support. Keep source grades, rights, point-in-time, and reproducibility rules. Do not edit old `Research/log.md` entries.
  Closes: GAP-1
  Parallelization: Wave 1 | Blocked by: — | Blocks: 16
  References (executor has NO interview context - be exhaustive): `Research/context.md` sections Project, User requirements, and Current status; `Research/Plan.md` Purpose and Source and evidence policy; `Research/index.md` Research aim; `Research/log.md` Append-only policy.
  Acceptance criteria (agent-executable): The context and plan describe the approved LLM-library goal and library-first scope; all existing evidence/copyright/privacy conventions remain; no prior log content is removed or rewritten.
  QA scenarios (name the exact tool + invocation): Happy: use `functions.read` on the revised context and plan and inspect the goal and retained conventions; failure: inspect the diff and confirm no old log entry or user-owned `.obsidian` file was changed. Evidence `<attemptDir>/task-1-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — prose and vault navigation only.

- [x] 2. Define record ontology and typed relationship rules
  What to do / Must NOT do: Create `Research/Data/LLM research library schema.md` defining concept, method, source, source revision, claim, evidence assessment, dataset, variable, transformation, hypothesis, experiment specification, run/result, and approval records. Define allowed relation names and source/target types; distinguish cites/reports/supports/refutes/limits/derived_from/tests/supersedes. Keep evidence grade claim-specific and keep recency/novelty separate.
  Closes: GAP-2, GAP-4, GAP-6
  Parallelization: Wave 1 | Blocked by: — | Blocks: 3-8, 9-13
  References (executor has NO interview context - be exhaustive): `Research/Research/Source grading.md` sections Keep these dimensions separate and Applying grades consistently; `Research/Research/Research workflow.md` sections Frame a falsifiable question, Establish data lineage, and Decision gates and stop rules; `Research/Data/Data dictionary and provenance card.md`; `Research/Engineering/Data contracts and lineage.md`.
  Acceptance criteria (agent-executable): The schema note gives a purpose, required identity envelope, allowed record types, per-type minimum fields, relation domain/range table, lifecycle statuses, unknown-state semantics, and examples for one evidence chain. It explicitly states that a citation alone is not support, a source grade is not a probability or alpha score, and failure to reject a null is not automatically refutation.
  QA scenarios (name the exact tool + invocation): Happy: use `functions.read` on the schema note and compare its relation table with the source-grading and research-gate rules; failure: review examples and reject any path that treats `cites` as `supports` or acquisition completion as research fitness. Evidence `<attemptDir>/task-2-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — domain ontology documentation.

- [x] 3. Specify metadata grammar IDs revisions and unknowns
  What to do / Must NOT do: Extend the schema note with a restricted Obsidian frontmatter subset: one flat block, scalar fields and simple scalar lists only, no nested maps, aliases, tags, or multiline blocks. Define `record_id` as a type-prefixed UUID generated once and independent of path/title; define `schema_version`, status/access enums, explicit unknown plus reason, and a `revision_id` SHA-256 over LF-normalized UTF-8 record content with only its own frontmatter line omitted. Define content snapshots in packet artifacts so an old referenced revision resolves or returns an explicit stale-revision error. Define case-fold/Unicode-normalized path-collision policy.
  Closes: GAP-2, GAP-8, GAP-9
  Parallelization: Wave 1 | Blocked by: 2 | Blocks: 4-8, 9-17
  References (executor has NO interview context - be exhaustive): `Research/Engineering/Data contracts and lineage.md` Contract at every boundary and Lineage; `Research/Data/Data provenance and point-in-time.md` Provenance record; `Research/Research/Point-in-time feature availability contract.md`.
  Acceptance criteria (agent-executable): The contract specifies exact keys, allowed value grammar, per-type required fields, ID generation/retention, revision hash calculation, packet snapshot behavior, and stale-view handling; no runtime YAML package is required.
  QA scenarios (name the exact tool + invocation): Happy: parse the valid frontmatter examples added in todo 4 with the planned standard-library parser; failure: fixture cases with nested YAML, duplicate IDs, invalid revision hash, or a case-fold filename collision return a diagnostic rather than silently normalizing. Evidence `<attemptDir>/task-3-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: deep-low — exact identity and parser invariants.

- [x] 4. Create concept source claim and assessment templates
  What to do / Must NOT do: Create `Research/Research/LLM research record templates.md` with examples for concept/method, source/source revision, claim, and scoped evidence assessment. Preserve original source locator/review depth; record origin (`user_input`, `web_source`, `model_inference`, or `record_synthesis`), source/version, assessor, scope, supports/refutes/limits/reports relation, grade/rubric version, recency, novelty, and limitations. Do not copy copyrighted source text beyond permitted locators/brief excerpts.
  Closes: GAP-2, GAP-4
  Parallelization: Wave 1 | Blocked by: 2-3 | Blocks: 6-8, 10, 12
  References (executor has NO interview context - be exhaustive): `Research/Research/Source note template.md`; `Research/Research/Source grading.md`; `Research/Data/Data dictionary and provenance card.md`; `Research/Research/Reading access and local assets.md`; `Research/context.md` copyright and source-review conventions.
  Acceptance criteria (agent-executable): Each template example conforms to todo 3 metadata grammar and demonstrates distinct source, claim, and evidence-assessment IDs; no example assigns a grade to an entire source without naming the claim it assesses.
  QA scenarios (name the exact tool + invocation): Happy: validate each example using the validator from todo 6; failure: a template with no claim target, no origin, or a source grade conflated with recency fails validation or is flagged for correction. Evidence `<attemptDir>/task-4-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — templates and evidence guidance.

- [x] 5. Create data hypothesis experiment and run templates
  What to do / Must NOT do: Update `Research/Data/Data dictionary and provenance card.md` to carry record identity, revision, access class, dataset fitness, and the distinction between provider claims and observed QC. Create `Research/Research/Hypothesis and experiment record templates.md` for variable/transformation, hypothesis, experiment specification, run/result, and human approval. Include time clocks, universe, prediction/falsifier, splits/search family/result-exposure history, benchmarks/costs, exact input revisions, run status, and approval references. Backtest is a run subtype contract only; do not build an execution engine.
  Closes: GAP-2, GAP-4, GAP-5, GAP-6, GAP-7
  Parallelization: Wave 1 | Blocked by: 2-3 | Blocks: 6-8, 11, 14
  References (executor has NO interview context - be exhaustive): `Research/Data/Data dictionary and provenance card.md`; `Research/Research/Research workflow.md`; `Research/Research/Point-in-time feature availability contract.md`; `Research/Engineering/Experiment tracking implementation notes.md`; `Research/Engineering/Experiment reproducibility.md`; `Research/Engineering/Manifests tracking security and licensing.md`.
  Acceptance criteria (agent-executable): Templates distinguish reference/event/publication/receipt/processing/decision times, acquired coverage from fitness, and run failure from scientific outcome. A `validated_edge` example requires all gate statuses and a human approval record tied to exact evidence revisions; documentation states that the validator cannot authenticate a person and that a failed significance test is not, by itself, refutation.
  QA scenarios (name the exact tool + invocation): Happy: validate one synthetic dataset, hypothesis, experiment, run/result, and approved-edge chain; failure: missing data-rights status, point-in-time clock, or exact approver/revision keeps the chain unapproved. Evidence `<attemptDir>/task-5-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — domain workflow templates.

- [x] 6. Build dependency-free record validator and tests
  What to do / Must NOT do: Create `Research/Tools/validate_llm_research_library.py` and `Research/Tests/test_llm_research_library.py` using Python standard library only. Parse only the restricted frontmatter subset from todo 3; validate per-type required keys, enums, explicit unknowns, IDs, revisions, relation existence/type compatibility, collisions, status transitions, and diagnostic path/record/field. Add `--check-staged-allowlist <nul-file>` to compare the staged Git path set with the exact allowlist and reject protected/data paths; this mode is read-only and must never stage, commit, or push. Scope vault traversal to `Research`; exclude `.obsidian`, `_generated`, fixtures, raw acquisition directories, symlinks escaping the vault, and all paths outside root.
  Closes: GAP-2, GAP-3, GAP-7, GAP-8, GAP-9, GAP-10
  Parallelization: Wave 1 | Blocked by: 2-5 | Blocks: 7-9, 10-21
  References (executor has NO interview context - be exhaustive): `Research/Engineering/Data contracts and lineage.md`; `Research/Engineering/Data validation patterns.md`; `Research/Data/Data provenance and point-in-time.md`; `Research/Tools/sync_lse_daily_and_series.py` only for manifest-path boundary; Python standard-library `unittest`, `json`, `hashlib`, `csv`, `uuid`, and `pathlib`.
  Acceptance criteria (agent-executable): `python -m unittest discover -s Research/Tests -p "test_*.py" -v` passes. `python Research/Tools/validate_llm_research_library.py --root Research --strict --report <attemptDir>/validation.json` returns 0 for valid fixtures and provides JSON diagnostics; invalid fixtures produce a nonzero exit. The staged-path mode reads the Git index, returns 0 only when every staged path is in the NUL-delimited allowlist and no prohibited path is staged, and writes its diagnostic JSON to the required `--report` path. Imports use only the standard library.
  QA scenarios (name the exact tool + invocation): Happy: run `python Research/Tools/validate_llm_research_library.py --root Research --check-staged-allowlist <attemptDir>/wave-1-paths.nul --report <attemptDir>/staged-allowlist.json` against a synthetic index exactly matching the NUL-delimited allowlist and require exit 0 plus a valid report; run the full unittest suite and strict-validation command above. Failure: fixtures for malformed frontmatter, duplicate ID, dangling/incompatible relation, unknown schema version, case-fold collision, missing human approver, exposed final holdout, path escape, staged `.obsidian`/`.omo`/`lse_*` paths, and a staged path outside the allowlist each fail with an actionable diagnostic and nonzero exit. Evidence `<attemptDir>/task-6-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: deep-low — parser and cross-record invariants.

- [x] 7. Build deterministic index and context packet generator
  What to do / Must NOT do: Create `Research/Tools/build_llm_research_index.py` with exact-ID index/packet modes. Emit deterministic JSON manifests and packet snapshots under `Research/_generated/llm_research_library/`; include record IDs/revisions, selected content, evidence locators, supporting and contrary assessments, limitations, unknowns, and unresolved-reference flags. Include only `shareable` or `local_only` records in local packets; exclude `restricted` and `unknown` rights. No network, LLM calls, semantic search, acquisition, or raw LSE row access.
  Closes: GAP-3, GAP-6, GAP-7, GAP-8, GAP-9
  Parallelization: Wave 2 | Blocked by: 3, 6 | Blocks: 9-17
  References (executor has NO interview context - be exhaustive): `Research/Engineering/Research pipeline architecture.md`; `Research/Data/Data provenance and point-in-time.md`; `Research/Research/Source grading.md`; `Research/Tools/validate_llm_research_library.py` (created in todo 6).
  Acceptance criteria (agent-executable): `python Research/Tools/build_llm_research_index.py --root Research --out <attemptDir>/generated` succeeds and `python Research/Tools/build_llm_research_index.py --root Research/Tests/fixtures/valid --record-id concept-00000000-0000-4000-8000-000000000001 --out <attemptDir>/packet` creates a packet whose dependencies pin exact revisions. Identical inputs produce identical semantic output; old packet snapshots remain available by packet digest; a missing old revision fails explicitly.
  QA scenarios (name the exact tool + invocation): Happy: run both commands above, build the same fixture packet twice to separate temp dirs, and compare SHA-256 manifests; inspect a packet with support, refutation, and limitations. Failure: unit fixtures request an unknown ID, stale revision, or restricted synthetic record; builder exits nonzero or excludes it and reports why. Evidence `<attemptDir>/task-7-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: deep-low — deterministic graph expansion and packet rules.

- [x] 8. Inventory every vault Markdown note for migration
  What to do / Must NOT do: Create `Research/Data/LLM research library inventory.csv` with one row for every Markdown file under `Research/` after todos 1-5, excluding `.obsidian`, `_generated`, and test fixtures. Record relative path, title, folder, disposition (`retain`, `split`, `merge`, `refresh`, `append_only`), target record IDs, rationale, links to preserve, and migration status. Allocate and persist new record IDs in this register before moving/splitting content so reruns reuse them. Include the register and new schema/template notes. Keep each source note until all replacement records validate; on interruption leave it in place and mark the row pending rather than losing or guessing its identity.
  Closes: GAP-3, GAP-4
  Parallelization: Wave 2 | Blocked by: 2-5 | Blocks: 9-13, 17
  References (executor has NO interview context - be exhaustive): `Research/index.md`; `Research/context.md` Obsidian conventions; `Research/Plan.md` completed and open checklist items; all Markdown under `Research/` except `.obsidian` and generated/test directories.
  Acceptance criteria (agent-executable): Inventory path set equals the complete eligible Markdown path set; each file has exactly one row and an allowed disposition; every split/merge names target IDs and keeps the original path as an overview or lossless migration reference. Re-running inventory generation reuses allocated IDs and does not overwrite original content. Add an inventory check to the validator.
  QA scenarios (name the exact tool + invocation): Happy: `python Research/Tools/validate_llm_research_library.py --root Research --strict --report <attemptDir>/inventory.json` reports zero unclassified notes. Failure: synthetic interrupted-migration, omitted-path, duplicate-path, invalid-disposition, and case-collision fixtures fail without auto-renaming or deleting source notes. Evidence `<attemptDir>/task-8-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — exhaustive note disposition and review.

- [x] 9. Granularize quantitative foundation and ML notes — 58 exact allocations have reciprocal routes and pass [scoped strict validation](../evidence/llm-resume-2026-12-10/task9-integrated-strict.json). The [independent review](../evidence/llm-resume-2026-12-10/st_01a26603-manual-qa.md) confirmed the follow-up claim qualifications.
  What to do / Must NOT do: Apply inventory dispositions to `Research/Mathematics/`, `Research/Economics/`, `Research/Econometrics/`, and `Research/Machine Learning/`. Split only independently reusable concepts/claims; preserve overview notes, equations, caveats, links, and examples. Add stable IDs and relation metadata; do not create trading claims or copy external text.
  Closes: GAP-2, GAP-4
  Parallelization: Wave 2 | Blocked by: 6, 8, 18 | Blocks: 10-17, 19-21
  References (executor has NO interview context - be exhaustive): all notes in the four named folders; `Research/Research/Source grading.md`; `Research/Research/Research workflow.md`; `Research/Data/LLM research library schema.md` and record templates from todos 2-5.
  Acceptance criteria (agent-executable): Every folder note matches its inventory disposition; each new record validates; all existing useful overview content remains reachable; every claim-like empirical assertion links to claim-specific evidence or is marked as an unverified lead.
  QA scenarios (name the exact tool + invocation): Happy: run `python Research/Tools/validate_llm_research_library.py --root Research --paths Research/Mathematics Research/Economics Research/Econometrics "Research/Machine Learning" --strict --report <attemptDir>/task-9-validation.json`; require exit code 0 and `valid: true` with no diagnostics in `<attemptDir>/task-9-validation.json`. Failure: fixture with split note missing its original overview/backlink fails the migration audit. Evidence `<attemptDir>/task-9-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — content migration across bounded vault folders.

- [x] 10. Granularize research workflow and validation notes — [scoped strict validation](../evidence/llm-resume-2026-12-10/st_01a26606-strict.json) passed all 56 records, and [isolated controls](../evidence/llm-resume-2026-12-10/st_01a26606-isolated-manual-qa.md) reject incomplete hypotheses, missing exact source revisions, and absent approvals. Static navigation and null safeguards passed; staged Obsidian navigation remains unverified.
  What to do / Must NOT do: Apply inventory dispositions to `Research/Research/` notes, separating reusable concepts, methods, claims, hypotheses, exercises, and source-linked evidence while preserving the end-to-end workflow and all null/failure guidance. Keep user/model-originated hypotheses as proposals until evidence and gates are recorded.
  Closes: GAP-2, GAP-4, GAP-6, GAP-9
  Parallelization: Wave 3 | Blocked by: 6, 8 | Blocks: 14-17
  References (executor has NO interview context - be exhaustive): `Research/Research/Research workflow.md`; `Research/Research/Overfitting controls.md`; `Research/Research/Edge validation.md`; `Research/Research/Point-in-time feature availability contract.md`; `Research/Engineering/Experiment tracking implementation notes.md`; schema/template notes from todos 2-5.
  Acceptance criteria (agent-executable): All `Research/Research/*.md` files have dispositions and valid records; hypothesis-to-experiment/result relations preserve falsifiers, search-family/result-exposure history, costs, and null outcomes. A non-significant result remains null unless a pre-specified falsifier/equivalence rule applies. No LLM-only status is treated as empirical validation.
  QA scenarios (name the exact tool + invocation): Happy: validate an end-to-end synthetic hypothesis/evidence/experiment chain; failure: incomplete hypothesis, exposed holdout, missing source revision, or missing approval cannot reach `validated_edge`, and failure to reject remains a null. Evidence `<attemptDir>/task-10-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — research-method content migration.

- [x] 11. Granularize data engineering and tool documentation. All 420 documentation dispositions migrated. The last three refreshes use December 4 SDK 3.0.3 vendor documentation and retain October observations. Entitlements, current response schemas and chain fitness remain unverified. See [validation](../evidence/llm-resume-2026-12-10/dec25-local/final-strict.json).
  What to do / Must NOT do: Apply inventory dispositions to `Research/Data/`, `Research/Engineering/`, and Markdown tool guides under `Research/Tools/`. Preserve source rights, field semantics, clocks, QC, manifests, recovery rules, and the distinction between manifests and payloads. Do not refactor existing LSE Python acquisition tools or read raw JSONL records.
  Closes: GAP-2, GAP-4, GAP-5, GAP-7, GAP-9
  Parallelization: Wave 3 | Blocked by: 6, 8 | Blocks: 14-17
  References (executor has NO interview context - be exhaustive): `Research/Data/Data dictionary and provenance card.md`; `Research/Data/Data provenance and point-in-time.md`; `Research/Data/Exhaustive dataset inventory and transformation protocol.md`; `Research/Engineering/Data contracts and lineage.md`; `Research/Engineering/Research pipeline architecture.md`; `Research/Tools/Run LSE daily series sync.md`; `Research/Tools/Plan and run LSE reference exports.md`.
  Acceptance criteria (agent-executable): Every named Markdown note is dispositioned; each dataset/variable/transformation record separates advertised coverage, acquired coverage, QC, rights, and experiment fitness; no private payload enters the vault.
  QA scenarios (name the exact tool + invocation): Happy: strict validator passes the migrated folders. Failure: synthetic dataset with unknown rights or date-only availability is blocked from an LLM packet rather than assigned a guessed clock or treated as zero data. Evidence `<attemptDir>/task-11-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — data and engineering documentation migration.

- [x] 12. Granularize source notes and citation records — 21 original notes and 78 reciprocal allocations verified. The remaining satellite attribution now distinguishes six untested lead designs from the retained publisher profiles. See [strict report](../evidence/llm-resume-2026-12-10/dec14-source-closeout.json) and ledger entry mon_8R62WGP1ES1QCXEH.
  What to do / Must NOT do: Apply inventory dispositions to `Research/Sources/`. Give each source/revision a stable identity, record whether metadata/abstract/excerpt/full text was reviewed, preserve exact claim scope and permitted locators, and connect evidence assessments to claims. Do not copy copyrighted text or upgrade grades because a source is recent or reputable.
  Closes: GAP-2, GAP-4, GAP-7, GAP-8
  Parallelization: Wave 3 | Blocked by: 4, 6, 8 | Blocks: 14-17
  References (executor has NO interview context - be exhaustive): all notes in `Research/Sources/`; `Research/Research/Source note template.md`; `Research/Research/Source grading.md`; `Research/context.md` copyright rules.
  Acceptance criteria (agent-executable): Every source note has a disposition and stable record identity; claims cite exact source revisions and review scope; missing locators or access restrictions remain explicit unknowns.
  QA scenarios (name the exact tool + invocation): Happy: validator resolves source IDs and evidence locators in representative academic, official, and vendor records. Failure: missing citation target, forbidden copied payload, or an unassessed grade used as assessed evidence is rejected/flagged. Evidence `<attemptDir>/task-12-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — source catalog migration.

- [x] 13. Granularize all eight market workspaces — [independent workspace repairs](../evidence/llm-resume-2026-12-10/st_01a26603-manual-qa.md) and [shared caveats](../evidence/llm-resume-2026-12-10/st_01a26607-manual-qa.md) verified. All 42 records passed the December 14 link audit and [strict check](../evidence/llm-resume-2026-12-10/dec14-integrated-strict.json). Desktop behavior remains under F3.
  What to do / Must NOT do: Apply inventory dispositions to Forex, ETFs, Crypto, Equities, Futures, Options, Fixed Income, and Commodities under `Research/Markets/`. Preserve overview notes, instrument conventions, calendar/time semantics, data requirements, hypotheses, validation exercises, and links to shared methods.
  Closes: GAP-2, GAP-4, GAP-8
  Parallelization: Wave 3 | Blocked by: 6, 8 | Blocks: 14-17
  References (executor has NO interview context - be exhaustive): all notes under `Research/Markets/Forex`, `ETFs`, `Crypto`, `Equities`, `Futures`, `Options`, `Fixed Income`, and `Commodities`; `Research/Markets/Market microstructure.md`; `Research/Research/Research workflow.md`; schema/templates from todos 2-5.
  Acceptance criteria (agent-executable): The inventory includes every market Markdown note; all eight market overviews still resolve; each migrated market record preserves the existing universe, instrument, time, survivorship, and rights caveats.
  QA scenarios (name the exact tool + invocation): Happy: strict validator and link audit pass across all eight folders. Failure: fixture with a market note that loses a required data/timestamp caveat or has an ambiguous basename link fails. Evidence `<attemptDir>/task-13-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — bounded market-note migration.

- [x] 14. Reconcile LSE notes from local manifests only. [December 25 read-only totals](../evidence/llm-resume-2026-12-10/dec25-local/manifest.json) agree with December 10. Both historical notes now include the new UTC query times and limits.
  What to do / Must NOT do: At execution time, inspect `lse_daily_series/acquisition_manifest.sqlite` and `lse_reference_exports/reference_export_manifest.sqlite` using read-only connections; update `Research/Data/LSE daily series acquisition pilot.md` and `Research/Data/Exhaustive dataset inventory and transformation protocol.md` with retrieval time, task counts, rows/pages/bytes, pending/blocked states, and validation limits. Preserve historical checkpoints. Do not call the provider, acquire/export data, or read raw JSONL rows.
  Closes: GAP-5, GAP-7
  Parallelization: Wave 3 | Blocked by: 11, 13, 19 | Blocks: 15-17, 20-21
  References (executor has NO interview context - be exhaustive): both SQLite manifests at the project root; `Research/Data/LSE daily series acquisition pilot.md`; `Research/Data/Exhaustive dataset inventory and transformation protocol.md`; `Research/Data/LSE catalog coverage review 2026-10-18.md`; `Research/log.md` append-only policy.
  Acceptance criteria (agent-executable): Report numbers are computed from read-only manifest aggregates at execution time, timestamped, and explicitly partial; no data request is made; the old checkpoint remains identifiable as historical rather than overwritten.
  QA scenarios (name the exact tool + invocation): Happy: run `python -c "import sqlite3; p='lse_daily_series/acquisition_manifest.sqlite'; c=sqlite3.connect('file:'+p+'?mode=ro',uri=True); print(c.execute('SELECT kind,status,COUNT(*),SUM(row_count) FROM tasks GROUP BY kind,status').fetchall()); print(c.execute('SELECT COUNT(*),SUM(row_count),SUM(byte_count) FROM pages').fetchall()); c.close()"` and `python -c "import sqlite3; p='lse_reference_exports/reference_export_manifest.sqlite'; c=sqlite3.connect('file:'+p+'?mode=ro',uri=True); print(c.execute('SELECT status,COUNT(*),SUM(COALESCE(output_bytes,0)) FROM tasks GROUP BY status').fetchall()); c.close()"`, then reconcile note totals. Failure: no network request is made; if either manifest is absent or inconsistent, report unknown rather than infer zero/complete. Evidence `<attemptDir>/task-14-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: deep-low — reconcile mutable operational metadata without touching payloads.

- [x] 15. Rebuild deterministic indexes and context packets. [Two repeat builds](../evidence/llm-resume-2026-12-10/dec25-local/checks.json) matched the canonical index and exact options packet. The earlier 75-test suite covered stale and restricted inputs. No code changed.
  What to do / Must NOT do: Run the packet/index builder on the fully migrated vault, store outputs only under `Research/_generated/llm_research_library/`, and verify the build manifest pins every included record revision. Keep generated output disposable and reproducible; do not hand-edit it or send it to an external model.
  Closes: GAP-3, GAP-6, GAP-7, GAP-9
  Parallelization: Wave 4 | Blocked by: 7, 9-14 | Blocks: 16-17
  References (executor has NO interview context - be exhaustive): `Research/Tools/build_llm_research_index.py`; `Research/Tools/validate_llm_research_library.py`; `Research/Data/LLM research library schema.md`; `Research/Data/LLM research library inventory.csv`.
  Acceptance criteria (agent-executable): Two builds with identical inputs produce identical semantic hashes; packets include exact citations, limitations, contradictory evidence, and explicit unresolved refs; unknown/restricted records are excluded; stale revision references fail visibly.
  QA scenarios (name the exact tool + invocation): Happy: `python Research/Tools/build_llm_research_index.py --root Research --out <attemptDir>/build-a` and repeat to `build-b`, then compare manifest and packet hashes. Failure: synthetic unknown-rights, stale-revision, and unknown-ID requests cannot yield a normal packet. Evidence `<attemptDir>/task-15-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: deep-low — reproducible context assembly and privacy boundary.

- [x] 16. Refresh vault navigation and progress records. [All 420 notes reachable](../evidence/llm-resume-2026-12-10/dec25-local/navigation.json). Plan updated, a single log entry appended with the original bytes intact and protected settings unchanged.
  What to do / Must NOT do: Update `Research/index.md` to link ontology, templates, inventory, validator, generated library notes, and LLM-research workflow. Update `Research/Plan.md` only for work actually completed; append one dated ISO 8601 entry to `Research/log.md`, never editing prior entries. Preserve the observed modified `.obsidian` files byte-for-byte.
  Closes: GAP-1, GAP-3
  Parallelization: Wave 4 | Blocked by: 1, 14-15 | Blocks: 17
  References (executor has NO interview context - be exhaustive): `Research/index.md`; `Research/Plan.md`; `Research/log.md` Append-only policy; `Research/context.md` wiki-link convention; `Research/.obsidian/graph.json` and `workspace.json` are observed user-modified files and must remain untouched.
  Acceptance criteria (agent-executable): Every new authored note is linked from the index; Plan checkboxes match actual outcomes; one log entry is appended and all prior log bytes are preserved; pre-existing `.obsidian` changes remain unchanged.
  QA scenarios (name the exact tool + invocation): Happy: run the wiki-link/inventory validator and inspect the new index/log sections. Failure: a deliberately broken new link or altered prior log/.obsidian path is detected and the change is not reported as complete. Evidence `<attemptDir>/task-16-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: writing — navigation and append-only documentation.

- [~] 17. Run full library closeout validation. Offline checks passed. The [staged file audit](../evidence/llm-resume-2026-12-10/dec25-local/stage.json) covers the index to options hypothesis route, protected hashes and 421 files. Independent Obsidian navigation and Properties remain unverified.
  What to do / Must NOT do: Execute all offline tests, strict metadata/link/inventory checks, deterministic rebuild checks, rights/packet tests, and a final status audit. For UI QA, stage only Markdown/JSON artifacts in a fresh temporary vault, excluding the original `.obsidian` directory and all raw payloads; inspect that staged vault in Obsidian. Report all dispositions, warnings, exceptions, stale references, and unresolved content. Never open the original vault in Obsidian during this QA; do not change raw datasets, user `.obsidian` files, or mark any strategy as an edge.
  Closes: GAP-1, GAP-2, GAP-3, GAP-4, GAP-5, GAP-6, GAP-7, GAP-8, GAP-9
  Parallelization: Wave 4 | Blocked by: 6-16 | Blocks: final verification wave
  References (executor has NO interview context - be exhaustive): all plan success criteria; `Research/Data/LLM research library inventory.csv`; all new templates/schema/tool/test files; `Research/context.md`; `Research/Plan.md`; `Research/log.md`; current LSE notes and read-only manifests.
  Acceptance criteria (agent-executable): `python -m unittest discover -s Research/Tests -p "test_*.py" -v` and `python Research/Tools/validate_llm_research_library.py --root Research --strict --report <attemptDir>/final-validation.json` pass; inventory accounts for every eligible Markdown note; generated outputs are deterministic and contain no restricted/raw payloads; the original user-modified `.obsidian` paths remain untouched.
  QA scenarios (name the exact tool + invocation): Happy: run both commands; capture original hashes with `Get-FileHash -Algorithm SHA256 -LiteralPath @('Research/.obsidian/graph.json','Research/.obsidian/workspace.json') | Sort-Object Path`; create a fresh staging vault using `robocopy Research "<attemptDir>\Obsidian-QA" *.md *.json /S /XD .obsidian` (require exit code 0-7 and verify the stage contains no `.obsidian`, `.jsonl`, `.sqlite`, or `.parquet` files); use `computer-use` to open only the staging vault, press `Ctrl+O`, type `index`, press `Enter`, follow an inventory-listed wiki-link, and inspect Properties for the record ID/type/schema/revision/relation fields; use `functions.read` on the generated packet JSON and verify pinned revisions, caveats, contradictory evidence, and access status; repeat the original hash command and require identical hashes. Failure: the staging copy contains a protected directory/raw file, a link is missing/ambiguous, Properties fail to parse, the packet is stale/restricted, or either original hash changes; any failure blocks completion. Save before/after hashes, screenshots, and packet review notes under `<attemptDir>/task-17-llm-research-library.md` and `.png`. Evidence `<attemptDir>/task-17-llm-research-library.md`.
  Commit: N | no commit authorized
  Recommended task executor category: unspecified-high — integrated vault-wide acceptance and closeout.

<!-- Publish gates keep each completed wave remotely checkpointed; they never stage user-owned or LSE payload paths. -->
- [~] 18. Publish the completed wave-one checkpoint — unmet: direct no-commit mode; no staged candidate, commit, or remote checkpoint is authorized.
  What to do / Must NOT do: After todos 1-6 pass, use a clean wave-one candidate worktree based on the audited `main` SHA; transfer only reviewed wave-one outputs, excluding later-wave hunks even when they share a file. Create an exact NUL-delimited path allowlist from only todos 1-6, stage only that list, and run the staged-allowlist validator and `git diff --cached --check`. Record the candidate tree, run wave-one tests and strict validation from this staged candidate, verify the tree is unchanged and clean, then create one commit, confirm its tree equals the tested tree, and push `HEAD` to the remote feature ref. Do not stage tasks 7-21, `.omo`, `.obsidian`, data, or unrelated worktree changes.
  Closes: GAP-10
  Parallelization: Wave 1 publish gate | Blocked by: todos 1-6 and their QA | Blocks: todos 9 and 19
  References (executor has NO interview context - be exhaustive): `Remote and wave-end commit/push gates`; todos 1-6; `Research/Tools/validate_llm_research_library.py`; `Research/Tests/test_llm_research_library.py`.
  Acceptance criteria (agent-executable): Tests pass against the exact staged candidate tree; staged paths exactly match the wave-one allowlist; commit tree equals the tested tree; commit subject is `Alpha 0(LLM library wave 1)`; first push uses `git push --set-upstream origin HEAD:refs/heads/ulw/llm-research-library`; remote feature SHA equals `git rev-parse HEAD`; `main` is unchanged.
  QA scenarios (name the exact tool + invocation): Happy: run `git diff --cached --check` and `python Research/Tools/validate_llm_research_library.py --root Research --check-staged-allowlist <attemptDir>/wave-1-paths.nul --report <attemptDir>/wave-1-staged-allowlist.json`; run `python -m unittest discover -s Research/Tests -p "test_*.py" -v` and strict validation from the staged candidate; commit, compare the commit tree with the tested candidate, push, and compare remote/local SHAs. Failure: `.obsidian`, `.omo`, `lse_*`, archived-chat, credential, or out-of-wave paths make the allowlist test fail and block commit/push. Evidence `<attemptDir>/task-18-llm-research-library.md`.
  Commit: Y | Alpha 0(LLM library wave 1)
  Recommended task executor category: unspecified-low — deterministic, allowlist-checked Git publication.

- [~] 19. Publish the completed wave-two checkpoint — unmet: direct no-commit mode; no staged candidate, commit, or remote checkpoint is authorized.
  What to do / Must NOT do: After todos 7-9 pass and todo 18's remote SHA is verified, use a clean wave-two candidate worktree based on that verified feature-branch commit; transfer only reviewed wave-two outputs and exclude later-wave hunks. Create an exact path allowlist, stage only those files, run the staged-path validator and cached-diff checks, record the candidate tree, and run tests, strict validation, packet fixtures, and inventory checks from that staged candidate. Require the candidate tree unchanged and clean, commit it, verify the commit tree matches, and push to the same feature ref. Do not change or force-update `main`.
  Closes: GAP-10
  Parallelization: Wave 2 publish gate | Blocked by: todos 7-9, todo 18, and wave-two QA | Blocks: todos 10-14 and todo 20
  References (executor has NO interview context - be exhaustive): `Remote and wave-end commit/push gates`; todos 7-9; `Research/Data/LLM research library inventory.csv`; `Research/Tools/build_llm_research_index.py`.
  Acceptance criteria (agent-executable): Unit tests, validator, packet fixtures, and inventory reconciliation pass against the exact staged candidate tree; staged names equal the allowlist; commit tree equals the tested tree; commit subject is `Alpha 0(LLM library wave 2)`; `git push origin HEAD:refs/heads/ulw/llm-research-library` succeeds and the remote feature SHA equals local `HEAD`.
  QA scenarios (name the exact tool + invocation): Happy: run `git diff --cached --check` and `python Research/Tools/validate_llm_research_library.py --root Research --check-staged-allowlist <attemptDir>/wave-2-paths.nul --report <attemptDir>/wave-2-staged-allowlist.json`; run the full unit suite, strict validation, packet fixtures, and inventory reconciliation from the staged candidate; commit, compare the commit tree with the tested candidate, push, and compare remote/local SHAs. Failure: any raw-data path, failed fixture, or remote divergence blocks this and all later wave gates without force/rebase. Evidence `<attemptDir>/task-19-llm-research-library.md`.
  Commit: Y | Alpha 0(LLM library wave 2)
  Recommended task executor category: unspecified-low — deterministic, allowlist-checked Git publication.

- [~] 20. Publish the completed wave-three checkpoint — unmet: direct no-commit mode; no staged candidate, commit, or remote checkpoint is authorized.
  What to do / Must NOT do: After todos 10-14 pass and todo 19's remote SHA is verified, use a clean wave-three candidate worktree based on that verified feature-branch commit; transfer only reviewed wave-three outputs and exclude later-wave hunks. Stage only the exact migrated research/source/data/market/LSE documentation paths in its allowlist, record the candidate tree, and run tests, validator, and read-only manifest reconciliation from that staged candidate. Require the tree unchanged and clean, commit it, verify the commit tree matches, and push to the feature ref. Do not read or stage LSE payload rows or change acquisition manifests.
  Closes: GAP-10
  Parallelization: Wave 3 publish gate | Blocked by: todos 10-14, todo 19, and wave-three QA | Blocks: todos 15-17 and todo 21
  References (executor has NO interview context - be exhaustive): `Remote and wave-end commit/push gates`; todos 10-14; `Research/Data/LSE daily series acquisition pilot.md`; `Research/Data/Exhaustive dataset inventory and transformation protocol.md`.
  Acceptance criteria (agent-executable): Tests and migration validation pass against the exact staged candidate tree; staged names match the wave-three allowlist; commit tree equals the tested tree; commit subject is `Alpha 0(LLM library wave 3)`; push is a fast-forward to the feature ref and the live remote SHA matches local `HEAD`.
  QA scenarios (name the exact tool + invocation): Happy: run `git diff --cached --check` and `python Research/Tools/validate_llm_research_library.py --root Research --check-staged-allowlist <attemptDir>/wave-3-paths.nul --report <attemptDir>/wave-3-staged-allowlist.json`; run the full unit suite, strict validator, and read-only manifest queries from the staged candidate; commit, compare the commit tree with the tested candidate, push, and compare remote/local SHAs. Failure: any LSE payload, changed manifest, `.obsidian` file, or unrelated path in the staged diff blocks publication. Evidence `<attemptDir>/task-20-llm-research-library.md`.
  Commit: Y | Alpha 0(LLM library wave 3)
  Recommended task executor category: unspecified-low — deterministic, allowlist-checked Git publication.

- [~] 21. Publish the completed wave-four checkpoint — unmet: direct no-commit mode; no staged candidate, commit, or remote checkpoint is authorized.
  What to do / Must NOT do: After todos 15-17 pass and todo 20's remote SHA is verified, use a clean wave-four candidate worktree based on that verified feature-branch commit; transfer only reviewed wave-four outputs and exclude any later/remediation hunks. Stage only final navigation/closeout files and generated artifacts verified as `shareable`, record the candidate tree, and run all tests and staged-vault checks from that candidate. Require the tree unchanged and clean, commit it, verify the commit tree matches, and push to the feature ref. If final verification later requires remediation, treat it as a new tested wave with a separate publish gate.
  Closes: GAP-10
  Parallelization: Wave 4 publish gate | Blocked by: todos 15-17, todo 20, and wave-four QA | Blocks: final verification wave
  References (executor has NO interview context - be exhaustive): `Remote and wave-end commit/push gates`; todos 15-17; `Research/index.md`; `Research/Plan.md`; `Research/log.md`; packet access metadata.
  Acceptance criteria (agent-executable): Full tests, validator, deterministic rebuild, staged-vault QA, and closeout audit pass against the exact staged candidate tree; staged names match the wave-four allowlist and contain no local-only/restricted/unknown data; commit tree equals the tested tree; commit subject is `Alpha 0(LLM library wave 4)`; push is non-force and remote SHA equals local `HEAD`.
  QA scenarios (name the exact tool + invocation): Happy: run `git diff --cached --check` and `python Research/Tools/validate_llm_research_library.py --root Research --check-staged-allowlist <attemptDir>/wave-4-paths.nul --report <attemptDir>/wave-4-staged-allowlist.json`; run all verification commands, compare generated manifests, and inspect the staging vault from the staged candidate; commit, compare the commit tree with the tested candidate, push, and compare `git ls-remote` with `git rev-parse HEAD`. Failure: failed tests, data/secrets, restricted packets, or non-fast-forward/permission rejection leave the wave unpushed and block handoff. Evidence `<attemptDir>/task-21-llm-research-library.md`.
  Commit: Y | Alpha 0(LLM library wave 4)
  Recommended task executor category: unspecified-low — deterministic, allowlist-checked Git publication.

<!-- Duplicate publish-gate copy retained inert; canonical tasks 18-21 are listed in the Todos section above.
## Final verification wave
> Runs in parallel after ALL todos. ALL must APPROVE. Surface results and wait for the user's explicit okay before declaring complete.
Duplicate publication task copies below are suppressed; edit only canonical gate tasks 18-21 in the Todos section.
- [ ] 18. Publish validated wave-one commit
  What to do / Must NOT do: After todos 1-6 pass, verify their task-owned changes in the designated execution worktree, run the unit suite and strict validator on wave-one records, and create a NUL-delimited exact path allowlist. Stage only those paths, run `git diff --cached --check` and the validator's `--check-staged-allowlist` mode, create one commit, and push its `HEAD` to `refs/heads/ulw/llm-research-library`. The plan audit itself must not commit or push. Do not stage wave-two files or any `.omo`, `.obsidian`, `.venv`, archived-chat, credential, LSE, or unrelated path.
  Closes: GAP-10
  Parallelization: Wave 1 publish gate | Blocked by: 1-6 and their QA | Blocks: 19 and todo 9
  References (executor has NO interview context - be exhaustive): `Remote and wave-end commit/push gates` above; `Research/Tools/validate_llm_research_library.py`; `Research/Tests/test_llm_research_library.py`; wave-one task output paths from todos 1-6; current repo state audit in this plan.
  Acceptance criteria (agent-executable): All wave-one tests pass; staged names exactly equal the allowlist and exclude all forbidden prefixes; commit subject is `Alpha 0(LLM library wave 1)`; first push is `git push --set-upstream origin HEAD:refs/heads/ulw/llm-research-library`; `git ls-remote origin refs/heads/ulw/llm-research-library` equals `git rev-parse HEAD`; `main` remains at its prior SHA.
  QA scenarios (name the exact tool + invocation): Happy: run the unit/validator commands, `git diff --cached --check`, `python Research/Tools/validate_llm_research_library.py --root Research --check-staged-allowlist <attemptDir>/wave-1-paths.nul`, commit with the required subject, push to the feature ref, and compare remote/local SHAs. Failure: a synthetic allowlist with `.obsidian`, `.omo`, `lse_daily_series`, or an unrelated path must fail before commit; remote rejection leaves the commit local and blocks todo 9. Evidence `<attemptDir>/task-18-llm-research-library.md`.
  Commit: Y | Alpha 0(LLM library wave 1)
  Recommended task executor category: unspecified-low — bounded, allowlist-checked Git publication.

- [ ] 19. Publish validated wave-two commit
  What to do / Must NOT do: After todos 7-9 pass and todo 18's remote feature ref is verified, stage only wave-two packet/index tooling, inventory changes, and quantitative-foundation migration paths. Run tests, strict validation, packet fixtures, and cached-diff checks; make one wave commit and push it to the same feature ref. Do not include wave-three changes or generated packets containing `local_only`, `restricted`, or `unknown` records.
  Closes: GAP-10
  Parallelization: Wave 2 publish gate | Blocked by: 7-9, 18, and their QA | Blocks: 20 and todos 10-14
  References (executor has NO interview context - be exhaustive): `Remote and wave-end commit/push gates` above; wave-two files in todos 7-9; `Research/Data/LLM research library inventory.csv`; validator and packet-builder tests.
  Acceptance criteria (agent-executable): Unit tests, validator, packet fixtures, and inventory checks pass; staged names equal the wave-two allowlist; commit subject is `Alpha 0(LLM library wave 2)`; push uses `git push origin HEAD:refs/heads/ulw/llm-research-library`; remote feature SHA equals local `HEAD`.
  QA scenarios (name the exact tool + invocation): Happy: run `python -m unittest discover -s Research/Tests -p "test_*.py" -v`, strict validation, and `python Research/Tools/build_llm_research_index.py --root Research --out <attemptDir>/wave-2`; validate the staged allowlist, commit, push, and compare SHAs. Failure: a staged raw-data path, failed fixture, or feature-ref divergence blocks the push and all later waves without force/rebase. Evidence `<attemptDir>/task-19-llm-research-library.md`.
  Commit: Y | Alpha 0(LLM library wave 2)
  Recommended task executor category: unspecified-low — bounded, allowlist-checked Git publication.

- [ ] 20. Publish validated wave-three commit
  What to do / Must NOT do: After todos 10-14 pass and todo 19's remote SHA is verified, stage only wave-three research/domain migrations and read-only LSE documentation updates. Run the tests/validator and cached-diff allowlist checks; make one commit and push to the same feature ref. Do not stage or read raw JSONL payloads, alter acquisition manifests, or include unrelated worktree changes.
  Closes: GAP-10
  Parallelization: Wave 3 publish gate | Blocked by: 10-14, 19, and their QA | Blocks: 21 and todos 15-17
  References (executor has NO interview context - be exhaustive): `Remote and wave-end commit/push gates` above; migration inventory rows for todos 10-14; `Research/Data/LSE daily series acquisition pilot.md`; `Research/Data/Exhaustive dataset inventory and transformation protocol.md`.
  Acceptance criteria (agent-executable): All wave-three records validate, LSE status derives only from read-only manifests, staged names match the allowlist, commit subject is `Alpha 0(LLM library wave 3)`, push is fast-forward to the feature ref, and remote/local hashes match.
  QA scenarios (name the exact tool + invocation): Happy: run unit tests, strict validator, and read-only SQLite aggregate queries; check staged allowlist; commit and push then compare `git ls-remote` with `git rev-parse HEAD`. Failure: if any LSE payload path, changed manifest, unrelated `.obsidian` file, or stale remote SHA appears, stop without push or history rewrite. Evidence `<attemptDir>/task-20-llm-research-library.md`.
  Commit: Y | Alpha 0(LLM library wave 3)
  Recommended task executor category: unspecified-low — bounded, allowlist-checked Git publication.

- [ ] 21. Publish validated wave-four commit
  What to do / Must NOT do: After todos 15-17 pass and todo 20's remote SHA is verified, stage only final navigation/closeout files and generated artifacts whose complete record set is `shareable`. Run the full test suite, strict validator, deterministic rebuild, and staged-vault QA; create one final wave commit and push to the same feature ref. If F1-F4 later require fixes, create a separate tested remediation wave and its own publish gate; do not silently amend or force-push.
  Closes: GAP-10
  Parallelization: Wave 4 publish gate | Blocked by: 15-17, 20, and their QA | Blocks: final verification wave
  References (executor has NO interview context - be exhaustive): `Remote and wave-end commit/push gates` above; `Research/index.md`; `Research/Plan.md`; `Research/log.md`; generated packet access metadata and final validation report.
  Acceptance criteria (agent-executable): Full tests, validator, packet rebuild and Obsidian staging QA pass; the staged allowlist contains no local-only/restricted/unknown content; commit subject is `Alpha 0(LLM library wave 4)`; push is non-force to the feature ref and the remote SHA equals local `HEAD`.
  QA scenarios (name the exact tool + invocation): Happy: run all verification commands, compare two generated manifests, verify staging-vault checks and original `.obsidian` hashes, validate staged paths, commit, push, and compare remote/local SHA. Failure: any failing test, data/secret path, non-shareable packet, or rejected/non-fast-forward push leaves the wave unpushed and blocks handoff. Evidence `<attemptDir>/task-21-llm-research-library.md`.
  Commit: Y | Alpha 0(LLM library wave 4)
  Recommended task executor category: unspecified-low — bounded, allowlist-checked Git publication.

-->
## Final verification wave
> Runs in parallel after ALL todos. ALL must APPROVE. Surface results and wait for the user's explicit okay before declaring complete.
- [~] F1. Local plan review. Tasks 1 through 16 delivered. Independent final acceptance awaits the desktop check. Publication is excluded by the December 25 local-only instruction.
- [x] F2. Code quality review — [independent re-review approved](../evidence/llm-research-library-remediation-f2-rereview-code-review.md); all 70 no-staging tests passed.
- [~] F3. Real manual QA remains open. The December 25 static route and metadata checks passed. Desktop window discovery timed out. No live vault opened and no UI verdict.
  Tool and steps: Record hashes for the original `Research/.obsidian/graph.json` and `workspace.json` with `Get-FileHash -Algorithm SHA256 -LiteralPath @('Research/.obsidian/graph.json','Research/.obsidian/workspace.json') | Sort-Object Path`. Create a fresh temporary staging vault with `robocopy Research "<attemptDir>\Obsidian-QA" *.md *.json /S /XD .obsidian`; verify `.obsidian`, `.jsonl`, `.sqlite`, and `.parquet` files were not copied. Use `computer-use` to open only the staging vault; press `Ctrl+O`, type `index`, press `Enter`, follow a representative migrated wiki-link, and inspect its Properties pane. Read one generated packet with `functions.read`. Finally rerun the hash command on the original protected files.
  Pass: staging contains only allowed Markdown/JSON; index and migrated link open the intended note; Properties show the declared fields; packet records resolve exact revisions and contain caveats; original protected-file hashes are identical.
  Fail: protected config/raw data is copied; a link is missing/ambiguous; Properties fail to parse; packet content is stale/restricted or omits a limitation; or either original hash changes. Capture screenshots and before/after hashes under `.omo/evidence/`.
- [~] F4. Local fidelity review. Offline checks are documented in the [local review](../evidence/llm-resume-2026-12-10/dec25-local/local-review.md). IS-6 desktop behavior remains open. IS-11 excluded by user instruction.
- [~] F3a. Independent staged desktop QA remains open. A fresh copy is available under dec25-local/Obsidian-QA. Verify isolation before opening. Do not open the original vault.
  For a future authorized check, an independent operator with native desktop access must run the staged-vault steps in F3 and retain screenshots, before/after hashes, the stage allowlist and cleanup receipt, and the packet sample. Do not open the live vault for this check. No product fix or publication is authorized by this row.

## Commit strategy
The user requested one commit and push after each completed implementation wave; publish-gate todos 18-21 are the only tasks allowed to create Git commits or push. Use the existing `Alpha 0(<scope>)` subject style and the single remote feature ref `ulw/llm-research-library`; leave `main` unchanged. Stage only allowlisted, task-owned paths after wave tests pass. Never force-push, rewrite history, alter user `.obsidian` files, include `.omo` planning artifacts, secrets, `.venv`, archived chats, or LSE data/payloads. If a push fails or the staged set differs from its allowlist, preserve local changes and stop before the next wave. No Git write is authorized during this plan amendment.

## Success criteria
> One row per IS row. The plan is complete only when every IS row has a delivering todo and a proving QA scenario; F4 checks the delivered behavior against these rows 1:1, and a shortfall becomes new `- [ ] N.` rows, never a note.
| IS | Delivering todo(s) | Proving QA scenario | Evidence |
| --- | --- | --- | --- |
| IS-1 | 2-6, 9-13 | Strict type/ID/relationship validation plus representative concept records | `<attemptDir>/task-17-llm-research-library.md` |
| IS-2 | 2, 4, 6-7, 10-13 | Packet resolves source revisions, scoped support/refutation/limits, origin, grade, and caveats | `<attemptDir>/task-17-llm-research-library.md` |
| IS-3 | 5, 10-13, 17 | Synthetic hypothesis-to-experiment chain enforces falsifier, data gates, and distinct failed/null run outcomes | `<attemptDir>/task-17-llm-research-library.md` |
| IS-4 | 5-7, 11, 14, 17 | Dataset fixtures distinguish rights, availability, acquisition, QC, and fitness; unknown rights are excluded | `<attemptDir>/task-17-llm-research-library.md` |
| IS-5 | 7, 15, 17 | Exact-ID packet includes dependencies, contradictory evidence, limitations, and unresolved-reference flags without an LLM call | `<attemptDir>/task-17-llm-research-library.md` |
| IS-6 | 1, 8-13, 16-17 | Inventory has a disposition for every note; overviews and wiki-links remain usable; prior log content is unchanged | `<attemptDir>/task-17-llm-research-library.md` |
| IS-7 | 3, 7, 15, 17 | Revision changes produce new hashes; old packet snapshots resolve or return an explicit stale-reference error; builds are deterministic | `<attemptDir>/task-17-llm-research-library.md` |
| IS-8 | 3, 6, 17 | Negative fixtures produce actionable file/record/field diagnostics for malformed metadata, duplicate IDs, dangling relations, and path collisions | `<attemptDir>/task-17-llm-research-library.md` |
| IS-9 | 5-7, 17 | Missing approval or changed approved evidence revision cannot retain a current validated-edge status | `<attemptDir>/task-17-llm-research-library.md` |
| IS-10 | 5-7, 11, 14-17 | Synthetic restricted/unknown-rights records are omitted from local packets; acquisition manifests, not raw payloads, supply LSE status | `<attemptDir>/task-17-llm-research-library.md` |
| IS-11 | 18-21 | Each gate commits only its tested wave allowlist, pushes the expected commit to `origin/ulw/llm-research-library`, verifies the remote SHA, and leaves `main` unchanged | `<attemptDir>/task-18-llm-research-library.md` through `<attemptDir>/task-21-llm-research-library.md` |
