# manualQa — st_01a261c3

Using caller's evidence directory (prior receipt reports `ULW_LOOP_PLAN_MISSING`; no JS eval tool is exposed here). Criterion references are Task 14, plan lines 272–278, plus the caller's exact timestamp and byte preservation checks.

## surfaceEvidence

| Scenario ID | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Exact query timestamp | Live Markdown and saved preflight | `functions.read(path=P)`, `functions.read(path=I)`, `functions.read(path=E)` | FAIL — both round to the same second, but neither gives the exact two query times | P, I, E, V |
| S2 | Scoped totals, historical checkpoints, validation limits | Live Markdown and saved preflight | `functions.read(path=P)`, `functions.read(path=I)`, `functions.read(path=E)`; manually sum saved Q buckets as shown in V | PASS | P, I, E, V |
| S3 | Reconstruct originals by removing only inserted bytes | Local Node CLI | `node "C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/lse-notes-byte-check.mjs"` | PASS — both original lengths and SHA-256 hashes match R | B, R, V |

## adversarialCases

| Scenario ID | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| A1 | Task 14 line 278 | Both specified worktree paths absent in recorded preflight | Both live notes report unknown, not zero or complete; scoped reference output zero remains distinct | PASS | E, P, I, V |
| A2 | Task 14 line 278 | Inconsistent task/page row aggregates | Do not infer completeness | not_applicable — saved aggregates agree and the Markdown additions implement no aggregate processing. | E |

## artifactRefs

| ID | Kind | Description | Path |
|---|---|---|---|
| P | Live Markdown | Pilot and historical checkpoint | `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research/Data/LSE daily series acquisition pilot.md` |
| I | Live Markdown | Inventory status and pilot reference | `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research/Data/Exhaustive dataset inventory and transformation protocol.md` |
| E | Saved preflight | Metadata and query evidence, M and Q | `C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/lse-manifest-preflight.md` |
| R | Saved QA receipt | Expected byte lengths and hashes | `C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a261c2-manual-qa.md` |
| B | CLI script | Read-only byte reconstruction and comparison | `C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/lse-notes-byte-check.mjs` |
| V | QA verdict with observed CLI output | Independent narrative, arithmetic and reconstructed hashes | `C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/lse-notes-independent.md` |
