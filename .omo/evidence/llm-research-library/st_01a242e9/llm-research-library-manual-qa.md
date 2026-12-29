# manualQa — index inventory handoff, st_01a242e9

Worktree: `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`. The JS SDK status returned `ULW_LOOP_PLAN_MISSING` and no currentAttemptDir. Evidence is under the caller's `.omo/evidence/llm-research-library/st_01a242e9/` directory. Commands below run from `C:/Users/Dell/Desktop/quant` unless specified.

## surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Live index, exact live row and handoff comparison; ledger 223–227 | Python CLI using strict csv.DictReader and index token extraction | `py -3 -B .omo/evidence/llm-research-library/st_01a242e9/preflight.py`; `py -3 -B .omo/evidence/llm-research-library/st_01a242e9/order_probe.py` | PASS: two stale-case references and one missing portfolio link. Historical position differs; nine other token pairs are outside scope. | E1, E5, E6 |
| S2 | Baseline strict product CLI, target-row and global diagnostics | Native validator CLI / JSON | `py -3 -B C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research/Tools/validate_llm_research_library.py --root C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research --strict --report C:/Users/Dell/AppData/Local/Temp/quant-st_01a242e9-index-csv-c18671e2/strict-before.json` | PASS for baseline assertion only: 2.401 s, exit 1, `valid:false`, no target-row diagnostic, 40 missing-inventory diagnostics and one Options `implementation_locator` diagnostic. | E2, E3 |
| S3 | Product write and independent field-by-field csv.DictReader verification | Product CSV / Python CLI | First attempt `py -3 -B .omo/evidence/llm-research-library/st_01a242e9/reconcile.py --apply` stopped before write at historical order assertion; no subsequent product write invocation. | FAIL: no authorized targeted writer available under the file-operation rule, which requires `write` for edits and offers only complete-file replacement. No production before/after comparison. | E1, E4 |
| S4 | Post-edit strict product CLI with external report | Native validator CLI / JSON | Not executed; intended invocation `py -3 -B .omo/evidence/llm-research-library/st_01a242e9/strict_run.py after` requires S3. | FAIL: missing prerequisite of a live edited CSV. Baseline is not a substitute. | E2, E3 |

## adversarialCases

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| A1 | Stale-state replay | Obsolete whole-file precondition | Historical SHA rejects exact-file replay; matching field before-state and exact authorized live tokens allow deriving only the field-level delta. Old whole-cell ordering is not authoritative. | PASS (read-only control): `py -3 -B .omo/evidence/llm-research-library/st_01a242e9/controls.py`. | E1, E4 |
| A2 | Incorrect-target rejection | Valid existing note substituted for expected live token | Reject the wrong target even if that note exists. | PASS (read-only control): `py -3 -B .omo/evidence/llm-research-library/st_01a242e9/controls.py` rejected `[[Machine Learning/Unsupervised learning|Supervised ML: losses, regularization, and target design]]` because it is not a unique exact live token. | E4 |

## artifactRefs

| Id | Kind | Description | Path |
|---|---|---|---|
| E1 | CLI transcript | Actual inventory hashes, preliminary token multiset delta, and live/historical sequence probe | `preflight-result.txt` |
| E2 | CLI summary | Baseline validator invocation, timing, counts, exit status and row filter | `strict-before-summary.json` |
| E3 | Product JSON | Baseline unfiltered strict report | `C:/Users/Dell/AppData/Local/Temp/quant-st_01a242e9-index-csv-c18671e2/strict-before.json` |
| E4 | CLI result | Selected exact fields transcribed from executed read-only stale and invalid target controls | `replay-control-result.json` |
| E5 | Source handoff | Final Task 9 navigation handoff | `C:/Users/Dell/AppData/Local/Temp/quant-st_01a242e8-task9-nav/task-9-llm-research-library.md` |
| E6 | Source handoff data | Task 9 verified input, `index` and unresolved qualified-link entries | `C:/Users/Dell/AppData/Local/Temp/quant-st_01a242e8-task9-nav/verified.json` |

## DoneClaim — blocked, no product edit

Target: `Research/Data/LLM research library inventory.csv`, CSV record 313, row key `index.md`, field `links_to_preserve`. There are 331 data rows. Live file SHA-256 is `5ce595c8c185b6a0fc22b2b71e10665a830a2aa625c01b8f919b41419435cfe0`; historical full SHA-256 was `c9605b457e1a8a326cf9f5bc10fd759fdd964ff71bcfd90afb07a539a39cbb8c`. Current 170-token field exactly matched the historical `before`. The freshly derived candidate has 171 tokens, as does the live index. The exact authorized changes are:

| Before | Intended after (not applied) |
|---|---|
| `[[Machine learning/Supervised learning\|Supervised ML: losses, regularization, and target design]]` | `[[Machine Learning/Supervised learning\|Supervised ML: losses, regularization, and target design]]` |
| `[[Machine learning/Sequence models\|Sequence models: LSTM equations and temporal alignment]]` | `[[Machine Learning/Sequence models\|Sequence models: LSTM equations and temporal alignment]]` |
| Absent | `[[Mathematics/Portfolio construction]]`, immediately after `[[Portfolio construction and estimation risk]]`, not at the tail where the historical handoff placed it. |

Nine pairs would still differ after the candidate delta; see `product_minus_handoff_after` and `handoff_after_minus_product` in E1 for the exact token text. Eight are label-only: reference exports, Order flow, Novy-Marx, Carr Lopez de Prado, Moreira Muir, Davis Fuenzalida Taylor, Rolnick et al, Fisman Hamao Wang. The ninth is the unresolved live index line 184 `[[Sources/Bacry Et Al 2015|Bacry et al. (2015): Hawkes processes in finance]]`; the real note is `Sources/Bacry Mastromatteo Muzy 2015.md`, and the live CSV retains `[[Sources/Bacry Mastromatteo Muzy 2015|Bacry et al.: Hawkes processes in finance]]`. No scope extension or concrete Sources handoff to change it was received. Since the write was blocked, all three authorized discrepancies also remain in the live CSV.

Ledger 224–225's Task 11 and 10 integrations were not restored. Task 10's current `[[Research/Market data|data]]` was observed. No conflicting ownership was detected in ledger 223–227 or the live CSV hash. No product files were changed. The strict validator checks inventory structure and coverage, not `links_to_preserve` content, so its lack of a row diagnostic is not evidence of token equality. The unique Temp directory contains only the retained baseline JSON (no snapshot or fixture was created). Evidence scripts and logs remain under the evidence directory. Missing prerequisite: a sanctioned targeted edit channel or full exact CSV rewrite via the `write` API; then an independent before/after comparison and strict after report are required.
