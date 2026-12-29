# Task 9 inventory patch: independent manual QA

The applied three-edit inventory patch matches the expected bytes and live Markdown. **Both native strict scopes fail**: the narrow scope returns 0 typed records and the expanded scope returns 58; both exit 1 with `valid: false`. The exact global diagnostic multiset is unchanged from both saved baseline JSON artifacts: 77 missing inventory rows (53 Sources, 24 Markets) and three separate `implementation_locator` errors; zero other diagnostics and zero added or removed diagnostics. This is a patch acceptance result, not full Task 9 navigation or strict acceptance.

`agentToolkit.status()` returned `ULW_LOOP_PLAN_MISSING` when evaluated through the bundled Bun CLI (no JS eval tool exposed). The matrix and helper evidence use the caller workspace's `.omo/evidence/st_01a257e6/` fallback. `A` below was newly created outside both worktrees. All invocations ran from the candidate. No product edits, staging, commits, network or provider raw-data access.

## Exact invocations

```bash
cd 'C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation'
A='C:/Users/Dell/AppData/Local/Temp/quant-st_01a257e6-task9-qa'
export PYTHONDONTWRITEBYTECODE=1
# N1
python Research/Tools/validate_llm_research_library.py --root Research --paths Research/Mathematics Research/Economics Research/Econometrics "Research/Machine Learning" --strict --report "$A/task-9-validation.json"
# N2
python Research/Tools/validate_llm_research_library.py --root Research --paths Research/Mathematics Research/Economics Research/Econometrics "Research/Machine Learning" Research/Records/Mathematics Research/Records/Economics Research/Records/Econometrics "Research/Records/Machine Learning" --strict --report "$A/task-9-expanded.json"
# V
python -B -X utf8 "C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e6/verify-task-9.py" "C:/Users/Dell/AppData/Local/Temp/quant-st_01a257e6-task9-qa"
```

N2 selected 24 Mathematics, 2 Economics, 20 Econometrics, and 12 Machine Learning records from the corresponding `Research/Records/` folders. Both selected lists exactly match the respective projections of the full saved baseline. The narrow report is byte-identical to the narrow pre-patch baseline report.

Each of the following separate locator diagnostics reports `implementation_locator: not_applicable requires one matching unknowns reason`:

- `Records/Markets/Fixed Income/method-8efe65a8-17e5-4f8a-b002-4206a7e245c5.md`
- `Records/Markets/Options/method-1027ac7c-c7d2-407c-b456-d3e3b8ec1fac.md`
- `Records/Markets/Options/method-a109fe38-ccf8-45b7-ab60-1a774f08747f.md`

Both native reports retain all 77 exact missing paths and all locator details.

## manualQa

### surfaceEvidence

| Scenario id | Criterion reference | Surface | exact invocation | verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Task 9 restart: expected CSV bytes and only three replacements | Local filesystem / parsed CSV | V (exact command above) | PASS: SHA-256 `cdcaf3276bb8e5bbf444215f673e2ba06e0c2d27f53f87582666321fb1ca7dea`, 169468 bytes, no BOM, no CRLF or CR, 332 LF, 331 distinct paths. Reversing precisely three edits in `links_to_preserve` yields the pre-patch SHA-256. | H, T, B3 |
| S2 | Task 9 restart: live link parity and preserved Sources link | Local Markdown, parsed CSV and case-exact filesystem targets | V (exact command above) | PASS: both labeled ML links, the adjacent Mathematics portfolio link and the preserved Cboe Sources link are present in CSV row 313 and Markdown lines 68, 69, 80 and 53 respectively; all four exact paths exist. | H, T |
| S3 | Task 9 restart: narrow native strict scope | Native CLI and JSON | N1 (exact command above) | FAIL: exit 1, selected 0, `valid: false`; 77 global inventory omissions and 3 global locator diagnostics. | T, R1 |
| S4 | Task 9 restart: expanded native strict scope | Native CLI and JSON | N2 (exact command above) | FAIL: exit 1, selected 58, `valid: false`; 77 global inventory omissions and 3 global locator diagnostics. | T, R2 |
| S5 | Task 9 brief: distinguish pre-existing issues from patch regressions | Exact JSON diagnostic multiset comparison | V (exact command above) | PASS: both native report sets exactly equal both saved baseline sets; no new or removed diagnostic. | H, T, R1, R2, B1, B2 |

### adversarialCases

| Scenario id | Criterion reference | Adversarial class | Expected behavior | verdict | artifactRefs |
|---|---|---|---|---|---|
| A1 | S2 | Case-insensitive filesystem masking stale spelling | Reject both old `Machine learning/` targets despite Windows path lookup behavior. | PASS: both old tokens failed exact resolution and the link rule when substituted in memory. | H, T |
| A2 | S2 | Missing required index link masked by a present target | Reject missing portfolio route even when the destination file exists. | PASS: deleting the token in memory independently from Markdown and CSV causes each respective check to fail. | H, T |
| A3 | S3, S4, S5 | Narrow scope or clean patch hides global errors | Report diagnostics separately and fail strict in both scopes despite different selected counts. | PASS: both fail with the same exact 77 omissions and three locator diagnostics; neither nonzero exit attributed to the patch. | T, R1, R2, B1, B2 |
| A4 | S2 | Record-to-topic backlink change | not_applicable: this patch changes only outgoing index link tokens in the CSV and assigns no new record-to-topic route. | not_applicable | — |

### artifactRefs

| id | kind | description | path |
|---|---|---|---|
| H | Reproducible CLI helper | Byte and link checks, link negative controls, exact report comparisons | `C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e6/verify-task-9.py` |
| T | Observed CLI output | Native invocation and exit transcript plus parsed observations | `C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e6/observed-output.txt` |
| R1 | Native JSON report | Narrow scope, exact diagnostics | `C:/Users/Dell/AppData/Local/Temp/quant-st_01a257e6-task9-qa/task-9-validation.json` |
| R2 | Native JSON report | Expanded scope, exact selected records and diagnostics | `C:/Users/Dell/AppData/Local/Temp/quant-st_01a257e6-task9-qa/task-9-expanded.json` |
| B1 | Saved baseline native JSON | Pre-patch narrow diagnostics, read and compared directly | `C:/Users/Dell/AppData/Local/Temp/quant-st_01a257e2-task9.XWErNb/c3-baseline.json` |
| B2 | Saved baseline native JSON | Full baseline diagnostic and record lists, read and compared directly | `C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e1/strict-native.json` |
| B3 | Saved QA artifact | Pre-patch inventory file hash independently recorded before patch integration | `C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e1/reconciliation.txt` |
