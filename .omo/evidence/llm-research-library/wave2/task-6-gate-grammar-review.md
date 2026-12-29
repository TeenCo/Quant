# Independent task-6 approval-gate grammar review

Date: 2026-10-22.
Verdict: **confirmed** for the contract/template edit. No corrective issue found in the reviewed scope. This is not a production validator acceptance claim or completion of plan task 6.

## Sources and scope

Independently read the current worktree documents rather than accepting the executor's DoneClaim:

- `Research/Data/LLM research library schema.md`, especially lines 119-223 and the canonical concept at lines 225-254.
- `Research/Research/Hypothesis and experiment record templates.md`, especially lines 100-118 and 149-224.
- `.omo/evidence/wave2/task-6-gate-grammar.md`.
- `C:/Users/Dell/Desktop/quant/.omo/plans/llm-research-library.md`, tasks 3, 5, and 6 at lines 127-164.

Task 3 requires flat serialization, exact identity/revision rules, and explicit stale resolution. Task 5 requires five gates, exact reviewed evidence, a human decision, and clear limits on authentication and scientific interpretation. Task 6 separately requires validator implementation and runtime tests. The conditional string grammar fits the existing version-1 flat list and adds no key, nested object, relation kind, or packet field. Runtime requirements remain outside this review.

## Contract agreement and rejection rules

The schema's approval key row at line 166 retains `gate_findings` and `reviewed_revisions` as lists. Lines 189-203 require every approved/current approval, not merely approvals of already validated hypotheses, to contain exactly one token for each of `data`, `signal`, `robustness`, `implementation`, and `monitoring`. Each decoded string must wholly match `<gate>|passed|<revision-reference>` with exactly two ASCII pipes, exact case, no whitespace or suffix, and a full type-prefixed UUIDv4 plus lowercase 64-hex SHA-256 reference. The template at lines 114-118 states the same conditional rule.

The schema and template agree that each gate anchor must be a `run_result` or `evidence_assessment`, present verbatim in that approval's reviewed list. Reusing one evidence revision for multiple gates is permitted when its scope supports them. Inputs and designs remain reviewed dependencies, not gate anchors. General list uniqueness still applies; the five gate tokens remain distinct when they reuse an anchor.

I parsed the template's actual single-line JSON field at line 205 and independently checked full-token grammar, five distinct required gate names, evidence-target type/UUID shape, and exact reviewed membership. The positive set returned true. In-memory mutations all returned false: deceptive `data gate did not pass`, `unknown` status, `failed` status, duplicate gate with another anchor, omitted gate, sixth token, dataset anchor, evidence reference absent from the reviewed list, `Passed`, and an extra pipe/suffix. These calculations implement the documented contract only; they do not import or execute the production validator.

Missing references cannot satisfy resolution. A correctly shaped but changed digest remains a stale reference, not permission to substitute current content. Schema line 203 and template line 210 explicitly distinguish historical snapshot resolution from current approval use. The exact example changes the primary run's digest from 64 `f` characters to `0123456789abcdef` repeated four times: both signal and implementation anchors remain old, and the approval must be stale for current use. A matching old snapshot does not reopen the gate. Transitive dependencies receive the same freshness check.

## Manual QA of the actual illustrative approved field

The reviewed list at template lines 188-198 has 11 entries. Each actual gate anchor resolves within the narrative's identity table at lines 161-172 and belongs verbatim to that reviewed list:

| Gate | Narrative target | Exact anchor | Reviewed-list item |
|---|---|---|---|
| data | `A-approved` | `evidence_assessment-18888888-8888-4888-8888-888888888888@sha256:1111111111111111111111111111111111111111111111111111111111111111` | 7 |
| signal | `R-signal` | `run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff` | 3 |
| robustness | `R-robust` | `run_result-37777777-7777-4777-8777-777777777777@sha256:3333333333333333333333333333333333333333333333333333333333333333` | 4 |
| implementation | `R-signal` | `run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff` | 3 |
| monitoring | `R-monitor` | `run_result-48888888-8888-4888-8888-888888888888@sha256:4444444444444444444444444444444444444444444444444444444444444444` | 5 |

This is membership and type resolution within an illustrative narrative, not resolution to authored record bytes. The repeated-digit hashes are explicitly uncomputed. Line 202 makes the data assessment's coverage of data/QC and rights an explicit hypothetical assumption. Lines 155, 208, and 212-214 deny actual approval, empirical alpha, authentication, and hash-verified validator acceptance. No illustrative digest is represented here as an actual evidence-record revision.

## Rights, history, and finite pin construction

Schema line 197 checks the approval itself, approved hypothesis, and recursively reachable relation/reviewed closure for current exact revisions, `shareable`/`local_only` access, and rights basis without an unresolved sentinel. Local-only does not grant redistribution. Template line 116 agrees. A passing token cannot override unknown rights, point-in-time availability, or missing scientific evidence. Approver, role, rationale, scope, review conditions, and timestamp must be known; validation cannot authenticate their truth.

The schema's historical branch at line 201 and template lines 118 and 149-151 preserve deferred/rejected/stale/revoked findings as reasoned prose. The deferred null result stays `evaluated`, not `validated_edge`, and is neither execution failure nor automatic refutation. The singleton `["unknown"]` example requires its matching `unknowns` reason. Historical decisions cannot satisfy the current approval requirement, but their mere existence does not invalidate a separate qualifying approval.

No approval pin cycle is introduced. Schema line 187 already requires a finite acyclic exact-revision dependency graph; line 203 expressly forbids a reverse approval pin on the hypothesis. Gate anchors are subsets of reviewed dependencies. The hypothesis stage is finalized before downstream evidence/approval pins are computed (also template line 116). The narrative's later phrase "promoted" is illustrative, not a license to change hashed stage metadata without repinning and review. There is no new serialized hypothesis-to-approval relation.

## Canonical concept and Git evidence

Independently extracted the complete canonical concept fence, retained its terminal LF, removed only its own frontmatter `revision_id` line, and computed SHA-256 with Bun's built-in hasher. Result:

```text
d908cab9fd6e4faa68fdeb17ba5f9a56a7f8471857752f7b14b44ce8cba296e7
```

This exactly matches the original expected digest documented in the canonical example and the executor evidence. I did not rely on the executor's calculation. An independent pre-edit file copy was not available in the main workspace (the schema path is absent there), so this review does not claim a separate byte-for-byte comparison of every pre-edit fence.

The following read-only Git checks completed in a monitored session with exit code 0:

```text
git -C C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2 diff --check
DIFF_CHECK_EXIT=0
```

Scoped `git status --short --` for `Research/.obsidian/graph.json`, `Research/.obsidian/workspace.json`, `Research/log.md`, `lse_catalog_snapshot`, `lse_daily_series`, and `lse_reference_exports` returned no entries and exit code 0. Scoped status for the schema, template, and executor evidence showed each as untracked; the review report was absent before creation. Accordingly, `diff --check` alone does not inspect those untracked documents, and is not presented as a content-validation substitute.

An initial Python calculation/Git cell timed out without usable output; its results were discarded. The digest and grammar checks above were rerun independently in JavaScript, and the Git results above came from the completed monitored run.

Only this report was written by this reviewer. Concurrent validator, tests, and inventory work was neither edited nor attributed to the contract editor. No production validator, acquisition, package installation, or test suite was run, and no validator runtime behavior is asserted.
