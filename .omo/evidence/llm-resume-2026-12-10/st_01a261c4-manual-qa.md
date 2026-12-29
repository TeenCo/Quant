# manualQa — st_01a261c4

Caller evidence directory used; no JS eval tool was available.

## surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| T9-1 | Task 9 empirical wording and overview preservation | Local CLI / Markdown | `python -B -X utf8 ../../quant/.omo/evidence/llm-resume-2026-12-10/task9-claims-run.py` from remediation worktree | PASS for the named comparison and four additional annotations; this is not a pass for all inherited assertions | E1 |
| T9-2 | Task 9 static navigation | Local CLI / wiki-link graph | `python -B -X utf8 ../../quant/.omo/evidence/llm-resume-2026-12-10/task9-claims-run.py` from remediation worktree | PASS: 39 overviews, 58 records, 58 bidirectional allocations | E1 |
| T9-3 | Task 9 happy-path native strict validation | Validator CLI | `python -B -X utf8 Research/Tools/validate_llm_research_library.py --root Research --paths Research/Mathematics Research/Economics Research/Econometrics "Research/Machine Learning" --strict --report C:/Users/Dell/Desktop/Quant/.omo/evidence/llm-resume-2026-12-10/task9-claims-validation.json` from remediation worktree (invoked by wrapper) | FAIL: exit 1, global inventory needs reconciliation | E1, E2 |

## adversarialCases

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| T9-4 | Task 9 migration negative fixture | Missing overview return | CLI graph check rejects the pair when the return link alone is removed in memory | PASS | E1 |

## artifactRefs

| Id | Kind | Description | Path |
|---|---|---|---|
| E1 | Observed CLI evidence summary | Preservation, graph, and negative-control outputs | `task9-claims-repair.md` |
| E2 | JSON report | Fresh native strict validation output | `task9-claims-validation.json` |
