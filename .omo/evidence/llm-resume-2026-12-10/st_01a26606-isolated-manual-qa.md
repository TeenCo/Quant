# Task 10 isolated synthetic controls

## manualQa

### surfaceEvidence

| Scenario | Criterion | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| positive | Task 10 valid pinned approval chain | Validator CLI | R `cases.positive.argv` | PASS: exit 0, valid, no diagnostics | R |
| incomplete | Task 10 incomplete hypothesis | Validator CLI | I `argv` | PASS: removed the falsifier and rebuilt all dependent pins; exit 1, only missing `falsifier` and `research_stage` diagnostics | I |
| missing-source-revision | Task 10 exact source revision | Validator CLI | R `cases.missing-source-revision.argv` | PASS: only `source_revision.md` removed; exit 1, missing exact pin and `research_stage` diagnostics | R |
| absent-approval | Task 10 approval presence | Validator CLI | R `cases.absent-approval.argv` | PASS: only `approval.md` removed; exit 1, sole diagnostic is `research_stage` | R |

### adversarialCases

| Scenario | Criterion | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|
| incomplete | Task 10 | Required field removed | Reject `validated_edge` with otherwise current pins | PASS on clean replay | I |
| missing-source-revision | Task 10 | Missing exact dependency | Reject `validated_edge` with approval record still present | PASS | R |
| absent-approval | Task 10 | No approval record | Reject `validated_edge` despite otherwise valid chain | PASS | R |

### artifactRefs

| id | kind | description | path |
|---|---|---|---|
| R | JSON | Exact reports, argv, exit codes, fixture hashes and cleanup. The initial incomplete case had stale pins and is superseded by I. | [st_01a26606-isolated-results.json](st_01a26606-isolated-results.json) |
| I | JSON | Exact clean replay report, argv, pins, exit code and cleanup | [st_01a26606-incomplete-replay.json](st_01a26606-incomplete-replay.json) |

Both scratch directories were removed. The worktree status and diff fingerprints, Git index hash, and HEAD matched before and after each run. No navigation or migration audit was repeated.
