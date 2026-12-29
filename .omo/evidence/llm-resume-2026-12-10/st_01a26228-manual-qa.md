# manualQa — st_01a26228

SDK status returned `ULW_LOOP_PLAN_MISSING`; this matrix uses the caller's evidence directory. All vault invocations below ran from `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`.

## surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Exact paths, titles, reservations, reciprocal links | Native Python CLI; live CSV and named Markdown | `python -B -X utf8 C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a26228-check.py` | PASS: all 12 titles and exact IDs read live; all 12 reserved and linked in both directions. | A1, A2 |
| S2 | Register absent paths in `Records/Markets`, pending, via `apply_patch` | Live CSV and Windows tool discovery | `python -B -X utf8 C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a26228-check.py`; `command -v apply_patch`; `where.exe apply_patch` | FAIL: all 12 rows absent, and the required patch tool was not exposed or found on PATH. No patch applied. | A2, A3 |
| S3 | Reconcile stale Bacry token only if present | Native Python CLI; live index and parsed CSV | `python -B -X utf8 C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a26228-check.py` | PASS: both already use `Sources/Bacry Mastromatteo Muzy 2015`; target exists. | A2 |
| S4 | Whole-vault strict | Native validator CLI | `python -B -X utf8 Research/Tools/validate_llm_research_library.py --root Research --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a26228-strict.json` | FAIL: exit 1, `valid: false`; all 12 diagnostics are the exact missing shared Market rows. No other strict diagnostics in this run. | A3 |

## adversarialCases

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| ADV1 | Register only if absent | Duplicate registration on reapply | Existing entries must not be overwritten or duplicated. | FAIL: reapply could not run; an available `apply_patch` and first registration are missing prerequisites. Live precheck found no duplicate CSV paths. | A2 |
| ADV2 | Do not promote overviews | Out-of-scope status changes | Workspace and owner pending statuses must survive the patch. | FAIL: post-patch comparison could not run without `apply_patch`; live baseline confirms all 18 workspace and four original owner rows pending. | A2 |
| ADV3 | Conditional Bacry reconciliation | Already-canonical link | Preserve the existing canonical link and alias rather than rewriting the row. | PASS: canonical live and CSV targets resolved; no edits made. | A2 |

## artifactRefs

| ID | Kind | Description | Path relative to evidence directory |
|---|---|---|---|
| A1 | Python probe | Exact-path, title, reservation, reciprocal-link, status and Git checks | `st_01a26228-check.py` |
| A2 | CLI output | Live parsed preflight; per-record title, ID, registration count and links; HEAD and empty staged/unmerged lists | `st_01a26228-before.log` |
| A3 | JSON | Whole-vault native strict report | `st_01a26228-strict.json` |

Cleanup: HEAD remained `54c665de834d17ef08a2bfafd5c1e65f18d7a154` and staged/unmerged lists were empty at preflight and after strict. No change to CSV, notes or tools; no raw-data reads or staging. Only caller-directory evidence was retained. Pending dispositions remain open; the strict report does not certify semantic migration completeness.
