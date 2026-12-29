# manualQa — st_01a261c1

Worktree: `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`. Commands below ran from that directory with CPython 3.14.0. Toolkit status returned `ULW_LOOP_PLAN_MISSING`; artifacts are in the caller-designated evidence directory. The validator and unittest are noninteractive CLIs; evidence is terminal output and native JSON.

Criteria: **C1** reproduce native strict crash before editing; **C2** change only the undefined name and preserve case-folded NFC collision handling; **C3** rerun native strict, distinguish crash repair from corpus validity, and capture exact residuals.

## surfaceEvidence

| scenario id | criterion reference | surface | exact invocation | verdict | artifactRefs |
|---|---|---|---|---|---|
| STRICT-BEFORE | C1 | Native validator CLI, live vault | `python -B Research/Tools/validate_llm_research_library.py --root Research --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a261c1-strict-before.json` | PASS (reproduced `NameError` in `path_key` at line 398; exit 1, no report) | A1 |
| COLLISION-REGRESSION | C2 | Existing unittest, real temporary Markdown files | `python -B Research/Tests/test_llm_research_library.py -v ResearchLibraryTests.test_casefold_and_nfc_path_collision_is_reported` (before and after the edit) | PASS (red with the same `NameError`; green with one test run, exit 0; reversing just the replacement in memory reproduces the preimage byte hash) | A2, A3 |
| STRICT-AFTER | C3 | Native validator CLI, live vault | `python -B Research/Tools/validate_llm_research_library.py --root Research --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a261c1-strict-after.json` | PASS for crash repair and reporting (no traceback; report written with 255 records and 16 diagnostics). Global strict validity FAIL (`valid: false`, exit 1). | A3, A4, A5 |

## adversarialCases

| scenario id | criterion reference | adversarial class | expected behavior | verdict | artifactRefs |
|---|---|---|---|---|---|
| COLLISION-REGRESSION | C2 | Filename case and Unicode canonical equivalence | The existing test creates `Data/Caf\u00e9.md` and `data/Cafe\u0301.md`; the real scan must emit a path collision diagnostic rather than crash or accept both as distinct keys. | PASS | A2, A3 |
| STRICT-AFTER | C3 | Invalid corpus; fail-closed diagnostic reporting | Write a nonempty structured report and return nonzero with `valid: false`; do not crash or silently succeed. | PASS | A3, A4, A5 |

## artifactRefs

Paths relative to this matrix's evidence directory.

| id | kind | description | path |
|---|---|---|---|
| A1 | CLI transcript | Pre-fix strict traceback, exit code and absence of report | [st_01a261c1-strict-before.log](st_01a261c1-strict-before.log) |
| A2 | CLI transcript | Existing collision test before the fix; same error | [st_01a261c1-collision-before.log](st_01a261c1-collision-before.log) |
| A3 | CLI transcript | Post-fix test and CLI output, exit codes and byte-scope verification | [st_01a261c1-postflight.log](st_01a261c1-postflight.log) |
| A4 | native JSON report | Global strict validator output from the repaired CLI | [st_01a261c1-strict-after.json](st_01a261c1-strict-after.json) |
| A5 | diagnostic JSON | Exact ordered diagnostics array from A4, including repeated entries; verified by parsed deep equality | [st_01a261c1-residual-diagnostics.json](st_01a261c1-residual-diagnostics.json) |
