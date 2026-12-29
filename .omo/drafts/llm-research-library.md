---
slug: llm-research-library
status: reviewed
intent: clear
review_required: true
plan_path: .omo/plans/llm-research-library.md
plan_sha256: b0731c79d3797e13b4a75f491aba8703bc0ecefdd6938b790a84036dd8efc927
review_round_id: 7ca3db5b-2738-4574-9af6-8b9f11ae6891
review_round_limit: 6
review_round_status: approved
review_round_phase: review_round_completed
review_round_count: 6
pending-action: hand off the reviewed amended plan; execution remains a separate explicit request
review_extension_authorization: "The user repeatedly instructed continuation toward the binding goal after the five-round limit; interpreted as authorization for one additional round only, not unlimited rounds."
gate_review:
  status: approved_historical_superseded
  reviewer: omo-native-gate-reviewer
  session: st_01a16d92
  plan_sha256: d1b5baf5b50626d0cef935041e08c9e4d9ae3a8dadc9a08dffcd2e2e49bb0ad8
  result: "APPROVE for plan handoff; the exact-candidate-tree blocker is closed."
plan_reviewer_round_4:
  status: rejected_blocker_fixed
  session: st_01a16d9d
  plan_sha256: d1b5baf5b50626d0cef935041e08c9e4d9ae3a8dadc9a08dffcd2e2e49bb0ad8
  result: "REJECT: todo 6 is checked complete but validator lacks --check-staged-allowlist and requires --report."
plan_reviewer_round_5:
  status: rejected_blocker_fixed
  session: st_01a16da3
  plan_sha256: b6c653dff222e29d2baa74b486ecd67a4cd06cbb16d0f7170ce01c843ad4d934
  result: "REJECT: todo 9 QA validator command omits required --report; require exit 0 and no diagnostics."
latest_plan_reviewer_round:
  status: approved
  session: st_01a16da9
  launch_id: null
  plan_sha256: b0731c79d3797e13b4a75f491aba8703bc0ecefdd6938b790a84036dd8efc927
  result: "[OKAY] No blocking contradictions; todo 6 must pass before publish gate 18."
plan_reviewer_round_6:
  status: approved
  round_id: 7ca3db5b-2738-4574-9af6-8b9f11ae6891
  plan_sha256: b0731c79d3797e13b4a75f491aba8703bc0ecefdd6938b790a84036dd8efc927
  target: .omo/plans/llm-research-library.md
  workspace_root: 'C:\Users\Dell\desktop\quant'
  session: st_01a16da9
  launch_id: null
  result: "[OKAY] No blocking contradictions; todo 6 must pass before publish gate 18."
review:
  plan_reviewer:
    status: approved
    workspace_root: 'C:\Users\Dell\desktop\quant'
    runtime_home: null
    target: .omo/plans/llm-research-library.md
    round_id: 7ca3db5b-2738-4574-9af6-8b9f11ae6891
    plan_sha256: b0731c79d3797e13b4a75f491aba8703bc0ecefdd6938b790a84036dd8efc927
    launch_id: null
    session: st_01a16da9
    result: "[OKAY] No blocking contradictions; todo 6 must complete and pass its staged-allowlist tests before publish gate 18."
    result: "[OKAY] No blocking contradictions; todo 6 must complete and pass its staged-allowlist tests before publish gate 18."
  previous_plan_reviewer_round_3:
    status: approved_historical
    round_id: 06e73668-7b21-4287-9cb6-690aa7ebaa28
    plan_sha256: f53c2a942c66e5fa14276134ec61b184dc0bc687ee421867f1346fd971ac49a2
    launch_id: 95ebc5c6-756e-462c-977c-d72607e0e817
    session: st_01a15d69
    result: "[OKAY] Round 3 approved; no blocking findings."
approach: Reframe the vault as a granular, provenance-first research knowledge base for LLM-assisted hypothesis development. Use the user-selected Markdown-first canonical model: preserve readable authored content, define typed stable-ID/revision records and claim-specific evidence links, and derive machine indexes/context packets. Inventory and atomize current notes where needed, then validate machine-readiness. Keep retrieval services and executable backtesting as later consumers.
---

# Draft: llm-research-library

## Affected user and ideal state

Affected users are the project owner/researcher, future LLM research agents, future maintainers, the human evidence approver, and the data custodian. The researcher supplies ideas from reasoning, internet research, or user-provided leads and needs to inspect their support and limitations. LLM agents need to retrieve small, well-typed knowledge units with citations and provenance, then eventually pass testable hypotheses to research and backtest workflows. Maintainers need actionable validation errors; approvers need decisions pinned to exact evidence revisions; custodians need private data kept outside generated model context.

| Row | Statement | Reason |
| --- | --- | --- |
| IS-1 | Each reusable concept, definition, method, source claim, dataset, hypothesis, and experiment is a small typed record with a stable identifier and explicit links. | LLM retrieval and downstream tools need unambiguous units rather than relying on broad prose pages or title matching. |
| IS-2 | Claims retain source spans/citations, source grade, uncertainty, and whether they came from a primary source, user input, or model inference. | Agents must distinguish evidence from suggestions and make generated research auditable. |
| IS-3 | Hypotheses link mechanism, falsifiable predictions, required data, time availability, costs, validation design, and eventual outcomes. | The intended future path is idea → research → credible test/backtest, not unsupported alpha claims. |
| IS-4 | Dataset and method records preserve provenance, rights, time semantics, known QC, and point-in-time limits. | Current LSE data and future sources are not safe or valid to use without those constraints. |
| IS-5 | A future LLM consumer can retrieve exact units and enough surrounding context to answer with evidence and limitations. | The library's new primary consumer is an LLM research agent rather than an intern reading a curriculum. |
| IS-6 | Existing human-readable research remains navigable and useful, with existing evidence/copyright conventions preserved. | The researcher still curates and audits the library, and migration must not discard valuable content. |
| IS-7 | Retrieval chunks and summaries are rebuildable views pinned to source-record revisions, never treated as independent evidence identities. | Reindexing, chunking, and summarization must not silently change the evidence behind a research result. |
| IS-8 | Maintainers receive precise diagnostics for malformed metadata, duplicate identities, dangling relations, and ambiguous paths. | Failures must be fixable without guessing which file or record caused them. |
| IS-9 | A validated-edge approval is attached to exact record/evidence revisions and is flagged stale if those revisions change. | Approval must not silently carry forward after the supporting evidence changes. |
| IS-10 | Data custodians can distinguish metadata from restricted payloads, and generated outputs exclude unknown or restricted records. | LLM-ready output must respect LSE rights and private local data boundaries. |

| Row | Statement | Reason | Closed by |
| --- | --- | --- | --- |
| GAP-1 | Project mandate and context still describe an intern-oriented educational curriculum. | The audience and success criterion have changed to LLM-assisted research and edge discovery. | Pending |
| GAP-2 | Current notes are manually linked Markdown with useful but separate prose templates; no canonical typed record schema or required machine-readable metadata was found. | A dictionary-like library needs consistent type, ID, relations, and validation. | Pending |
| GAP-3 | The index and wiki-links are manually maintained; no automated catalog/schema/link validation or retrieval evaluation was found. | LLM retrieval quality and citation fidelity need repeatable checks. | Pending |
| GAP-4 | Claims, source excerpts, user leads, model reasoning, hypotheses, experiments, and results are not represented as one linked, auditable lifecycle. | Future agents need to separate origins and move ideas through falsification and testing. | Pending |
| GAP-5 | Existing LSE holdings are incomplete and their live SQLite manifest is ahead of the saved acquisition note and research log. | Any future research consumer must not infer complete coverage from stale prose. | Pending |
| GAP-6 | No LLM retrieval API/service or backtest execution interface is present in the inspected project. | Machine-ready content is a prerequisite, but the plan must decide whether these runtimes are current scope or later consumers. | Pending |
| GAP-7 | Existing privacy and source rights guidance is prose; LLM exposure boundaries for proprietary rows are not machine-enforced. | A future retrieval or agent workflow must preserve data licensing and private local-data boundaries. | Pending |
| GAP-8 | Current note chunks have no stable record/revision identity, so a moved heading or changed passage cannot serve as a durable evidence locator. | Citation and lineage must survive reorganizing the human-facing notes. | Pending |
| GAP-9 | There is no defined revision-resolution or stale-generated-view policy. | Old packets, citations, and approvals must resolve to their exact source revision or fail visibly rather than redirect silently. | Pending |

## Components (topology ledger)

| ID | Outcome | Status | Evidence path |
| --- | --- | --- | --- |
| C1 | Define a typed ontology/record contract for concepts, sources, claims, datasets, hypotheses, methods, experiments, and results. | active | `Research/Data/Data dictionary and provenance card.md`; `Research/Research/Source note template.md` |
| C2 | Inventory the existing vault and map broad notes, atomic notes, duplicates, and cross-links to the target contract. | active | `Research/index.md`; 151 Markdown files under `Research/` |
| C3 | Preserve source, claim, user/model-origin, licensing, temporal, and transformation provenance in linked records. | active | `Research/Data/Data provenance and point-in-time.md`; `Research/Engineering/Manifests tracking security and licensing.md` |
| C4 | Make the resulting library discoverable and evaluable for future LLM retrieval without unsupported claims; retrieval packets are derived views. | active | `Research/index.md`; no existing LLM retrieval service found |
| C5 | Connect records to eventual executable research/backtesting workflows. | deferred | `Research/Engineering/Research pipeline architecture.md`; `Research/Research/Research workflow.md`; no backtest engine found |

## Open assumptions (announced defaults)

| Assumption | Adopted default | Rationale | Reversible? |
| --- | --- | --- | --- |
| Scope of this phase | Granularize and validate the knowledge library; do not build a hosted LLM service or executable backtest engine. | The user explicitly confirmed “Library first” for this phase; retrieval and backtesting remain the destination. | Yes |
| New infrastructure/dependencies | No paid service or new external runtime dependency in the initial library pass. | No budget, package manifest, test harness, or deployed service exists in the inspected repository. | Yes |
| Scale | Design identifiers and indexes for growth beyond the current 151 notes and 22,966 catalog entries, but never turn raw market rows into vault knowledge records. | The local acquisition already contains about 14.5 million returned rows, which belong in private data storage and manifests, not prose/index content. | Yes |
| Private data exposure | Keep LSE payloads local/private and exclude raw records from prompts, shared vault notes, and generated public artifacts unless rights and controls are verified. | Existing project guidance prohibits redistribution and distinguishes SDK license from data rights. | No; preserve as a guardrail |

## Findings (cited - path:lines)

- `Research/context.md`: current audience is interns; source grades, copyright, append-only log, private-data, and provenance conventions are explicit.
- `Research/Plan.md`: first-pass curriculum and many hyper-specific notes are complete; full acquisition, reconciliation, independent validation, and options-chain freshness remain open.
- `Research/index.md`: 151-note vault is organized by discipline, research topic, market, source, and tool; links are manually maintained.
- `Research/Data/Data dictionary and provenance card.md`: existing source/data card captures identifiers, license, time semantics, revisions, QC, and research use, but is a prose template.
- `Research/Research/Source note template.md`: source notes capture bibliography, evidence grade, claim scope, methods, limitations, and research use as prose fields.
- `Research/Engineering/Research pipeline architecture.md`: provides a provider-neutral acquisition-to-report lifecycle with provenance, validation, point-in-time features, run records, and reproducibility.
- `Research/Research/Research workflow.md:1-52`: already defines falsifiable hypotheses, data lineage, estimands/baselines, chronological validation, search controls, costs, replication, edge-decay monitoring, and null-result publication.
- `Research/Research/Source grading.md:1-50`: evidence grade applies to an exact claim, and evidence grade, recency, novelty, source type, and claim scope must remain distinct; grades must not be averaged across unlike claims.
- `Research/Research/Point-in-time feature availability contract.md:1-18`: feature availability depends on the exact version, publication/receipt/processing time, revision, and fit window, not simply reference date.
- `Research/Engineering/Data contracts and lineage.md:1-35`: existing requirements cover versioned contracts, directed lineage, code/parameters, input/output IDs, and quarantine/block behavior.
- `Research/Engineering/Experiment tracking implementation notes.md:35-48`: trials include exploratory/confirmatory/robustness/monitoring purpose, result-exposure history, and all variants; a run name is not a search-family definition.
- Advisory architecture comparison recommends a compiled file-first library, one authoritative owner per fact, read-only manifest adapters for current operational state, derived retrieval/context packets, and a separate eventual execution layer. This is advice, not repo behavior.
- Advisory detail analysis recommends logical typed records for claim, hypothesis, source revision, dataset, variable, transformation, experiment, run/backtest, and scoped evidence assessment; chunks are derived views, IDs/revisions pin references, and acquisition completion is separate from research fitness.
- `Research/Tools/`: eight Python tools focus on LSE cataloging, sampling, sample normalization, resumable daily/series sync, and reference exports; no test/package setup or LLM runtime was found in the repository survey.
- Live read-only manifest inspection during this session: daily/series manifest has 4,227 complete candle tasks, 9,649 complete series tasks, 5,903 pending tasks, and one blocked `stocks/VCTR` task; 14,540,560 rows over 14,992 pages, 5,033,801,948 bytes. Reference export manifest has 692 pending partitions and zero completed.
- `Research/Data/LSE daily series acquisition pilot.md` and the end of `Research/log.md` describe an earlier checkpoint (14,293,401 rows / 12,682 page files), so the saved prose status is stale versus the local manifest.
- `Research/Data/Exhaustive dataset inventory and transformation protocol.md` says no market-data files are present, which is stale now that JSONL acquisitions exist.
- Official JSON Schema specification identifies 2020-12 as the current version; it validates record shape but does not define this project's IDs or ontology: https://json-schema.org/specification
- Official MCP specification version 2025-11-25 describes optional resources, prompts, and tools for LLM applications; it is an interface protocol, not a record model: https://modelcontextprotocol.io/specification/2025-11-25
- ALCE evaluates answer fluency, correctness, and citation quality; a useful source for defining retrieval-grounding evaluation, not a required architecture: https://aclanthology.org/2023.emnlp-main.398/
- Official JSON Schema page and ALCE paper were directly fetched; the MCP specification confirms its interface scope and consent/privacy considerations. Direct fetch of W3C PROV pages returned no page content, so this plan does not depend on PROV adoption.
- The `architect` advisory lane failed to start because no configured provider was connected. `ultrabrain` architecture/detail advisory and the explorer/librarian lanes completed; their output was treated as advisory and checked against repo/source evidence.
- Plan Consultant review completed read-only: it recommended a dependency-free constrained frontmatter grammar, type-specific required fields and relation targets, explicit ID/revision rules, note-by-note disposition, stale-view and approval invalidation, offline packet tests, and explicit deferral of acquisition/retrieval/backtest runtimes.
- Consultant-specific closure cases include duplicate IDs, malformed metadata, incompatible/dangling relations, case-fold filename collisions, unknown rights, missing human approval, stale revisions, exposed holdouts, restricted synthetic records, reproducible generated outputs, and failed/partial acquisition not becoming zero or “research ready.”
- `git status --short` showed modified `Research/.obsidian/graph.json` and `Research/.obsidian/workspace.json` at inspection time, plus this planner's untracked `.omo/` artifacts. Their provenance is not established; leave the two Obsidian files untouched and keep all plan work scoped to the agreed vault files.

## Decisions (with rationale)

- On October 24, 2026, the user requested that the plan require pushing the project to `https://github.com/TeenCo/Quant` after every implementation wave. The plan now defines one allowlisted, tested commit and a non-force push per wave (todos 18-21) to `origin/ulw/llm-research-library`, while keeping `main` unchanged. A branch-choice prompt timed out; per the user's instruction to continue using best judgment, use one dedicated feature branch rather than pushing wave commits to `main`.
- Read-only repository audit before this amendment found `origin` at `https://github.com/TeenCo/Quant.git`, `main` matching `origin/main` at `54c665de834d17ef08a2bfafd5c1e65f18d7a154`, modified user `.obsidian` files, and a separate dirty wave-three worktree. The plan forbids staging those user changes and any LSE/raw-data paths; future executors must verify task ownership and exact allowlists before publishing.
- Final read-only boundary audit found 14,994 tracked paths under `lse_daily_series/`, one under `lse_reference_exports/`, 14 under `lse_catalog_snapshot/`, and two archived-chat JSON files. The plan's earlier planning-time count says 14,993 under `lse_daily_series/`; this one-path count discrepancy does not alter the path-level exclusion or allowlist policy.
- The previously approved Plan Reviewer digest is stale because this plan changed. A fresh reviewer is required before handoff. Plan Consultant was unavailable because its workflow gate requires an explicit `/skill:ulw-plan` request; do not treat the earlier review as approval of this amendment.
- Intent is CLEAR: the user defined the destination (LLM-assisted research and eventual backtesting) and immediate objective (granularize into a dictionary-like library).
- Classification is Architecture-scale because this changes the project's long-term data model, audience, and future interface boundaries.
- High-accuracy review is required by default for the completed plan; no user opt-out was given.
- Opening renderer is one-by-one under the cold-start stance (no planning-style memory episode was available); the user may switch to batch mode.
- The user chose a compiled, Markdown-first canonical model: atomized, typed Obsidian records remain authoritative; generated indexes, machine manifests, and context packets are derived views. Operational acquisition state remains owned by its existing manifest.
- Claim identity, evidence assessment, source revision, dataset fitness, hypothesis, experiment specification, and run outcome must remain distinct; model inference and user-provided leads can be recorded without being promoted to verified evidence.
- The user explicitly set granularization as the current task; production retrieval services and executable backtesting are later consumers unless the topology lock changes that scope.
- Final read-only boundary audit found 14,994 tracked paths under `lse_daily_series/`, one under `lse_reference_exports/`, 14 under `lse_catalog_snapshot/`, and two archived-chat JSON files. The plan's earlier planning-time count says 14,993 under `lse_daily_series/`; this one-path count discrepancy does not alter the path-level exclusion or allowlist policy.
- Topology is resolved from the user's explicit current-scope statement: C1-C4 are active for this plan; C5 records requirements for later handoff only, not runtime implementation.
- The user explicitly answered “Library first (Recommended)” to the topology fork; an actual LLM retrieval endpoint and executable backtest engine are out of scope for this plan.
- The user reviewed the summary-level plan and marked it satisfactory; proceed to the detailed plan.
- The user chose a human gate for final “validated edge” status: LLMs may intake, research, and draft assessments, but a human approves the label after explicit evidence/data/statistical/robustness/implementation gates pass.
- Human approval metadata is an auditable assertion, not an authentication system; the validator can require an approver and exact revisions but must not claim to prove the named person actually approved them.
- No paid infrastructure or new external runtime dependency is needed for this library-first plan; preserve LSE privacy/rights and require explicit authorization for any future external exposure or data execution.
- Verification strategy: tests-after, using deterministic agent-executed checks for record/schema/link/source integrity, privacy boundaries, and representative retrieval packets; no existing test framework or dependency setup was found, so avoid unnecessary dependencies.
- No implementation, acquisition, or vault edits are authorized in this planning session.

## Plan Reviewer Round

- Round status: approved; round 3 of 5; round ID: `06e73668-7b21-4287-9cb6-690aa7ebaa28`.
- Target path: `.omo/plans/llm-research-library.md`; bound digest: `f53c2a942c66e5fa14276134ec61b184dc0bc687ee421867f1346fd971ac49a2`.
- Workspace root: `C:\Users\Dell\desktop\quant`; runtime home: unknown, kept null.
- Pre-read binding used a directory handle for the workspace root, then no-follow relative opens of `.omo`, `plans`, and the regular plan file; all segments passed type/reparse checks, and SHA-256 was computed from bytes read through that final handle.
- Completion must match the plan digest, round ID, launch ID, session receipt, and live file digest; any mismatch is inconclusive and requires a fresh review round.

## Plan Reviewer Convergence Ledger

- The round-3 approval applies only to its recorded digest and is stale after the October 24, 2026 push-policy amendment. A fresh gate review rejected the amendment because tests were not guaranteed to exercise the exact wave-specific commit tree when shared files contained mixed-wave edits. The plan now requires a clean dedicated worktree per wave, reviewed transfer of only wave-owned hunks, staging and allowlist validation before tests, checks for no unstaged or untracked files, an unchanged staged tree after tests, and equality between the tested tree and the eventual commit tree. At that stage, a fresh independent review was still required before handoff.
- Fresh gate review approved the corrected plan at SHA-256 `d1b5baf5b50626d0cef935041e08c9e4d9ae3a8dadc9a08dffcd2e2e49bb0ad8`. Reviewer session `st_01a16d92` confirmed the mixed-wave isolation and exact tested-tree/commit-tree requirements close the blocker; no remaining blockers were found. The older Plan Reviewer approval still binds only to its recorded earlier digest. At that point, the fresh Plan Reviewer round remained required; approval covers the plan only, not implementation or execution evidence.
- The user explicitly invoked `/skill:ulw-plan` on October 24, 2026, opening the plan-review gate. Plan Reviewer session `st_01a16d9d` rejected the plan at digest `d1b5baf5b50626d0cef935041e08c9e4d9ae3a8dadc9a08dffcd2e2e49bb0ad8`: task 6 was checked complete despite the existing validator lacking `--check-staged-allowlist`, and the validator CLI requires `--report`. The plan now reopens task 6, records the missing capability and its dependency on wave-one publication, and supplies the required `--report` argument in each active wave gate. Round 6 subsequently resolved this finding; the separate gate-review approval did not replace Plan Reviewer approval.
- Plan Reviewer session `st_01a16da3` reviewed digest `b6c653dff222e29d2baa74b486ecd67a4cd06cbb16d0f7170ce01c843ad4d934` and rejected one further blocker: todo 9's QA command lacked the required `--report` and did not assert the report's validity. The plan now supplies `<attemptDir>/task-9-validation.json` and requires exit code 0, `valid: true`, and no diagnostics there. This was round 5 of the default limit.
- After the round-5 correction, the current plan digest was `b0731c79d3797e13b4a75f491aba8703bc0ecefdd6938b790a84036dd8efc927`; round 6 below binds to that same digest.
- Following the user's repeated direct instruction to continue toward the binding goal, one additional Plan Reviewer round was run (round 6 only; no unlimited extension). Session `st_01a16da9` returned `[OKAY]` for plan digest `b0731c79d3797e13b4a75f491aba8703bc0ecefdd6938b790a84036dd8efc927`, with no blocking contradictions. Its note is retained: todo 6 must complete and pass staged-allowlist tests before gate 18. The task receipt did not expose a separate launch ID; session and digest are recorded as provided.
- Round 1: plan hash `c7b5698cad61ab9eb5d5603e854d16f678fb8423cd3628c11bc82401fa92e96c`; round ID `8f3650d2-a44c-4b31-99cc-70544aeddd2a`; launch ID `b45b533d-7a67-41d3-8a64-afdb8521f335`; reviewer session `st_01a15b4e`; verdict `REJECT`.
- Accepted blocker B1: task 17/F3 did not specify concrete Obsidian interactions, expected results, captured evidence, or protection of modified `.obsidian` files. Eligibility: an ideal-state property (IS-6) lacked an executable proof path.
- Minimal fix: specify Obsidian navigation (`Ctrl+O` to `index`, follow a migrated link, inspect Properties), inspect a generated packet, compare before/after SHA-256 values for protected `.obsidian` files, and capture screenshots/hashes.
- Round-1 non-blocking notes: none. Reviewer stated all ten ideal-state rows mapped and reported only B1.
- The eligible blocker ledger is frozen after round 1; round 2 checks B1, regressions from its fix, and only new findings that meet blocker eligibility.
- Round 2: plan hash `46f39ddc8a552efe669dd9d5bd45e2c1a38435769a12561d830274c1522227bf`; round ID `9618955a-c018-4b40-bb88-6a23783c820d`; launch ID `b9f2841d-dd7d-42d1-8461-44bb40012377`; reviewer session `st_01a15b54`; live digest matched; verdict `REJECT`.
- B1 is resolved. Accepted blocker B2 is a regression from the F3 fix: opening notes in the original Obsidian vault can modify its `workspace.json`, contradicting the explicit protected-file requirement. Eligibility: concrete compatibility/ideal-state QA risk.
- Minimal fix: run the UI inspection on a byte-identical temporary staging vault containing only the allowed Markdown/generated artifacts and no copied `.obsidian` or raw payloads; hash the original protected files before and after and require no change. The staging app may write its own workspace files.
- Round-2 non-blocking notes: none. Round 1's blocker ledger remains frozen except for this accepted regression.
- Round 2: plan hash `46f39ddc8a552efe669dd9d5bd45e2c1a38435769a12561d830274c1522227bf`; round ID `9618955a-c018-4b40-bb88-6a23783c820d`; launch ID `b9f2841d-dd7d-42d1-8461-44bb40012377`; reviewer session `st_01a15b54`; live digest matched; verdict `REJECT`.
- Accepted blocker B2 was fixed with the smallest scoped change: create a temporary staging vault from Markdown/JSON artifacts only, omit original `.obsidian` and raw data, perform the Obsidian UI review only in that staging vault, and verify the original protected-file hashes remain unchanged.
- Round-2 non-blocking notes: none. No scope was added; round 3 checks B1/B2, regressions, and only any new findings that meet blocker eligibility.
- Round 3: plan hash `f53c2a942c66e5fa14276134ec61b184dc0bc687ee421867f1346fd971ac49a2`; round ID `06e73668-7b21-4287-9cb6-690aa7ebaa28`; launch ID `95ebc5c6-756e-462c-977c-d72607e0e817`; reviewer session `st_01a15d69`; live digest matched; verdict `OKAY`.
- Both accepted blockers are closed. No non-blocking reviewer notes remain; the reviewer confirmed all ten ideal-state rows map to implementation tasks and QA scenarios.

## Scope IN

- Reframe the vault purpose and success criteria from intern curriculum to LLM-consumable quant research knowledge library.
- Specify granular record types, stable IDs, links/relations, provenance, evidence status, temporal semantics, rights, and validation expectations.
- Inventory current notes and map, split, or retain them according to a consistent concept/claim/source/hypothesis/data/method/experiment/result taxonomy.
- Define future-LLM retrieval and research/backtest handoff requirements without presuming a specific runtime.
- Add agent-executable QA expectations for schema validity, identity/link integrity, source-grounding, and privacy boundaries.
- Keep current LSE acquisition state and unresolved quality issues explicitly classified as incomplete.
- Assign every existing Markdown note a retain/split/merge/refresh disposition; retain original content or a lossless versioned reference, with no blanket one-file-per-paragraph splitting.

## Scope OUT (Must NOT have)

- Do not claim any strategy is alpha or any acquired data is complete, point-in-time correct, or independently accurate without evidence.
- Do not download, export, redistribute, or publish LSE data or credentials.
- Do not build a production LLM service, vector database, graph database, paid cloud stack, or executable backtesting engine in this granularization phase unless the user later changes scope.
- Do not discard existing notes, source material, or prior append-only log content.
- Do not add an unrequested general-purpose agent, trading system, or external-facing product.

## Open questions

None. Only the approval gate remains open; approval authorizes plan creation, not execution.

## Approval gate

status: reviewed
approach: Produce the complete Markdown-first library-granularization plan with stable typed records, claim-specific provenance, note inventory/atomization, derived retrieval-ready indexes, deterministic QA, explicit future research/backtest contracts, and one tested commit pushed to the dedicated TeenCo/Quant feature branch after every implementation wave. Do not build retrieval or backtest runtimes.
pending-action: hand off the reviewed amended plan; execution requires a separate explicit user request.
<!-- That durable record is the loop guard: on a later turn read it and resume at the gate instead of re-running exploration. -->
