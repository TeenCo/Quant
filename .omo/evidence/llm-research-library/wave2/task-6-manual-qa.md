# Task 6 manualQa matrix

Date: 2026-10-23. Workspace: `C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2`. No ulw-loop attempt directory was available through the supplied tools (no JS eval tool); artifacts use the caller's `.omo/evidence/wave2/` directory. This is a CLI and data-shaped validator, so its real surfaces are Python CLI invocations and inspected JSON reports, not HTTP or browser UI. Test observations are independently checked against the current parser, validator, fixtures, and direct CLI artifacts; the older task-6 summary was not treated as proof.

## surfaceEvidence

| Scenario ID | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Plan task 6: standard-library unittest suite | Python unittest CLI | `python -m unittest discover -s Research/Tests -p "test_*.py" -v` from worktree root | PASS: 43 tests, zero failures/errors/skips, exit 0 | A1 |
| S2 | Plan task 6: valid fixture returns zero with JSON | Python validator CLI + JSON report | `python Research/Tools/validate_llm_research_library.py --root Research/Tests/fixtures/valid --strict --report .omo/evidence/wave2/validator-valid-current.json` | PASS: exit 0; one canonical concept record, computed revision, no diagnostics, `valid: true` | A2, A1 |
| S3 | Plan task 6: invalid fixture returns nonzero and repairable JSON | Python validator CLI + JSON report | `python Research/Tools/validate_llm_research_library.py --root Research/Tests/fixtures/invalid --strict --report .omo/evidence/wave2/validator-invalid-current.json` | PASS: exit 1; `concept.md` and ID reported with `schema_version` and `revision_id` causes; `valid: false` | A3, A1 |
| S4 | Plan task 6: strict vault traversal/inventory | Python validator CLI + JSON report | `python Research/Tools/validate_llm_research_library.py --root Research --strict --report .omo/evidence/wave2/validator-vault-current.json` | PASS: exit 0, empty diagnostics, `valid: true`; zero authored records currently in vault, so this proves inventory/traversal validation, not a migrated record population | A4, A1 |
| S5 | Task 6 `--paths`: scoped selection | Python validator CLI + JSON report | `python Research/Tools/validate_llm_research_library.py --root Research/Tests/fixtures/valid --paths Research/Tests/fixtures/valid/concept.md --strict --report .omo/evidence/wave2/validator-scoped-current.json` | PASS: exit 0, exactly the selected concept, no diagnostics | A5, A1 |

## adversarialCases

| Scenario ID | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| X1 | Schema version 1 flat grammar; plan task 6 malformed-frontmatter rejection | Wrong shape, nested syntax, repeated keys, invalid UTF-8 | Return field/path diagnostics, not an exception or a valid audit | PASS: deterministic synthetic regression cases `test_scalar_list_shape_errors_return_diagnostics_instead_of_crashing`, `test_malformed_structures_report_errors_without_crashing`, and `test_missing_closing_delimiter_and_invalid_utf8_are_rejected` all passed | A1 |
| X2 | Schema typed relations; plan task 6 dangling/type-incompatible relations | Missing target advertises disallowed target type | Diagnose both missing target and incompatible relation type even when target cannot resolve | PASS: `test_missing_target_still_checks_declared_target_type`, `test_dangling_and_wrong_type_relations_are_rejected`, and `test_resolved_wrong_type_relation_is_rejected` passed | A1 |
| X3 | Schema machine-consumed approval gate findings | Negated/prose status, wrong status/case, extra pipe, missing/duplicate gate, wrong target, unreviewed anchor | Reject every approved/current variant, including before hypothesis promotion | PASS: `test_current_approval_rejects_each_invalid_gate_token_before_promotion`, `test_gate_anchor_must_be_an_exact_reviewed_reference`, and `test_negative_or_unlinked_gate_findings_cannot_approve` passed; a valid 13-type approved chain also passed | A1 |
| X4 | Schema approved/current rights and exact freshness | Restricted access, unknown rights, changed reviewed revision, exposed holdout | Reject approval/promotion and report excluded access or stale revision | PASS: `test_rights_closure_blocks_current_approval_before_promotion`, `test_stale_approval_reviewed_revision_is_reported`, and `test_exposed_holdout_fails_confirmatory_status` passed | A1 |
| X5 | Task 6 strict inventory contract | Bad CSV row width, empty/duplicate/malformed split targets, omission/escape | Structured CSV/inventory diagnostics; no silent acceptance | PASS: `test_inventory_split_target_ids_and_row_width_are_checked` and `test_inventory_omitted_duplicate_invalid_and_escape_rows_fail` passed | A1 |
| X6 | Task 6 `--paths` root containment | Outside-root request | Nonzero exit with a JSON `paths` diagnostic; no silent success | PASS: `python Research/Tools/validate_llm_research_library.py --root Research/Tests/fixtures/valid --paths ../ --strict --report .omo/evidence/wave2/validator-escape-current.json` returned 1 and the inspected JSON contains the escape diagnostic | A6, A1 |
| X7 | Task 6 unknown schema and invalid revision | Invalid fixture with changed schema version and unrecomputed revision | Nonzero exit; exact field diagnostics | PASS: direct invalid fixture CLI returned 1 and report names both fields | A3, A1 |
| X8 | Schema path exclusions and scoped output | Existing non-Markdown selected via `--paths` | Only eligible Markdown may be returned | PASS: exploratory `--paths Research/Tests/fixtures/valid/chain.json` returned 0 and an empty record list; this is not treated as a rejection test, since this class does not require an invalid-path diagnostic | A7, A1 |
| X9 | Task 6 is local validation, no network/runtime | Prompt injection, provider response, browser UI | No applicable input channel in the validator contract | not_applicable: no LLM, provider/network call, HTTP endpoint, or browser GUI is invoked by this tool | A1 |

## artifactRefs

| ID | Kind | Description | Path |
|---|---|---|---|
| A1 | CLI transcript | Observed unittest results, exact CLI invocations and exit codes, diff-check result | `.omo/evidence/wave2/task-6-test-transcript.md` |
| A2 | JSON report | Direct strict valid-fixture CLI output | `.omo/evidence/wave2/validator-valid-current.json` |
| A3 | JSON report | Direct strict invalid-fixture CLI output | `.omo/evidence/wave2/validator-invalid-current.json` |
| A4 | JSON report | Direct strict Research vault CLI output | `.omo/evidence/wave2/validator-vault-current.json` |
| A5 | JSON report | Direct scoped in-root Markdown CLI output | `.omo/evidence/wave2/validator-scoped-current.json` |
| A6 | JSON report | Direct escaping-path CLI output | `.omo/evidence/wave2/validator-escape-current.json` |
| A7 | JSON report | Existing ineligible non-Markdown selection, exploratory | `.omo/evidence/wave2/validator-excluded-path-probe.json` |

The existing test module supplies deterministic, synthetic file-backed regressions for the previously permissive gate substring matcher and the missing-target type-check omission. A record does not encode historical lifecycle transitions, so this validator cannot reconstruct a transition history from one current revision; it checks available state enums and current exact dependency validity. Presence of approval metadata does not authenticate a human or empirically verify gate findings.
