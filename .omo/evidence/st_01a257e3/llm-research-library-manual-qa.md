# manualQa — Tasks 10 and 11 documentation migration

Worktree: `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`, `HEAD 54c665de834d17ef08a2bfafd5c1e65f18d7a154`. Criteria: Tasks 10 and 11 in `C:/Users/Dell/desktop/quant/.omo/plans/llm-research-library.md`, including the workflow correction and Engineering inventory handoff. Note paths below are relative to the vault root (`<worktree>/Research`).

**Task 10: FAIL — retained navigation. Task 11: FAIL — split backlinks and a self-contradictory clock example; five originals remain explicitly blocked.** No missing in-scope original file, typed allocation target, or inventory row was found. The native report is red globally; it reports no diagnostics against either migration scope.

## Exact invocations and exit codes

All scenario commands ran from the remediation worktree. Python bytecode writing was disabled. Transcript capture uses `tee` to the external evidence directory; exit codes are those of Python, not `tee`.

| Invocation | Exact command | Exit | Meaning |
|---|---|---:|---|
| A | `PYTHONIOENCODING=utf-8 python -B C:/Users/Dell/desktop/quant/.omo/evidence/st_01a257e3/audit.py` | 1 | Live CSV/Markdown join and navigation identified findings; the script also treats native invalidity as nonzero. Its one-hop probe for merged guides is superseded by B's full routes. |
| B | `PYTHONIOENCODING=utf-8 python -B C:/Users/Dell/desktop/quant/.omo/evidence/st_01a257e3/focused.py` | 1 | Receipt precedes publication by 17,998 seconds. This run also checked full retained routes and the names (not contents) of changed non-Markdown files. |
| C | `python -B Research/Tools/validate_llm_research_library.py --root Research --strict --paths Research/Research Research/Data Research/Engineering Research/Tools Research/Records/Research Research/Records/Data Research/Records/Engineering Research/Records/Tools --report C:/Users/Dell/desktop/quant/.omo/evidence/st_01a257e3/scoped-native.json` | 1 | `valid: false`, `safety_scope: global`; 89 selected records (56 Research, 11 Data, 14 Engineering, 8 Tools), 80 global diagnostics, zero in-scope diagnostics. |

## surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| T10-01 | T10 dispositions, target identity, preserved workflow | Live CSV, Markdown, Git baseline | A | PASS — 32 originals, four retained and 28 split; all 56 allocations uniquely match a typed note and have direct forward and back links. All 30 tracked originals preserve baseline content after normalizing the authorized workflow link correction. CSV row 272 and `Research/Research workflow.md` each have one `[[Research/Market data\|data]]`, zero old tokens, and the target exists. | A-log, C-json |
| T10-02 | T10 retained originals remain navigable | Live vault wiki-link graph | A and B | FAIL — two retained templates have no inbound wiki link at all. | A-log, B-log |
| T10-03 | T10 unverified versus validated; null/failure, exposure history, and costs | Live typed-record fields and authored Markdown | A and B | PASS — seven real hypothesis records remain `draft`/`proposed`; five experiment specifications remain draft and pin the tested hypotheses with search and exposure controls. Workflow, edge/overfitting and template guidance retain cost, failure and null distinctions; positive approval/edge prose explicitly identifies itself as fictional. No migrated result or approval is asserted as empirical evidence. | A-log, B-log |
| T11-01 | T11 all originals dispositioned; integrated Engineering handoff and target identities | Live CSV, Markdown, handoff CSVs | A | PASS — 36 originals with unique rows; 41 references resolve to 33 typed notes; all direct forward links resolve. Handoff status updates, two Engineering additions, and row 302 rationale correction matched live rows. All five unresolved dispositions are explicitly blocked. | A-log, C-json |
| T11-02 | T11 direct split backlinks; retained routes for merges | Live vault wiki-link graph | A and B | FAIL — two split targets have only indirect return routes. All eight merged wrappers have full return routes and preserved script locators; four routes exceeded A's one-intermediary probe but were confirmed by B. | A-log, B-log |
| T11-03 | T11 separate provider rights, advertised/acquired scope, QC, and fitness | Live typed dataset Markdown | A | PASS — all four dataset records record access/rights separately from advertised and acquired coverage, identify QC and its limitations, and keep fitness distinct. The ten-call candle pilot’s `complete` denotes the bounded acquisition; `retrieved_at` and fitness remain unknown and the historical aggregate QC was not rerun. No live `variable` or `transformation` record exists in this scope; the transformation protocol is explicitly blocked, with a method target rather than fabricated output. | A-log, C-json |
| T11-04 | T11 preserve field semantics, clocks and point-in-time usability | Live provenance card and baseline diff, UTC normalization | A and B | FAIL — 34 of 35 tracked originals retain their full original text as a prefix. The changed card adds useful fields but its rewritten example retains an impossible clock order; see exact finding below. | A-log, B-log |
| T11-05 | T11 native strict pass | Native CLI JSON | C | FAIL — the invocation exited 1. All 80 diagnostics are outside Tasks 10/11; this is not evidence of a scoped schema defect. | C-json, B-log |
| T11-06 | T11 no private payload enters the migration | Worktree changed-path Git inventory; documented boundaries | A and B | PASS at the path/metadata surface — no raw/provider payload path in the changed vault names; only Markdown, Python, inventory CSV, a test JSON path, and existing bytecode paths. No provider payload read or acquired. | A-log, B-log |

## adversarialCases

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| T10-A1 | T10 corrected link | Stale target in one of two surfaces | Body and inventory both resolve the corrected link and neither retains `Markets/Market data`. | PASS | A-log |
| T10-A2 | T10 retained note | Orphan despite valid inventory row | Every retained original is reachable from the vault index. | FAIL | A-log, B-log |
| T10-A3 | T10 null/failure and explicit assurance state | Confusing non-significance, failed execution, or fictional approval with empirical validation | Null remains null/inconclusive without a prespecified falsifier/equivalence rule; execution failure is not evaluated; illustrative approval is not live. | PASS on authored documentation | A-log, B-log |
| T11-A1 | T11 split vs merge navigation | Split provenance impossible to return to directly; indirect merge wrappers | Split targets link straight back to their source; merged wrappers remain navigable by an actual retained route. | FAIL for rows 85 and 302; all merged wrappers reachable | A-log, B-log |
| T11-A2 | T11 clock semantics | Mixed UTC/local-zone example | Actual UTC ordering supports publication before receipt before processing; a late feature still misses the decision cutoff. | FAIL — receipt precedes publication | B-log |
| T11-A3 | T11 rights/coverage/QC/fitness | Mistaking a bounded complete acquisition or advertised task counts for valid data and rights | “Complete” does not imply broad coverage, licensed reuse, replicated QC, or research fitness; unknown timing is not guessed. | PASS on live documentation | A-log |

Packet acceptance, runtime promotion/approval, and synthetic F2/H1/H2/H3 scenarios were assigned to separate workers. These documentation outcomes do not grant runtime test credit or replace any of those verdicts.

## Exact findings

- **Task 10: missing inbound navigation.** `Research/Hypothesis and experiment record templates.md` (CSV row 260) and `Research/LLM research record templates.md` (row 261) are present and `retain/migrated` but have no inbound wiki links, including from `index.md`. Outbound links are intact. No missing original, missing typed identity, or unresolved in-scope wiki link was observed.
- **Task 11: two missing direct backlinks.** Row 85: `Records/Engineering/concept-2f493933-1078-42d7-963e-4741d51770bc.md` does not link directly to `Engineering/Manifests tracking security and licensing.md`; return is via `Engineering/Experiment reproducibility.md` or `Records/Engineering/method-03263739-58e7-42eb-add6-83af3543779b.md`. Row 302: `Records/Tools/dataset-1c0e462a-ce4e-405d-9e8f-37f1572cb14d.md` does not link directly to `Tools/Run LSE daily series sync.md`; return is via the dated catalog review or the pilot note. Line 38 of that dataset also still says the CSV rationale uses a mismatched dated link label; row 302's live rationale was already corrected. This is stale explanatory text, not a broken live link.
- **Task 11: inconsistent synthetic clock example.** `Data/Data dictionary and provenance card.md:91-95` (row 58): event `13:29:58Z`, publication `13:30:00Z`, receipt `08:30:02Z`, processing `08:30:05Z`, decision `08:30:04Z` on 2025-02-12. Receipt appears 4h 59m 58s before first publication. The failure is in the authored example; no provider clock was inferred.
- **Task 11: still blocked, not missing rows.** Row 60 `Data/Exhaustive dataset inventory and transformation protocol.md` is `split/blocked`; rows 64–67 are `refresh/blocked`: `Data/LSE bounded schema sample findings 2026-10-18.md`, `Data/LSE catalog coverage review 2026-10-18.md`, `Data/LSE daily series acquisition pilot.md`, `Data/London Strategic Edge.md`. The ten-call dataset explicitly lacks exact retrieval instants, acquired date bounds, product-specific permissions and independently established fitness; those unknowns should not be filled from the calendar date or from advertised/catalog metadata. See `STATE` lines for the precise four dataset identities and their recorded limitations.
- **Unrelated native diagnostics.** 53 missing inventory rows under `Records/Sources/`, 24 under `Records/Markets/`, and three `implementation_locator`/`unknowns` inconsistencies for Markets methods `method-8efe65a8-17e5-4f8a-b002-4206a7e245c5`, `method-1027ac7c-c7d2-407c-b456-d3e3b8ec1fac`, `method-a109fe38-ccf8-45b7-ab60-1a774f08747f`. C-json has the exact full paths and diagnostic messages.

## artifactRefs

Paths below are relative to `C:/Users/Dell/desktop/quant/.omo/evidence/st_01a257e3/` (toolkit status returned `ULW_LOOP_PLAN_MISSING`, so evidence is in the caller's repository evidence area, external to the target worktree).

| id | kind | description | path |
|---|---|---|---|
| A-log | parsed CLI transcript | Live inventory and note join, IDs, revision references, graph checks, original diff, state and handoff matches, diagnostics, zero staged paths | `audit-transcript.txt` |
| A-script | script | Reproducible read-only audit driver | `audit.py` |
| B-log | parsed CLI transcript | Inbound routes, full merge routes, normalized clocks, authored null guidance, changed path metadata | `focused-transcript.txt` |
| B-script | script | Reproducible focused read-only audit driver | `focused.py` |
| C-json | native JSON report | Actual strict validator response, selected identities and all global diagnostics | `scoped-native.json` |

Cleanup: no worktree content or index changes made by this audit; staged paths were zero at start and end. Evidence files retained externally. No acquisition, raw/provider-data access, desktop, stage, commit, or synthetic H/F2 run. Existing worktree files (including other workers' evidence and bytecode paths) were not removed.
