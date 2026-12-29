# manualQa: 77 exact CSV registration omissions

**Registration payload: PASS. Candidate not edited.** [Complete apply_patch payload](register-77.apply_patch) and [machine-readable guard](registration-guard.json) target only `Research/Data/LLM research library inventory.csv`. Apply from the candidate root only if the file's raw byte length and SHA-256 both match the preimage. Feed the payload verbatim to `apply_patch`; the payload's EOF context is not a substitute for the full-file hash guard. Verify the exact postimage hash, byte length and row count afterward. Neither row total includes the header.

| State | SHA-256 | Bytes | Rows |
|---|---|---:|---:|
| Preimage, including Task 9 repair | `cdcaf3276bb8e5bbf444215f673e2ba06e0c2d27f53f87582666321fb1ca7dea` | 169468 | 331 |
| Postimage | `d2b22f56fcfad9b2f32db44625e4dec99594b5c2b0ed7235d4997364fd9b6935` | 195771 | 408 |

The payload appends 24 Markets and 53 Sources rows (three recovered verbatim apart from line terminators). It leaves the original CSV bytes as the full postimage prefix, including original-note statuses. Additions follow the scoped allocator order. Markets mirror the blank `links_to_preserve` cells in the migrated ETF/Forex triplets; Sources use the recovered `[[Sources/...]]` allocator convention. Those cells do not create Markdown backlinks. No Markdown fields or routes changed. Strict validation of the external fixture removes all 77 inventory diagnostics and retains exactly the three pre-existing Markets `implementation_locator` diagnostics; full strict validation remains red by design for this CSV-only lane.

The supplied JS eval cell was not available in this executor; no `.omo/evidence/ulw` was present in the caller workspace. Evidence is in the caller's `.omo/evidence/st_01a257eb` fallback. This is not a toolkit status result.

## surfaceEvidence

`RUN` is the exact Bash invocation from `C:/Users/Dell/Desktop/quant`:

```bash
set -o pipefail; python -B -X utf8 .omo/evidence/st_01a257eb/registration-qa.py | tee .omo/evidence/st_01a257eb/registration-transcript.txt
```

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| QA-01 | Guard Task 9 integrated preimage; reconcile the exact 77 omissions | Live filesystem and native validator via Python CLI | `RUN` | PASS: expected SHA/length and 331 rows; live strict diagnostic paths equal both evidence sets and the eligible Markdown minus registered paths | T, G, H, N |
| QA-02 | Verify live identities, unique owners, exact recovered rows, and lane-specific fields | Parsed CSV, typed Markdown, historical artifacts | `RUN` | PASS: 77 unique live IDs and owners match historical allocator data; 24 Markets, 50 derived Sources, 3 exact recovered Sources | T, A, P, S |
| QA-03 | Verify append-only `apply_patch` and unchanged candidate | Guarded in-memory replay of saved payload | `RUN` | PASS: only one CSV target, 77 additions, UTF-8 without BOM and LF; full preimage byte prefix; 408 rows and exact postimage SHA; candidate unchanged | P, G, T |
| QA-04 | Confirm zero registration diagnostics without touching other lanes | Native strict validator on an external temporary fixture | `RUN` | PASS for registration: 80 to 3 diagnostics, same 254 records; all three remaining diagnostics match baseline and concern method fields | T, F |

## adversarialCases

All executed controls below were part of `RUN`.

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| ADV-STALE | QA-01, QA-03 | Stale same-length preimage | Reject changed preimage bytes even if length still matches | PASS | T |
| ADV-REAPPLY | QA-01, QA-03 | Accidental repeat application | Reject already patched bytes before attempting replay | PASS | T |
| ADV-DUP | QA-02, QA-03 | Duplicate masks a missing row | Reject duplicate path even if total row count still matches | PASS | T |
| ADV-PATH | QA-01, QA-03 | Wrong path substituted at equal row count | Reject path set outside the exact omissions | PASS | T |
| ADV-OWNER | QA-02 | Correct path with wrong Sources owner backlink | Reject Sources CSV link to a different allocator | PASS | T, A |
| ADV-LANE | QA-02, QA-04 | Sources convention copied to a Markets row | Reject a nonblank Markets link cell | PASS | T, A |
| ADV-STATUS | QA-03 | Registration mistaken for original-note migration | Reject a pending-to-migrated change to an existing row | PASS | T, G |
| ADV-RESIDUAL | QA-04 | Registration hides authored field failures | Retain all three baseline `implementation_locator` diagnostics and do not claim full strict success | PASS | T, F |
| ADV-UI | QA-03 | HTTP/browser/desktop surface | not_applicable: the change is a local CSV payload with no HTTP or UI behavior. | not_applicable | — |

## artifactRefs

| id | kind | description | path |
|---|---|---|---|
| P | Patch | Complete single-file append-only apply_patch payload | `register-77.apply_patch` |
| G | JSON guard | Exact candidate-relative target, patch SHA, pre/post SHA, sizes and row totals | `registration-guard.json` |
| T | CLI transcript | Live reconciliation, replay, negative controls, strict fixture run and final candidate hash | `registration-transcript.txt` |
| A | TSV data | The 77 paths with live IDs, types, allocators, provenance and exact link cells | `allocation-audit.tsv` |
| F | Native diagnostics JSON | Unchanged unrelated strict validator failures from the postimage fixture | `fixture-diagnostics.json` |
| Q | Executable QA | Reproduction script, `--verify` checks saved payload without regenerating evidence | `registration-qa.py` |
| H | Reconciliation log | Archived scoped paths and owners, checked against the live files and allocations | `../st_01a257e1/reconciliation.txt` |
| N | Native report | Archived exact omissions, checked against a fresh native scan | `../st_01a257e1/strict-native.json` |
| S | Recovered CSV | Original three exact source registrations | `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/.omo/evidence/task12-st_01a242e6/inventory-additions.csv` |
