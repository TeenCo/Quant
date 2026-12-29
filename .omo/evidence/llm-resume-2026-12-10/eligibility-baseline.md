# Offline eligibility baseline — 2026-12-10

Task `st_01a26110`; remediation worktree `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`, HEAD `54c665de834d17ef08a2bfafd5c1e65f18d7a154`. Criteria are HIGH H1–H3 in [the code review](../llm-research-library-remediation-code-review.md). Results below come from fresh CLI runs, not prior receipts. Each CLI operated on a newly generated synthetic record tree. Revisions were computed from the Markdown bytes and downstream pins were regenerated independently of production code.

**Baseline: BLOCK.** H1's live nonsignificant-signal bug did not reproduce; the archive-only labeling gap did. H2 reproduced at the packet and approval boundaries. H3's original `shareable` copy leak did not reproduce, but the builder aborts instead of excluding that source from exploratory output, and a `local_only` copy veto still leaks its synthetic marker.

## manualQa

PASS means the observed behavior met the criterion, not merely that the process ran. FAIL includes both verified product gaps and the separately labeled suite execution blocker. For each CLI row, the cited JSON top-level case's `argv` is the **exact argument vector** (absolute executable, tool, synthetic root/output, and full digest where used); commands ran with the remediation worktree as cwd. The CLI driver invocation was `python -B C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/run-controls.py`.

### surfaceEvidence

| Scenario id | Criterion | Surface | Exact invocation / argv locator | Verdict and observation | artifactRefs |
|---|---|---|---|---|---|
| Suite-validator | Offline suite | Python unittest CLI | `python -B -m unittest discover -s Research/Tests -p test_llm_research_library.py -v` | PASS: exit 0, 49 tests, OK | U1 |
| Suite-packet | Offline suite | Python unittest CLI | `python -B -m unittest discover -s Research/Tests -p test_llm_packet_builder.py -v` | PASS: exit 0, 15 tests, OK | U2 |
| Suite-full | Offline suite | Full discovery including staged-path tests | `python -B -m unittest discover -s Research/Tests -p test_llm*.py -v` (not executed) | FAIL / BLOCKED: five tests require staging in a throwaway Git repo. Missing prerequisite: authorization to stage synthetic paths even in a disposable index. | U1, U2, G |
| H1-boundary | H1 live signal | Validator CLI | A1 `H1-boundary.argv` | PASS: `p=alpha=0.05`, positive, 13 records, exit 0, no diagnostics. | A1 |
| H1-honest-history | H1 live signal | Validator CLI | A1 `H1-honest-history.argv` | PASS: `p=0.42`, `null`, no approval, evaluated hypothesis, 12 records, exit 0. | A1 |
| H1-approved-null, H1-mislabeled-assessment | H1 live signal | Validator CLI | A1 `H1-approved-null.argv`, `H1-mislabeled-assessment.argv` | PASS: both exit 1. Direct signal rejects `rule implies null, run declares null`; assessment signal rejects `rule implies null, run declares supportive` and flags `scientific_outcome`. Both flag `research_stage`. | A1 |
| H1-archive-only | H1 live/archive split | Packet/index CLI | A1 `H1-archive-seed.argv`, `H1-empty-live-index.argv`, `H1-archive-only.argv` | FAIL: live index from empty synthetic tree had zero snapshots; exact archive-only approval returned exit 0 and the same 13-snapshot packet and byte hash as the capture, with no `stale_view` or historical caveat. This proves missing labeling, not restored live eligibility. | A1 |
| H2-timestamp | H2 clock positive control | Validator and packet/index CLI | A2 `H2-timestamp-{validate,root,index,dep,approval-validate,approval-packet}.argv` (six keys) | PASS: exit 0 throughout; captures explicit `2026-10-19T13:45:00Z`, distinct from retrieval `2026-10-21T00:00:00Z`; approved closure has 13 snapshots. | A2 |
| H2-date-only | H2 precision and data gate | Validator and packet/index CLI | A2 `H2-date-only-{validate,root,index,dep,approval-validate,approval-packet}.argv` (six keys) | PASS for local validation (exit 0 with no diagnostics). FAIL for export and approval: all exit 0; exact root/index and exploratory dependency include the dataset, `derived_from` resolves, and the 13-record `validated_edge` chain is accepted and exported with no exclusions. Coverage and retrieval match timestamp control. | A2 |
| H2-legacy | H2 absent precision | Validator and packet CLI | A2 `H2-legacy-{validate,root}.argv` | FAIL at capture: missing field parses as historical documentation (exit 0), but exact root also exits 0 and includes dataset. | A2 |
| H2-retrieval-as-availability, H2-unknown-rights | H2 clock and rights controls | Validator and packet CLI | A2 `H2-retrieval-as-availability-{validate,root}.argv`, `H2-unknown-rights-{validate,root}.argv` | PASS: retrieval alias rejected with `availability_precision` diagnostic and no packet; precise clock with unknown rights parses but export exits 1 `excluded_access`, no packet. | A2 |
| H2-archive | H2 archive precision | Packet CLI | A2 `H2-precise-to-date-{seed,old}.argv`, `H2-date-to-precise-{seed,old}.argv`, `H2-legacy-to-precise-{seed,old}.argv` | FAIL: old exact requests all exit 0 and return the seeded dataset manifest unchanged. Current date-only does not veto an old precise revision; current improvement does not prevent reuse of date-only or missing-proof snapshots. | A2 |
| H3-permitted, H3-restricted | H3 permission controls | Validator and packet/index CLI | A3 `H3-permitted-{validate,root,explore,strict,index}.argv`, `H3-restricted-{validate,root,explore,strict,index}.argv` | PASS: permitted source included with both refs resolved; restricted root and strict produce no packet (`excluded_access`), exploratory and index omit source with `cites` and `based_on` excluded. | A3 |
| H3-conflict | H3 shareable contradiction | Validator and packet/index CLI | A3 `H3-conflict-{validate,root,explore,strict,index}.argv` | PASS for validator flag and blocking root/strict capture: exit 1, `forbidden_copy contradicts access "shareable"`, zero files. FAIL for exclusion-based exploratory/index behavior: both also exit 1 with global `invalid_record`, no output and no typed excluded dependency statuses. | A3 |
| H3-local-veto | H3 explicit veto takes precedence | Validator and packet/index CLI | A3 `H3-local-veto-{validate,root,explore,strict,index}.argv` | FAIL: validator accepts syntactically valid local metadata, but all four export commands exit 0, each embeds the synthetic copied-content marker, and both refs resolve where present. | A3 |
| H3-legacy | H3 legacy export state | Validator and packet/index CLI | A3 `H3-legacy-{validate,root,explore,strict,index}.argv` | FAIL against conservative legacy boundary: missing export-content state is accepted and captured; no explicit permission proof. Fixture itself contains no copied marker. | A3 |
| H3-archive | H3 same-ID veto | Packet CLI | A3 `H3-permitted-to-veto-{seed,old}.argv`, `H3-legacy-to-veto-{seed,old}.argv` | FAIL: replacing current metadata with `local_only` and `forbidden_copy` does not veto either exact archived revision. Both old requests exit 0 and return unchanged earlier bytes. The earlier snapshots themselves have no marker. | A3 |

### adversarialCases

| Scenario id | Criterion | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| H1-approved-null, H1-mislabeled-assessment | H1 | False approval via token or assessment | Non-rejection at `p=0.42 > 0.05` cannot validate exact hypothesis. | PASS | A1 |
| H1-archive-only | H1 | Stale approval fallback | Exact historical root remains readable but explicitly nonfresh. | FAIL | A1 |
| H2-date-only, H2-legacy | H2 | Insufficient precision / missing proof | Metadata can parse; no capture or approval from insufficient clock. | FAIL | A2 |
| H2-retrieval-as-availability | H2 | Clock substitution | Retrieval must not satisfy an independent availability timestamp. | PASS | A2 |
| H2-unknown-rights | H2 | Rights override attempt | Precise clock does not override unknown rights. | PASS | A2 |
| H2-archive | H2 | Historical fallback bypass | Assess both captured precision and current same-ID denial. | FAIL | A2 |
| H3-conflict | H3 | Contradictory access | Flag and deny forbidden bytes; exploratory closure excludes known target without aborting. | FAIL (deny works; exclusion does not) | A3 |
| H3-local-veto | H3 | Copy veto vs local access | No marker in any export; strict closure fails, exploratory references excluded. | FAIL | A3 |
| H3-legacy, H3-archive | H3 | Missing proof / current-veto bypass | No silent permission for unclassified source; current veto applies to the old exact request. | FAIL | A3 |

### artifactRefs

| Id | Kind | Description | Path |
|---|---|---|---|
| A1 | JSON | 7 H1 CLI results, exact commands, fixture pins, reports and manifests | [h1-cli.json](h1-cli.json) |
| A2 | JSON | 24 H2 CLI results with exact commands, reports and manifests | [h2-cli.json](h2-cli.json) |
| A3 | JSON | 29 H3 CLI results with exact commands, reports and manifests | [h3-cli.json](h3-cli.json) |
| U1 | CLI log | Validator discovery result and scratch receipt | [offline-test_llm_research_library.log](offline-test_llm_research_library.log) |
| U2 | CLI log | Packet discovery result and scratch receipt | [offline-test_llm_packet_builder.log](offline-test_llm_packet_builder.log) |
| U0 | CLI log | Initial invocation; packet import failed, replaced by discovery above | [offline-suite.log](offline-suite.log) |
| G | Source | Full-suite prerequisite: `git add` in `stage()` and use across the module | `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research/Tests/test_llm_research_staged_paths.py:17–29,41–126` |
| R | QA driver | Independent synthetic fixture writer and CLI runner | [run-controls.py](run-controls.py) |
| P | QA inspection | Parsed evidence and filesystem absence check | [inspect-controls.py](inspect-controls.py) |
| C | JSON | Worktree and CLI scratch before/after probe | [cleanup-probe.json](cleanup-probe.json) |
| C1 | Receipt | Cleanup scope, checks and retained files | [cleanup-receipt.md](cleanup-receipt.md) |
