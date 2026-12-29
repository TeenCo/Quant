# manualQa — st_01a26232

Caller evidence directory used: no ULW loop was indicated (prior QA reports `ULW_LOOP_PLAN_MISSING`); no JS eval tool was exposed to re-query SDK status.

Invocation P: `cd 'C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation' && python -B -X utf8 'C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/markets-registration-probe.py'`. Compact confirmation: same command with `set -o pipefail &&` before `python` and `| awk 'NR<=38'` appended.

## surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Exact inventory delta | Python CLI, live CSV bytes | P and compact confirmation | PASS: removing only contiguous rows 159–170 after the specified anchor reproduces baseline SHA-256. | A1, A2 |
| S2 | All 12 paths, titles, routes and statuses | Python CLI, parsed live CSV and note pairs | P and compact confirmation | PASS: exact paths and titles, pending, reserved, direct reciprocal links. | A1, A2 |
| S3 | Exact caveats in shared four | Live original and typed Markdown, manual comparison of CLI output | P | FAIL for standalone transfer: four specific qualifications are retained in linked originals but not explicit in the typed chains. | A1, A2 |

## adversarialCases

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| ADV1 | Inventory uniqueness | Duplicate and case collision | Exact and case-folded paths are unique in the live postimage. | PASS | A1, A2 |
| ADV2 | No original promotion | Status or unrelated row drift | 22 original Markets rows remain pending and all pre-existing CSV bytes survive. | PASS | A1, A2 |
| ADV3 | Caveat preservation | Semantic omission | Specific qualifications remain explicit when reading typed chains alone. | FAIL: see per-chain differences. | A1, A2 |
| ADV4 | Inventory uniqueness | Patch-replay idempotence | No replay needed for a static, read-only postimage audit. | not_applicable: no supported replay workflow is under test. | — |

## artifactRefs

| ID | Kind | Description | Path relative to caller evidence directory |
|---|---|---|---|
| A1 | Markdown evidence | Observed hashes, per-record results, and manual caveat comparison | `markets-registration-independent.md` |
| A2 | Python CLI probe | Reproducible byte-removal and live-note checks; emits exact note text for review | `markets-registration-probe.py` |
