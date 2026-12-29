# Independent validator crash verification

**One-token crash repair: PASS. Strict library validity: FAIL (17 diagnostics).** Inspected the original [repair note](validator-crash-repair.md) and [pre-fix traceback](st_01a261c1-strict-before.log). Read `Research/Tools/llm_research_record_format.py:396-398`; the traceback's undefined `path` is now `relative_path`. The two NFC calls and intervening casefold match the schema at `Research/Data/LLM research library schema.md:215`. The exact worktree blob matches the reported postimage: `4ab885e77fa26e011cffb4c0e18e7921f192649e`.

Ran from `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`:

```bash
python -B Research/Tests/test_llm_research_library.py -v ResearchLibraryTests.test_casefold_and_nfc_path_collision_is_reported ResearchLibraryTests.test_inventory_allows_shared_reserved_merge_ids_before_materialization
python -B Research/Tools/validate_llm_research_library.py --root Research --paths Research/Records --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a261c6-scoped-strict.json
git hash-object --no-filters Research/Tools/llm_research_record_format.py
```

The case/NFC collision assertion passed; the combined unittest run exited 1 because the inventory acceptance test failed independently with two `folder` diagnostics. The scoped CLI did not crash: it wrote [native JSON](st_01a261c6-scoped-strict.json), with global safety scope, 256 `Records/` entries, `valid: false`, and exit 1. Residuals: two digest mismatches (`source-c360f52e-c026-4934-89e6-43f1eda19459` and `source_revision-7802a17c-3cdb-433f-a7b5-33ed59864c7c`), nine stale Sources relations (including repeated findings), four inventory `folder` findings, and two missing inventory rows under `Records/Markets/`: `concept-3247a960-19a3-47b3-abe5-34c2fdf3e512.md` and `method-d64beaec-5878-442e-bfd1-0e74d3a0022e.md`. The missing method row is additional relative to the previous diagnostics artifact; no attribution of the concurrent change was made.

**`root` is the established inventory value** for `Plan.md`, `context.md`, `index.md`, and `log.md` (CSV lines 139, 312-314). The schema path rule governs the stored path and does not define a different `folder` sentinel. The positive inventory test at `Research/Tests/test_llm_research_library.py:545-554` requires clean acceptance of `root` for two top-level files. The `.` fixtures at lines 416 and 534-536 intentionally exercise invalid rows and do not establish acceptance. At `Research/Tools/validate_llm_research_library.py:83-85`, the current comparison uses `Path(path).parent.as_posix()` directly, yielding `.` for top-level notes and rejecting `root`. Thus all four findings reflect the validator's disagreement with the inventory contract, not four rows that should be changed to `.`.

Only root evidence was written; no product edits, staging, commits, push, or raw-data access. [Manual QA matrix](st_01a261c6-manual-qa.md) and [CLI observations](st_01a261c6-cli-observations.txt).
