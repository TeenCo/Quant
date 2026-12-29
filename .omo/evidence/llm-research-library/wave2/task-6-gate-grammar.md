# Task 6 approval-gate contract evidence

Date: 2026-10-22.

## DoneClaim

The schema and human-approval guidance now define an exact, schema-version-1-compatible five-gate token contract for every approval claiming `decision: "approved"` and `approval_validity: "current"`. This closes the documentation ambiguity blocking the validator implementation; it does not claim that the concurrently developed validator implements the new contract or that plan checkbox 6 is complete.

Only these assigned files were edited by this executor:

- `Research/Data/LLM research library schema.md`
- `Research/Research/Hypothesis and experiment record templates.md`
- `.omo/evidence/wave2/task-6-gate-grammar.md`

## Inspection and decision

Read plan tasks 3, 5, and 6 in `C:/Users/Dell/Desktop/quant/.omo/plans/llm-research-library.md`, the schema's lifecycle, exact keys, unknowns, reference cardinalities, hash and stale-state contracts, both template approval branches, and the current validator's approval/cardinality/resolution code.

At inspection, `_check_approval` in `Research/Tools/validate_llm_research_library.py` accepted a finding if the gate name and substring `pass` occurred anywhere in it. Consequently, negated prose such as `data gate did not pass` could be mistaken for a passing finding. The schema previously called `gate_findings` free text, so replacing that heuristic required a normative contract, not a guessed parser rule.

Chose a conditional string-token grammar inside the existing list, rather than new fields, nested YAML, a schema-version change, or mandatory rewrites of deferred histories:

- The exact field is `approval.gate_findings`, still a single-line JSON array of strings.
- The approved/current branch requires exactly five items: one each for `data`, `signal`, `robustness`, `implementation`, and `monitoring`.
- Each decoded item is exactly `<gate>|passed|<revision-reference>` with two pipes, case-sensitive full matching, no whitespace/suffix, and only the literal status `passed`.
- Each reference resolves to `run_result` or `evidence_assessment` and occurs verbatim in the same approval's `reviewed_revisions`. Reusing a reviewed evidence revision across gates is allowed; extra evidence goes in the reviewed list/body, not extra gate tokens.
- Existing approved-hypothesis, experiment, run, assessment, graph, and hash requirements remain. The approval/hypothesis and full relation/reviewed dependency closure must have current exact revisions, `shareable`/`local_only` access, and no unresolved rights basis.
- A validated hypothesis requires at least one qualifying approved/current decision pinned to its exact revision. Deferred/rejected/stale/revoked history cannot satisfy that requirement but does not invalidate a separate qualifying approval merely by existing.
- Named approver, role, rationale, scope, review conditions, and decision time must be known. Structural validation cannot authenticate identity/authority, establish actual review, or verify empirical truth.

The evidence-anchor choice is intentional: a dataset description or experiment design alone is not observed evidence that a gate passed. Data/QC findings can be anchored in a run or scoped assessment, with the underlying dataset/variable/design revisions retained as reviewed dependencies. The hypothetical template assumes its `A-approved` assessment covers the described data/QC and rights findings.

## Exact positive example

This metadata fragment is the template's accepted token set under the grammar, type, cardinality, and reviewed-membership checks. The repeated-digit digests are illustrative, not computed hashes of actual evidence records; acceptance of a real approval additionally requires the complete resolved chain and all schema checks.

```text
gate_findings: ["data|passed|evidence_assessment-18888888-8888-4888-8888-888888888888@sha256:1111111111111111111111111111111111111111111111111111111111111111", "signal|passed|run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff", "robustness|passed|run_result-37777777-7777-4777-8777-777777777777@sha256:3333333333333333333333333333333333333333333333333333333333333333", "implementation|passed|run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff", "monitoring|passed|run_result-48888888-8888-4888-8888-888888888888@sha256:4444444444444444444444444444444444444444444444444444444444444444"]
```

Every target above appears verbatim in the template's `P-approved.reviewed_revisions`; that list also contains its exact hypothesis, frozen specification, assessment, and relied-on inputs. Gate order is irrelevant to acceptance but remains hash-significant.

## Rejection, unknowns, and exact staleness

- Replace the first token with `"data gate did not pass"`: reject the approved/current branch. It is prose, has no two-pipe structure or exact evidence reference, and cannot meet data-gate cardinality.
- Replace `|passed|` with `|failed|` or `|unknown|`: reject the approved/current branch. Neither is an accepted status.
- Repeat a gate, omit monitoring, add a sixth item, use `Passed`, append a reason after another pipe, or point to a dataset: reject the branch.
- Use a valid-looking gate reference absent from `reviewed_revisions`: reject the branch. Matching a bare record ID is insufficient.
- Deferred history may retain `gate_findings: ["data gate did not pass; historical publication times are unavailable."]`. It remains history, never a passing token set. An entirely unknown set may use `gate_findings: ["unknown"]` plus `unknowns: ["gate_findings|unknown|Prospective evidence is unavailable; curator must obtain it before review."]`. Existing required fields and reason rules still apply.

Exact stale pin: the signal and implementation tokens both reference
`run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff`.
If current authored content for that identity instead has revision
`sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef`,
the old approval cannot support current `validated_edge` use. A verified permitted snapshot of the old revision preserves historical resolution only. A new review must pin the changed chain; no resolver substitutes the new digest, and no validator silently edits the historical approval or packet. The same rule applies to transitive dependencies, not only the five gate anchors.

## Verification and cleanup

- Compared the amended normative section and the template's approved branch by `read`; they use the same five names, literal status, target types, reviewed membership, rights boundary, and stale semantics.
- Ran in-memory, dependency-free JavaScript checks on the template's actual JSON list: accepted set true; deceptive prose rejected; failed status rejected; duplicate gate rejected; all gate references present in the illustrative reviewed list. These are contract QA probes, not a run of the production validator.
- Compared every original fenced block in both documents with its amended document: all preserved byte-for-byte as read. The canonical concept example still computes to `sha256:d908cab9fd6e4faa68fdeb17ba5f9a56a7f8471857752f7b14b44ce8cba296e7` after removing only its own revision line.
- `git -C C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2 diff --check` returned exit code 0 with no output after the contract/template changes. The assigned documents were already untracked sibling-work artifacts, so ordinary Git diff does not inspect their content; direct read comparison and in-memory fence/hash checks supplement it.
- Scoped `git status --short --` for the three assigned paths returned exit code 0 and showed the schema and template as untracked before this evidence note was added. Existing sibling work was present at baseline in the data card, plan/context, inventory, templates, tests, parser/validator, evidence directory, and Python bytecode directory; it was not edited or cleaned by this executor.
- No parser, validator, test, inventory, log, raw data, or Obsidian state was edited; no commit, acquisition command, package installation, or server was created. Production tests and validator acceptance are left to the active implementation worker, not represented as passed here. No temporary files or running processes require cleanup.
