# Manual QA: Engineering and Sources Markdown lanes — st_01a26111

**PASS:** native global strict validation changed from exit 1 / 3 diagnostics to exit 0 / 0 diagnostics, with the same 254 records. Three owned Markdown files changed. The Wave 3 worktree and the live exact Sources revision were read-only.

The JavaScript toolkit status call returned `ULW_LOOP_PLAN_MISSING`. This matrix and fresh evidence use the caller's `C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/` directory, with the task ID as the filename prefix. Validator invocations ran from `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`; checker invocations ran from `C:/Users/Dell/Desktop/quant`.

## manualQa

### surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| Q1 | Reproduce saved strict baseline | Native Python CLI | `python -B -X utf8 Research/Tools/validate_llm_research_library.py --root Research --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a26111-strict-before.json` | PASS: exit 1, all three expected diagnostics; report byte-identical to the saved report. | B, H, O |
| Q2 | Trace Engineering digest drift and preserve its content and exact concept pin | File bytes, historical patch, native parser via Python CLI | `python -B -X utf8 .omo/evidence/llm-resume-2026-12-10/st_01a26111-run-check.py pre`; same command with `post` | PASS: reproduced both preserved historical raw hashes; accounted for all four inherited wording deltas. Only the revision field changed; actual bytes match the projection. | O, R, C, E |
| Q3 | Establish exact Sources review scope before repinning; preserve claim and assessment meaning | Wave 3 and live Markdown bytes, section headings and native parser via Python CLI | `python -B -X utf8 .omo/evidence/llm-resume-2026-12-10/st_01a26111-run-check.py pre`; same command with `post` | PASS: reviewed note byte-identical; its normalized digest and 2848-byte length match the locator. Source identity and exact source revision differ from Wave 3 only through navigation and dependent hashes/pin. The two owned dependents acquired exact pins and return links; only those fields and the own revisions changed. | O, R, C, S, L |
| Q4 | Verify exact reverse edges and edit boundaries | All eligible live Markdown, local file hashes and read-only Git via Python CLI | `python -B -X utf8 .omo/evidence/llm-resume-2026-12-10/st_01a26111-run-check.py pre`; same command with `post` | PASS: six expected exact edges; no unowned changes needed. Unowned-scope aggregate, CSV, Git index and HEAD matched pre/post; no staged paths. | O, R, C |
| Q5 | Rerun strict on actual edits | Native Python CLI | `python -B -X utf8 Research/Tools/validate_llm_research_library.py --root Research --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a26111-strict-after.json` | PASS: exit 0, `valid: true`, 254 records, zero diagnostics. The interim copy error was corrected back to the original bytes, not rehashed. | F, O |

### adversarialCases

Applicable controls ran in `st_01a26111-run-check.py pre` as in-memory inputs, except A3, which the first strict post-write run actually caught.

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| A1 | Q2, Q3, Q4 | Correct record identity with stale exact revision, internal hash valid | Native strict rejects historical concept pin, historical source revision pin, and both historical claim edges. | PASS: 1, 1, and 2 matching `stale_revision` diagnostics respectively. | O, R, C |
| A2 | Q3 | Reviewed prose changed while locator string stays the same | Refuse to treat the same filename and locator as equivalent review provenance. | PASS: guard rejected changed content at the same locator. | O, R, C |
| A3 | Q2, Q5 | Accidental wording change while updating own revision | Strict rejects the mismatched file; restore original wording rather than blessing it with a new hash. | PASS: interim validator exit 1 on `outputs`; restored `output`; final byte equality and strict exit 0. | O, F, D |
| A4 | Q1–Q5 | HTTP, browser, or desktop interaction | The assigned behavior is static Markdown serialization and exact revision resolution through a CLI; those interactive surfaces are not triggered. | not_applicable | — |

### artifactRefs

| id | kind | description | path |
|---|---|---|---|
| B | JSON | Native strict baseline | `st_01a26111-strict-before.json` |
| F | JSON | Native strict final | `st_01a26111-strict-after.json` |
| O | Evidence summary | Observed CLI outcomes, negative controls, pre/post raw SHA-256 values | `st_01a26111-observed.md` |
| R | Executable checker entry point | Accounts for the full historical-to-live Engineering delta before invoking the checker | `st_01a26111-run-check.py` |
| C | Executable checker source | Native scans and parses, byte and scope checks, negative controls, reverse edges | `st_01a26111-check.py` |
| D | Diagnostic script | Interim method byte comparison that isolated `outputs` | `st_01a26111-write-delta.py` |
| H | Historical JSON | Preserved Markets run used for baseline equality | `../st_01a257e1/markets-live-2026-12-10-strict.json` |
| E | Historical projection | Engineering raw pre/post hashes and exact concept pin | `../st_01a257e3/st_01a25bd8/preflight.txt` |
| S | Historical review | Original local source review scope and independently parsed source-chain revisions | `C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave3/.omo/evidence/wave3/task-12-diebold-mariano-review.md` |
| L | Historical route audit | Establishes the two missing direct dependent return links | `../st_01a257e1/reconciliation.txt` |

**Provenance:** No blocker remains for the local repins. The evidence cannot establish which primary paper version was inspected (none was), earlier note revision history, or any independent empirical support. The Engineering protocol remains unimplemented and unexecuted. No staging, commit, push, payload access, live Obsidian, tool edit or CSV edit. Controls ran in memory with bytecode disabled; no temporary worktree, fixture files, or long-running process were created.
