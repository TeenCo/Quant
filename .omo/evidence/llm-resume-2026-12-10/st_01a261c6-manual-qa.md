# manualQa — st_01a261c6

Invocations are relative to `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`.

## surfaceEvidence

| Scenario ID | Criterion | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| P1 | Exact postimage | Git CLI | `git hash-object --no-filters Research/Tools/llm_research_record_format.py` | PASS: matches reported repair blob | CLI |
| C1 | Collision regression | Python unittest CLI | `python -B Research/Tests/test_llm_research_library.py -v ResearchLibraryTests.test_casefold_and_nfc_path_collision_is_reported ResearchLibraryTests.test_inventory_allows_shared_reserved_merge_ids_before_materialization` | PASS: collision assertion passed | CLI |
| I1 | Inventory sentinel acceptance | Python unittest CLI | Same combined invocation as C1 | FAIL: two `folder` diagnostics for canonical `root` rows | CLI, NOTE |
| S1 | Strict report generation | Validator CLI | `python -B Research/Tools/validate_llm_research_library.py --root Research --paths Research/Records --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a261c6-scoped-strict.json` | PASS: JSON emitted without crash | CLI, JSON |
| S2 | Strict library validity | Validator CLI | Same invocation as S1 | FAIL: exit 1, 17 diagnostics | CLI, JSON |

## adversarialCases

| Scenario ID | Criterion | Class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| C1 | Collision regression | Case and Unicode normalization collision | `Data/Café.md` and decomposed `data/Cafe\u0301.md` generate a path collision diagnostic, not a crash | PASS | CLI |
| S1 | Scoped audit safety | Global errors outside requested output subtree | Scope the record list but retain global inventory errors and exit nonzero | PASS | CLI, JSON |

## artifactRefs

| ID | Kind | Description | Path (relative to this matrix) |
|---|---|---|---|
| CLI | text | CLI output excerpts and exact postimage line | [st_01a261c6-cli-observations.txt](st_01a261c6-cli-observations.txt) |
| JSON | JSON | Native validator report with records and full diagnostics | [st_01a261c6-scoped-strict.json](st_01a261c6-scoped-strict.json) |
| NOTE | Markdown | Independent findings, invocation, and file references | [validator-crash-independent.md](validator-crash-independent.md) |
