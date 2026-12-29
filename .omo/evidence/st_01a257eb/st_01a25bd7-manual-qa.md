# manualQa: st_01a25bd7 registration preflight

**Verdict: `STOP_ALREADY_POSTIMAGE` (native exit `2`).** The candidate inventory is exactly the guarded postimage, not the preimage. The patch source matches the guard. Do not apply it again. The preflight did not edit the candidate or invoke a patch applicator.

The JS eval tool was unavailable and `.omo/evidence/ulw` was absent in the caller workspace. This report uses the caller's guard/evidence directory `.omo/evidence/st_01a257eb` as fallback and the child task ID as the filename stem; no toolkit status result is claimed.

## surfaceEvidence

`RUN`, exactly as invoked from `C:/Users/Dell/Desktop/quant`:

```bash
python -B -X utf8 .omo/evidence/st_01a257eb/st_01a25bd7-preflight.py
```

| Scenario ID | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| QA-01 | Compute inventory SHA-256 and length from raw on-disk bytes and classify against both guard states | Windows Python CLI, live candidate filesystem | `RUN` | PASS: postimage; SHA-256 `d2b22f56fcfad9b2f32db44625e4dec99594b5c2b0ed7235d4997364fd9b6935`, 195771 bytes; neither preimage field matches | T, G, Q |
| QA-02 | Verify exact guard-relative patch source path and state | Windows Python CLI, live caller filesystem | `RUN` | PASS: regular file outside candidate at `C:/Users/Dell/Desktop/Quant/.omo/evidence/st_01a257eb/register-77.apply_patch`; SHA-256 `badb7d16a2c52972ffe38425194acc7b294ecdf508f67eb556c02db5e7e4145b`, 27483 bytes; guard digest and target header match | T, G, Q |

## adversarialCases

| Scenario ID | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| ADV-01 | QA-01 | Inventory byte changed at the same length | Classify as `other` even if length matches | PASS: checked against a one-bit in-memory mutation of live inventory bytes | T, Q |
| ADV-02 | QA-01 | Matching digest with incorrect length | Classify as `other` if length does not match the same guard entry | PASS: checked the live digest paired with length plus one | T, Q |
| ADV-03 | QA-02 | Patch byte changed at the same length | Reject byte-modified source against the guard digest | PASS: checked against a one-bit in-memory mutation of live patch bytes | T, Q |
| ADV-04 | QA-01, QA-02 | Duplicate application hazard | On the live postimage, stop at preflight and do not invoke the applicator | PASS: native exit `2`, `STOP_ALREADY_POSTIMAGE` | T, Q |
| ADV-05 | QA-01, QA-02 | HTTP, browser, desktop interaction | No such surface for this local byte-identity preflight | not_applicable: no HTTP or GUI behavior is exercised by the local guard. | — |

## artifactRefs

| ID | Kind | Description | Path (relative to this report) |
|---|---|---|---|
| T | CLI transcript | Captured native output, exact invocation and observed process exit | `st_01a25bd7-preflight-transcript.txt` |
| G | JSON input | Caller-supplied registration guard | `registration-guard.json` |
| Q | QA script | Standalone byte-identity preflight; reads candidate files without applying the patch | `st_01a25bd7-preflight.py` |
