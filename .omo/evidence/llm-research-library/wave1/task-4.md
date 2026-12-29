# Task 4 evidence

## DoneClaim

Created `Research/Research/LLM research record templates.md` with four compact example groups: concept/method, source/source revision, claim, and scoped evidence assessment. The note contains six complete synthetic schema-version-1 records. The source revision pins its source, the claim cites that exact revision, and the assessment targets the exact claim and names the source revision as evidence. No copyrighted source text or raw data is included. No commit was made.

## Checks

- Read the task-4 checkbox, research guidance, schema, and referenced source-template, grading, and reading-access notes.
- Manually checked all six records' common and type-specific fields, scalar/list form, enums, distinct IDs, relation types and pins, and sentinel reasons. The assessment has locator, excerpt review depth, assessor, claim target, `supports` direction, grade and rubric, recency, novelty, limitations, and evidence dependence.
- Independently checked each record's exact key set, revision digest, type-prefixed ID, relation syntax, and reference resolution against the other example records. All six passed; all exact pins resolved.
- Negative cases: missing `assesses`, missing `origin`, and `evidence_grade: "recent"` are invalid under the schema; a grade is not recency. These are conceptual schema checks, not validator results.
- Task-6 validator was not run. `git diff --check` passed with exit code 0. Since the two deliverables are untracked, also ran `git diff --no-index --check -- NUL <file>` for each: both returned the expected diff exit 1, with no whitespace diagnostics; Git emitted only its LF-to-CRLF working-copy warning.

## Adversarial QA

- `dirty_worktree`: final `git status --short` showed the new template and evidence alongside shared changes to the data provenance card, plan, context, schema, and hypothesis/experiment template. Those other paths were not modified here. `git status --short --untracked-files=all -- Research/.obsidian lse_catalog_snapshot lse_daily_series` returned no paths. Raw LSE data was not read or edited.
- `stale_state`: used the named checkbox and current worktree schema/guidance, not older historical status text.
- `misleading_success_output`: inspected the actual Markdown and checked record fields, relations, and hashes rather than relying on patch success.
- Other six ultraqa classes do not apply: this is documentation-only work with no runtime behavior, user-input processing, network access, concurrency, dependency, or application lifecycle change.

## Cleanup and risks

No temporary files or generated data were created. All six displayed records have complete required envelopes/type-specific keys, full hexadecimal digests matching their exact content, and resolvable revision pins. The future validator was not awaited or run.
