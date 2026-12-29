# Task 2 evidence: typed research-library ontology

Date: 2026-10-21. Scope: plan checkbox 2 only. Result: PASS, subject to the explicitly separate metadata-grammar task.

## DoneClaim

Created `Research/Data/LLM research library schema.md` and this evidence record. No other paths were edited by this executor; no commit, staging, acquisition, external write, or raw-data inspection occurred.

The schema defines the identity envelope; all thirteen types (`concept`, `method`, `source`, `source_revision`, `claim`, `evidence_assessment`, `dataset`, `variable`, `transformation`, `hypothesis`, `experiment_specification`, `run_result`, `approval`); per-type minima; fifteen typed relations; curation and domain-specific lifecycle states; unknown/data-null/scientific-null semantics; and a synthetic evidence chain covering every type. Exact metadata grammar, ID syntax and hash mechanics are left for the grammar executor to append.

## Inputs inspected

Used `functions.read` on the parent plan `.omo/plans/llm-research-library.md`, the root vault's `Research/AGENTS.md`, and the worktree copies of:

- `Research/Research/Source grading.md`
- `Research/Research/Research workflow.md`
- `Research/Data/Data dictionary and provenance card.md`
- `Research/Engineering/Data contracts and lineage.md`
- `Research/Plan.md`

Historical `CONTEXT.md` guidance surfaced by the read tool was checked against Plan: its statement that no downloads had occurred is historical, while Plan records completed bounded samples and ingestion pilots and still-open full acquisition/reference export work. The ontology does not repeat that historical claim or assert current empirical coverage.

## Acceptance and manual QA artifact

Manually reviewed the schema text with `functions.read`, including a bounded reread of its relation, lifecycle, unknown, and synthetic-chain sections. Compared the relation table and example to the four governing source notes:

| Check | Observed result |
|---|---|
| Types and minima | All thirteen named types have additional minima beyond the common identity envelope. Source identity is separate from source revision; evidence judgment is separate from claim. |
| Required relations | `cites`, `reports`, `supports`, `refutes`, `limits`, `derived_from`, `tests`, and `supersedes` all have explicit domain/range rows. Seven additional relations describe version, assessment, evidence, use, execution, output, and approval roles. |
| Claim-scoped grading | Assessment targets exactly one claim and exact evidence revisions; Grade 1 strongest/10 weakest, rationale, rubric, review scope, recency, novelty and independence are explicit. No source-wide grade, probability or alpha inference. |
| Citation adversary | Source revision reports a documentation claim; an assessment supports only that narrow claim. Dataset citation and model-origin hypothesis are never promoted into predictive support. |
| Acquisition adversary | Partially acquired data with unknown rights/fitness blocks the data gate. A later synthetic authorized branch is conditional, not an assertion of real-world fitness or acquisition. |
| Null adversary | Successful execution and scientific null are distinct. The null supports only a claim about the bounded result; a separate claim-specific assessment limits the prediction. No automatic refutation. |
| Workflow gates | All five gates and current human approval pinned to exact evidence revisions are required for `validated_edge`. The example defers approval, and changed dependencies flag stale approval. |
| Lineage | Transformation has explicit input ancestry, output ancestry, clocks/cutoff, units, environment, checks and failure disposition. Data contracts do not become implicit evidence of fitness. |
| Unknown semantics | Unknown, unavailable, not applicable, not evaluated, missing required information, data nulls and scientific nulls have distinct meanings and gate effects. |

Rendered the actual schema content in memory using `Bun.markdown.html`, rather than treating file creation or a command's success as content acceptance. Structural inspection of the rendered HTML found three tables and forty total rows: 14 rows for thirteen types plus header, 16 for fifteen relations plus header, and 10 for nine state dimensions plus header. All thirteen type names and all eight required relation names appeared as rendered code elements. There is no frontmatter yet; this is intentional, not a claim that metadata parsing already works. No Obsidian UI or future validator run is claimed. The table above and the synthetic chain in the schema are the manual QA artifact.

## Commands and exact results

- Baseline `git -C C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave1 status --short`: no output (clean).
- `git -C C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave1 diff --check`: exit 0; no output.
- Explicit untracked-file inspection with `git diff --no-index --check -- /dev/null <schema-path>`: exit 1 because the new file differs from the empty file; no whitespace diagnostics. Git emitted only its repository line-ending warning: LF will be replaced by CRLF the next time Git touches the file. This is not reported as exit 0.
- Status during review: `Research/Plan.md` and `Research/context.md` had concurrent modifications by other wave work; the schema was untracked. These changes were not reverted or edited.
- `git -C <worktree> diff --name-only -- Research/.obsidian lse_catalog_snapshot lse_daily_series lse_reference_exports`: no output. Protected paths were not edited by this task.
- Final scoped checks, after both files exist, are recorded in the final verification entry below.

No automated tests were added or run: this checkbox is prose-only, has no existing behavior tests, and the metadata/parser implementation belongs to later tasks. No LSP diagnostics apply to this Markdown-only ontology.

## Adversarial QA classes

- `dirty_worktree`: baseline status clean; subsequent Plan/context changes are concurrent and untouched. Protected-path diff is empty. Only the schema and this evidence were authored by this executor.
- `stale_state`: historical context was compared with Plan; neither old no-download wording nor metadata/acquisition success is treated as current market evidence.
- `misleading_success_output`: inspected the actual note, typed table, example and rendered HTML structure. Recorded the no-index exit 1 and line-ending warning accurately instead of calling every command green.
- `malformed_input`: not applicable as an executable-input fault; this task introduces no parser or ingestion endpoint. Future grammar/parser fixtures are explicitly separate.
- `empty_input`: not applicable; all four mandatory governing notes were present and inspected, and no empty dataset was interpreted.
- `partial_failure`: not applicable to an executing pipeline; no acquisition, transformation, experiment or multi-output program ran. The hypothetical failed/gated states are documentation requirements, not observed executions.
- `timeout`: not applicable; no service, test harness or long-running process was started.
- `missing_dependency`: not applicable; no package was installed and no new runtime dependency was introduced.
- `permission_denied`: not applicable; only authorized local note/evidence creation was performed. No provider access, publication, raw payload or protected configuration write was attempted.

## Cleanup and risks

No temporary files, background processes, staged files or commits were created. Concurrent worktree changes remain in place. This semantic contract needs the grammar executor's serialization extension and later validator/template integration; their behavior is not certified here. The symbolic example is explanatory and deliberately not a machine-valid frontmatter fixture.

## Final verification entry

Acceptance is recorded for checkbox 2: every named type and required relation is present, and the citation/support, grades/probabilities/alpha, acquisition/fitness and null/refutation cautions are explicit. The executor's final verification checks cover both new files without staging them.

After both files existed, `git diff --check` returned exit 0 with empty stdout/stderr; protected-path `git diff --name-only` returned exit 0 with empty stdout/stderr. Final `git status --short` returned exit 0 and showed only concurrent Plan/context modifications plus untracked `.omo/` evidence and the schema. The explicit evidence-file `git diff --no-index --check -- /dev/null <evidence-path>` returned exit 1 with no whitespace diagnostics and only the same LF-to-CRLF warning. The corrected synthetic chain was reread: `Q-predict` is an explicit claim target for `A-power`, and `T-lag` explicitly records input ancestry. No further semantic edits were needed.
