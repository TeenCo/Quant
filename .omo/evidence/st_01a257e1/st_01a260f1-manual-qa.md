# Independent Markets post-apply QA — st_01a260f1

Worktree: `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`. The applied 15-file patch matches the pinned payload in normalized content. Verified 14 restored wiki routes, four exact `uses` pins, three locator sentinels, and an empty Git index diff. The named preflight evidence contains 15 raw preimage hashes but **zero saved projected postimage hashes**. Direct comparison with saved pre-run projected rows was therefore not triggered; the reconstructed projections below were checked against all 15 live files. The companion postcheck independently serves only as a cross-check of the observed hashes, not as the historical projection baseline.

No product writes, provider calls, full strict run, staging, or Task 13 acceptance claim. Toolkit status returned `ULW_LOOP_PLAN_MISSING`; artifacts use the caller's `.omo/evidence/st_01a257e1` directory. Commands ran from `C:/Users/Dell/Desktop/quant`.

## manualQa

### surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| QA-01 | Pinned payload and all 15 normalized postimages | Python CLI / SHA-256 | `python -B -X utf8 ".omo/evidence/st_01a257e1/st_01a260f1-markets-check.py"` | PASS: correct payload SHA; reconstructed original raw bytes match all 15 pre-run hashes (seven CRLF and eight LF); forward projections match 15/15 live normalized hashes and 15/15 companion hashes. Zero normalized drift. | T, C, P, F, L |
| QA-02 | 14 restored routes | Local Markdown and filesystem checked via Python CLI | `python -B -X utf8 ".omo/evidence/st_01a257e1/st_01a260f1-markets-check.py"` | PASS: 14/14 full-path wiki links each occur once and resolve to an exact-case Markdown file under Research. | T, C |
| QA-03 | Four exact `uses` pins | Python CLI / native record parser and independent exact resolver | `python -B -X utf8 ".omo/evidence/st_01a257e1/st_01a260f1-markets-check.py"` | PASS: all eight modified records parse without diagnostics and match recomputed revisions; all four hypothesis pins equal the patch's target ID and the parsed live method revision. | T, C |
| QA-04 | Three locator sentinels | Python CLI / native record parser | `python -B -X utf8 ".omo/evidence/st_01a257e1/st_01a260f1-markets-check.py"` | PASS: 3/3 methods have `implementation_locator: not_applicable` and exactly one matching, nonempty reason, equal to the pinned value. | T, C |
| QA-05 | Staged state | Git CLI, invoked by the checker | `git --no-optional-locks -C "C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation" rev-parse HEAD`; `git --no-optional-locks -C "C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation" diff --cached --name-status --no-renames -z` | PASS: HEAD `54c665de834d17ef08a2bfafd5c1e65f18d7a154`, zero staged paths overall and in patch scope. | T, C |

### adversarialCases

All applicable controls ran in the same checker invocation as QA-01, using only live files and in-memory inputs.

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| ADV-01 | QA-02 | Existing destination hides a missing route | Reject each guarded preimage source while the live destination still exists. | PASS: 14/14 absent on guarded preimages, 14/14 present on live sources. | T, C |
| ADV-02 | QA-03 | Stale exact revision for the correct method ID | Resolve the live `uses` reference and reject the four original revisions against those same live methods. | PASS: 4/4 stale references rejected by independent exact-match predicate; not a global validator run. | T, C |
| ADV-03 | QA-04 | Missing or duplicate sentinel reason | Native reason checker must emit the relevant diagnostic for each missing and duplicate reason. | PASS: all six in-memory controls produced exactly the expected diagnostic. | T, C |
| ADV-04 | QA-01 | Reliance on an unrecorded projection | Detect absence of saved projected rows and avoid calling the companion postcheck a pre-run baseline. | PASS: observed 0 saved projected rows and 15 raw preimage hashes; separate companion comparison reported. | T, C, F, L |
| ADV-05 | QA-02 | HTTP, browser, or desktop interaction | The assigned route check is static Markdown-to-file resolution; no UI or HTTP interaction is triggered. | not_applicable | — |

### artifactRefs

| id | kind | description | path |
|---|---|---|---|
| T | CLI evidence | Selected output of the independent run: 15 digests, 14 routes, four pins, three sentinels, negative controls and index | `.omo/evidence/st_01a257e1/st_01a260f1-markets-results.txt` |
| C | Reproducible checker | Independent, read-only checker using `record.values['record_type']` | `.omo/evidence/st_01a257e1/st_01a260f1-markets-check.py` |
| P | Pinned patch | Exact 15-path payload, SHA-256 `a2dc2fd1bdfbdfcb9f26e7455efdd73ec8f59473b5a7230a5187b54a82b76b89` | `.omo/evidence/st_01a257e1/markets-remediation.apply_patch` |
| F | Historical preflight evidence | Raw preimages only; used as whole-file anchors when reversing the exact hunks in memory | `.omo/evidence/st_01a257e1/st_01a25bd9-preflight-evidence.txt` |
| L | Companion postcheck | Secondary comparison with 15 previously reported postimage hashes, not used as the pre-run baseline | `.omo/evidence/st_01a257e1/markets-live-2026-12-10-postcheck.txt` |
