# Hypothesis and Experiment Record Templates

These templates complement [[LLM research library schema]], [[Research workflow]], [[Point-in-time feature availability contract]], [[Experiment tracking implementation notes]], [[Experiment reproducibility]], [[Manifests tracking security and licensing]], and [[Data dictionary and provenance card]]. The schema's exact per-type keys, restricted frontmatter grammar, UUID identities, SHA-256 revision rule, relation grammar, and lifecycle states are normative. The fields below are authoring prompts: represent a finalized typed record with the schema keys, not with ad hoc nested YAML. Keep Markdown authoritative; indexes and packets are derived.

Each record has its own stable `record_id` prefixed by its `record_type`; retain it across edits and moves. Recompute `revision_id` after every content or metadata change, and pin every dependency to `<record_id>@sha256:<64 lowercase hex>`. The synthetic IDs and digest-shaped references below demonstrate exact-reference syntax only; they are illustrative identifiers, not claims that corresponding content hashes have been computed or that a validator accepted these records.

## Dataset handoff

Before drafting a hypothesis, identify exact dataset and variable revisions and establish the intended research-use fitness. The dataset card records provider/product/query and source version, retrieval time, rights basis, advertised coverage, acquired coverage, QC performed/findings, acquisition state, named fitness use, schema/keys, revision policy, time semantics, and missingness/biases.

Keep separate:

- What the provider advertises, with dated/versioned locator and scope.
- What the local acquisition manifest and permitted metadata show was actually acquired, bounded by query and retrieval time.
- What QC was actually performed, including failures, exceptions, and limitations.
- Whether rights authorize the intended analysis, storage, and artifact destination.
- Whether the resulting data are fit for this specific estimand and point-in-time rule.

`complete` acquisition describes only its declared bounded inventory. It does not establish complete provider history, correctness, permission, or research fitness. A fit determination names its use and rests on rights, adequate acquired coverage, QC, universe/identifiers, revisions, and usable clocks. Unknown or not-evaluated rights/availability keep the dependent gate closed; never convert unknown to zero, false, or permission. Keep credentials and restricted payloads out of notes, manifests, and artifacts. Use redacted parameters/digests and permitted snapshot references; a hash or transformed copy does not bypass retention terms.

## Variable template

Create one `variable` record for each consequential field or derived feature. In schema fields, record:

- `definition`, `key_granularity`, `units_currency`, `valid_domain`, `null_policy`, and `native_frequency`.
- All applicable clocks independently: `reference_time`, `event_time`, `publication_time`, `receipt_time`, `processing_time`, and `decision_time`. State semantics, precision, `timezone_calendar`, and evidence basis; use a reasoned unknown rather than an assumed timestamp.
- `availability_cutoff`: exact eligibility rule, including revision/vintage, receipt and feature-ready requirements, and decision comparison.
- `revision_policy` and `adjustment_policy`, including first-release versus revised values and whether transformations use only information available inside each training fold.
- A revision-pinned `derived_from` relation to its owning `dataset` or `transformation`.

A variable is not point-in-time eligible merely because its reference date precedes a decision. The exact feature version must have been usable at that decision. If availability is not reconstructable, mark it unavailable/unknown with scope and reason and do not use it to pass the data gate.

## Transformation template

Create a `transformation` record for consequential cleaning, mapping, feature, label, universe, or adjustment logic. Populate the schema's `producer`, `consumer`, `formula_code_digest`, `parameters`, `environment`, `key_order`, `units`, `time_cutoff_logic`, `invariants`, `validation_results`, and `failure_disposition`. Pin all input revisions with `derived_from`, list outputs with `produces`, and record code/configuration/environment digests. Explain missingness handling, ordering, timezone/calendar conversion, leakage controls, fit-window boundaries, and quarantine behavior. A transformation does not repair unknown source clocks or prove fitness.

## Hypothesis template

Create a `hypothesis` record before broad search or outcome inspection. Keep the mechanism distinct from the empirical prediction. Use the schema keys:

- `research_stage`: normally `proposed` until requirements and validation design are specified.
- `mechanism`: why the effect could exist, stated separately from evidence for it.
- `prediction`: directional or bounded observable prediction, conditions, and economically meaningful threshold.
- `universe`: instruments/entities, membership and historical identifier/survivorship rules.
- `decision_rule_time`: when information is cut off and action could occur.
- `horizon`: forecast and holding horizon, including overlap implications.
- `target_estimand`: population, outcome, aggregation, and whether it is predictive, causal, or decision-value oriented.
- `baseline`: no-trade and relevant simple/economic benchmark.
- `falsifier`: pre-specified observation or interval/equivalence condition that would contradict the stated prediction; do not define it after seeing results.
- `data_requirements`: exact dataset/variable needs, rights, historical universe, coverage, QC, and revision/vintage requirements.
- `availability_constraints`: the six-clock rule and eligibility at each simulated decision.
- `cost_capacity`: spread, fees, slippage/impact, latency, borrow/funding, turnover, constraints, and capacity assumptions.
- `validation_design`: chronological design, dependence handling, selection-aware inference, robustness, independent replication, and prospective plan.
- `stop_rules`: conditions that stop, downgrade, or mark the study inconclusive.

Record origin (`user_input`, `web_source`, `model_inference`, or `record_synthesis`) accurately. A novel or model-generated hypothesis is a lead, not evidence. Pin any source, concept, method, dataset, variable, and transformation relations to exact revisions. A citation alone does not support the predicted effect.

## Experiment specification template

Freeze an `experiment_specification` before confirmatory execution. Its `tests` relation names exactly one hypothesis revision. Pin each input/method/transformation and dataset revision in `uses` and lineage relations; do not use mutable “latest” pointers.

| Schema field | Record before execution |
|---|---|
| `specification_state` | `draft` while incomplete; `frozen` only after review and before results are viewed. Material changes require a new revision/specification and exposure disclosure. |
| `estimand_universe` | Target, population, instruments, historical membership, identifiers, sample boundaries, and exclusions. |
| `baseline` | No-trade and benchmark rules on the same eligible origins and target. |
| `chronological_splits` | Train/validation/test boundaries, walk-forward schedule, untouched-holdout policy, and time zones. |
| `dependence_controls` | Label overlap, purging/embargo, serial dependence, heteroskedasticity, clustering, and uncertainty method rationale. |
| `selection_controls` | Predefined search family, multiplicity/selection correction, feature/label/universe/cost variants, stopping rule, and what counts as a trial. |
| `exposure_history` | Prior related studies/trials, viewed result families, decisions influenced by those results, holdout access, and unknown exposure with reason. An empty list means no exposure recorded, not proof none occurred. |
| `holdout_policy` | Who can access it, when, permitted evaluations, and how accidental or prior exposure changes the study's confirmatory status. |
| `parameters` | Model/rule, preprocessing, fit windows, seeds, tuning budgets, software settings, and locked configuration digest. |
| `costs` | Entry/exit benchmark prices, spread, commissions, fees, impact, delay/latency, borrow/funding, turnover, capacity, and sensitivity ranges. |
| `uncertainty_method` | Estimator, interval/test, dependence and selection adjustments, and coverage interpretation. |
| `falsifier_equivalence` | Link to pre-specified falsifier; meaningful effect threshold and any justified equivalence region. |
| `decision_gates` | Data, signal, robustness, implementation, and monitoring criteria; evidence required and pass/fail/unknown status. |
| `stopping_monitoring` | Stop conditions, prospective monitoring window, drift/decay alarms, review cadence, and authorized changes. |

Keep all searches, attempted variants, discarded designs, and result exposure visible. Do not touch an untouched holdout for exploratory tuning. Changing the universe, feature, target, cost model, sample, or evaluation after viewing outcomes is a new exposed trial, not a quiet correction.

## Run/result template

Each execution is a new `run_result`; never overwrite a failed or superseded run. `run_subtype: "backtest"` identifies a run contract only. It does not provide or authorize an execution engine.

- Pin `executes` to exactly one frozen experiment specification and `tests` to its exact hypothesis.
- `code_configuration`: code commit/tree digest, configuration digest, query digest with secrets removed, and invocation/version.
- `environment`: lockfile/container digest, runtime and relevant libraries, hardware, deterministic settings, and seed.
- `started_at`, `ended_at`: UTC execution timestamps; distinguish a run's creation from data and market clocks.
- `execution_state`: `planned`, `running`, `succeeded`, `failed`, or `cancelled`. Record errors/warnings and partial artifacts even when execution fails.
- `artifacts`: permitted locator/checksum references, with access/retention constraints. Do not put restricted rows, credentials, PII, or disallowed hashes in the vault/tracker.
- `metrics_uncertainty`: pre-registered primary and secondary metrics with interval/uncertainty, sample counts, denominators, and scope.
- `benchmarks`: same-origin baseline, gross and net results, cost breakdown/sensitivities, turnover, exposure, capacity, and relevant risk.
- `scientific_outcome`: separately choose `not_evaluated`, `supportive`, `null`, `contradictory`, or `inconclusive`, and justify it against the frozen rule.
- `exposure_history`: trials and result views up to and during this run; preserve post-run exposure for follow-up designs.
- `gate_findings`: evidence and status for each required gate, including unknowns and failures.
- `reproducibility`: achieved level (`narrative`, `scripted`, `snapshot-pinned`, `point-in-time reproducible`, or `prospective`) plus known divergence/tolerance limits.

A failed/cancelled execution normally has `scientific_outcome: not_evaluated`; an execution failure is not evidence that the hypothesis is false. A completed analysis that does not establish its specified effect is generally `null` or `inconclusive`, not automatic refutation. A failed significance test alone is not a falsifier. `refutes` requires a scoped assessment that meets a pre-specified falsifier or justified equivalence criterion; preserve low power, wide intervals, data failure, and scope limitations explicitly.

## Approval and validated-edge gate

An `approval` is a named human decision record, not a validator-generated status. It must identify `approver`, `approver_role`, `decision`, `decided_at`, `rationale`, `reviewed_revisions`, `gate_findings`, `review_conditions`, and `approval_validity`; its one `approves` relation pins the exact hypothesis revision. `reviewed_revisions` must include the exact hypothesis, frozen experiment, run/result, and evidence-assessment revisions reviewed, plus every other dependency relied upon. A decision on one revision does not approve a changed revision. Changed dependencies make the derived approval stale; revoke or obtain a new review rather than silently carrying it forward.

`validated_edge` is permitted only when all five workflow gates pass on the same exact evidence chain:

1. **Data:** rights permit the intended use; acquired coverage, QC, universe, point-in-time clocks and revisions support the estimand.
2. **Signal:** pre-specified effect clears a meaningful baseline with uncertainty accounting for dependence and search.
3. **Robustness:** plausible definitions, periods, instruments and independent confirmation do not require parameter rescue.
4. **Implementation:** net value survives realistic cost uncertainty, fills, capacity, and constraints.
5. **Monitoring:** prospective drift/decay alarms, review cadence, and stop/retraining rules are fixed.

All gate findings must be explicitly passing and evidence-linked; unknown, not-evaluated, failed, stale, or omitted gates block the label. A current, named human approval must cite exact reviewed evidence revisions and state rationale and scope. The validator may check metadata presence, relation resolution, revision equality, and stale dependencies; it cannot authenticate the human, verify identity or authority, or infer that an approval is genuine. Validator success alone cannot grant approval or establish an edge.

For `decision: "approved"` together with `approval_validity: "current"`, serialize `gate_findings` as one single-line JSON string array containing exactly one `<gate>|passed|<revision-reference>` token for each of `data`, `signal`, `robustness`, `implementation`, and `monitoring`. Follow the schema's **Machine-consumed approval gate findings** section: two pipes exactly, case-sensitive whole-token matching, no added prose/whitespace, no additional items, and only the literal status `passed`. Each reference must name an exact `run_result` or `evidence_assessment` revision present in this approval's `reviewed_revisions`. Cite the observed checks or assessment for the data gate, not just a dataset description. The same evidence revision may anchor more than one gate; record additional evidence and gate-specific rationale in the reviewed list and body.

Check the approval, exact hypothesis, and the entire relation/reviewed dependency closure for current exact revisions, `shareable`/`local_only` access, and a known rights basis. Keep the named approver, role, rationale, scope, review conditions, and decision timestamp known. Unknown facts required by a gate still prevent approval; a well-formed token does not make them known. A historical snapshot does not authorize current use of a changed chain. Finalize the hypothesis with its intended stage before hashing and pinning the downstream chain; changing `research_stage` later changes its revision and requires new dependent pins and review.

Keep deferred/rejected decisions and stale/revoked approvals as history: their findings may remain reasoned prose, without invented pass tokens. An entirely unknown finding set can be `gate_findings: ["unknown"]` with `unknowns: ["gate_findings|unknown|Prospective evidence is unavailable; curator must obtain it before review."]`; this fragment demonstrates the reason rule, not a complete record. A partially known history describes each outstanding gate and reason in prose. Neither history nor `run_result.gate_findings` prose is parsed as evidence of current gate passage. In particular, `data gate did not pass` must never satisfy a passing data gate.

## Synthetic record-chain walkthrough

The following is a fictional, schema-shaped cross-record example. References are deliberately explicit and revision-pinned; the IDs/digests illustrate syntax and chain completeness, not calculated content hashes or validated records.

| Record | Illustrative exact revision | Required links / content |
|---|---|---|
| `dataset` `dataset-11111111-1111-4111-8111-111111111111` | `sha256:1111111111111111111111111111111111111111111111111111111111111111` | Rights basis permits this synthetic use; advertised coverage `2020-01..2025-12`; acquired coverage `2020-01..2024-12`, explicitly partial; QC tests and findings recorded; fitness `fit` only for the named synthetic use after clock and coverage checks; six clocks and revision policy described. |
| `variable` `variable-22222222-2222-4222-8222-222222222222` | `sha256:2222222222222222222222222222222222222222222222222222222222222222` | `derived_from` dataset revision above; units, null policy, granularity, availability cutoff, timezone and all applicable clocks specified. |
| `transformation` `transformation-33333333-3333-4333-8333-333333333333` | `sha256:3333333333333333333333333333333333333333333333333333333333333333` | Exact input/output revisions, formula/code and environment digests, parameters, time-cutoff logic, invariants, QC results and failure disposition. |
| `hypothesis` `hypothesis-44444444-4444-4444-8444-444444444444` | `sha256:4444444444444444444444444444444444444444444444444444444444444444` | `research_stage: validated_edge` only after all gates; mechanism distinct from prediction; universe, decision rule, horizon, estimand, baseline, falsifier, rights/data requirements, availability, costs/capacity, validation design and stop rules stated. |
| `experiment_specification` `experiment_specification-55555555-5555-4555-8555-555555555555` | `sha256:5555555555555555555555555555555555555555555555555555555555555555` | Frozen specification with exact `tests` hypothesis revision, exact dataset/variable/transformation/method dependencies, chronological splits, selection family/exposure history, holdout policy, benchmarks/costs, uncertainty, gates and monitoring. |
| `run_result` `run_result-66666666-6666-4666-8666-666666666666` | `sha256:6666666666666666666666666666666666666666666666666666666666666666` | `executes` frozen spec and `tests` same hypothesis; exact code/config/environment/data; execution succeeded; results, uncertainty, baseline, net costs, artifacts, all trials, gates and reproducibility recorded. |
| `evidence_assessment` `evidence_assessment-77777777-7777-4777-8777-777777777777` | `sha256:7777777777777777777777777777777777777777777777777777777777777777` | Assesses a named claim revision, based on exact run/result revision, with scoped relation, assessor, locator, rationale and limitations. |
| `approval` `approval-88888888-8888-4888-8888-888888888888` | `sha256:8888888888888888888888888888888888888888888888888888888888888888` | `approves` exact hypothesis revision; `reviewed_revisions` includes the hypothesis, frozen specification, run/result, evidence assessment and every relied-on input revision; all five gate findings pass; named human, role, rationale and current validity recorded. |

For example, the approval's illustrative `reviewed_revisions` contains:

```text
hypothesis-44444444-4444-4444-8444-444444444444@sha256:4444444444444444444444444444444444444444444444444444444444444444
experiment_specification-55555555-5555-4555-8555-555555555555@sha256:5555555555555555555555555555555555555555555555555555555555555555
run_result-66666666-6666-4666-8666-666666666666@sha256:6666666666666666666666666666666666666666666666666666666666666666
evidence_assessment-77777777-7777-4777-8777-777777777777@sha256:7777777777777777777777777777777777777777777777777777777777777777
dataset-11111111-1111-4111-8111-111111111111@sha256:1111111111111111111111111111111111111111111111111111111111111111
variable-22222222-2222-4222-8222-222222222222@sha256:2222222222222222222222222222222222222222222222222222222222222222
transformation-33333333-3333-4333-8333-333333333333@sha256:3333333333333333333333333333333333333333333333333333333333333333
```

This walkthrough shows dependency fields and revision-reference shape only. Its repeated-digit digests are synthetic examples, not SHA-256 values computed from record content. It is not a fixture and must never be represented as a validator pass or genuine approved edge.

## Separate deferred branch retained

The earlier blocked/null path remains distinct from the approved happy path. In the `D-events` branch, rights and point-in-time fitness are unknown, so `E-1` stays draft and no scientific run is justified. In the separate authorized synthetic `E-2`/`R-2` branch from the schema walkthrough, execution succeeds but the interval is wide and crosses the pre-specified effect threshold: the scientific outcome is `null`, `A-power` limits the predictive claim, and `P-review` records `decision: deferred`. The hypothesis remains `evaluated`, not `validated_edge`. This is neither a failed execution nor automatic refutation; unresolved gates and uncertainty stay visible.

## Synthetic fully approved branch (hypothetical, not alpha)

This distinct, entirely fictional narrative demonstrates the schema's positive decision path. It asserts no actual data, measured alpha, real person, real approval, or validator/authentication result. Every digest below is illustrative (not computed from record bytes), but each reference explicitly pins a type-prefixed UUIDv4 identity to a 64-character lowercase hexadecimal revision token.

The hypothetical chain uses these exact synthetic revisions:

| Record | Exact illustrative revision |
|---|---|
| Dataset `D-approved` | `dataset-a1111111-1111-4111-8111-111111111111@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` |
| Variable `V-approved` | `variable-b2222222-2222-4222-8222-222222222222@sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb` |
| Transformation `T-approved` | `transformation-c3333333-3333-4333-8333-333333333333@sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc` |
| Validation method `M-approved` | `method-59999999-9999-4999-8999-999999999999@sha256:5555555555555555555555555555555555555555555555555555555555555555` |
| Hypothesis `H-approved` | `hypothesis-d4444444-4444-4444-8444-444444444444@sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd` |
| Frozen experiment `E-approved` | `experiment_specification-e5555555-5555-4555-8555-555555555555@sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee` |
| Primary run/result `R-signal` | `run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff` |
| Independent robustness run/result `R-robust` | `run_result-37777777-7777-4777-8777-777777777777@sha256:3333333333333333333333333333333333333333333333333333333333333333` |
| Prospective monitoring run/result `R-monitor` | `run_result-48888888-8888-4888-8888-888888888888@sha256:4444444444444444444444444444444444444444444444444444444444444444` |
| Assessed claim `Q-approved` | `claim-07777777-7777-4777-8777-777777777777@sha256:0000000000000000000000000000000000000000000000000000000000000000` |
| Evidence assessment `A-approved` | `evidence_assessment-18888888-8888-4888-8888-888888888888@sha256:1111111111111111111111111111111111111111111111111111111111111111` |
| Human approval `P-approved` | `approval-29999999-9999-4999-8999-999999999999@sha256:2222222222222222222222222222222222222222222222222222222222222222` |

In this hypothetical narrative, `V-approved` has a revision-pinned `derived_from` relation to `D-approved`, and `T-approved` pins its exact variable input and output/code contract. `D-approved` grants rights for this named synthetic use and permitted artifacts; the provider-advertised and acquired coverage are separately bounded and adequate for this example's universe; observed QC supports the use; and fitness is `fit` only for this estimand. The variable's reference, event, publication, receipt, processing/feature-ready, and decision clocks, timezone, vintage, and cutoff are all established for this exact revision.

`H-approved` is the frozen research target for a mechanism, directional prediction, universe, decision rule, horizon, estimand, baseline, falsifier, data requirements, costs/capacity, validation design, and stop rules. `E-approved` has `specification_state: frozen`; it `tests` the exact `H-approved` revision and pins `D-approved`, `V-approved`, `T-approved`, and `M-approved`. Before outcomes, it fixes chronological splits, dependence controls, the full search family and result-exposure history, untouched holdout policy, benchmark, net costs, uncertainty method, falsifier/equivalence rule, and prospective monitoring criteria. `R-signal` and `R-robust` each pin `executes` to `E-approved` and `tests` to `H-approved`. `R-monitor` pins those same revisions for the prospective monitoring protocol. `A-approved` pins `assesses` to `Q-approved`, `based_on` to the exact run revisions, and a scoped `supports` judgment to that same claim; these fictional records are all evidence inputs to the approval, not validator output.

Every gate below is independently marked **`passed`** and identifies its supporting exact revisions:

1. **Data gate — `passed`.** Dataset `dataset-a1111111-1111-4111-8111-111111111111@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`, variable `variable-b2222222-2222-4222-8222-222222222222@sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`, and transformation `transformation-c3333333-3333-4333-8333-333333333333@sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc` document permitted rights, bounded advertised/acquired coverage, observed QC, the intended universe, revision lineage, and point-in-time eligibility at each decision.
2. **Signal gate — `passed`.** Frozen experiment `experiment_specification-e5555555-5555-4555-8555-555555555555@sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee`, primary result `run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff`, claim `claim-07777777-7777-4777-8777-777777777777@sha256:0000000000000000000000000000000000000000000000000000000000000000`, and assessment `evidence_assessment-18888888-8888-4888-8888-888888888888@sha256:1111111111111111111111111111111111111111111111111111111111111111` support the pre-specified effect over the meaningful baseline with uncertainty adjusted for dependence and the declared search family.
3. **Robustness gate — `passed`.** Validation method `method-59999999-9999-4999-8999-999999999999@sha256:5555555555555555555555555555555555555555555555555555555555555555` and the preregistered alternatives in `experiment_specification-e5555555-5555-4555-8555-555555555555@sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee` are evaluated in independent robustness result `run_result-37777777-7777-4777-8777-777777777777@sha256:3333333333333333333333333333333333333333333333333333333333333333`; `evidence_assessment-18888888-8888-4888-8888-888888888888@sha256:1111111111111111111111111111111111111111111111111111111111111111` assesses the resulting bounded evidence and its limitations.
4. **Implementation gate — `passed`.** Primary run `run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff` records net results against the benchmark and the predeclared spread, fees, impact, latency, financing, turnover, capacity, constraints, and cost-sensitivity assumptions frozen in `experiment_specification-e5555555-5555-4555-8555-555555555555@sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee`.
5. **Monitoring gate — `passed`.** Monitoring policy `experiment_specification-e5555555-5555-4555-8555-555555555555@sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee` fixes the prospective observation window, drift/decay alarms, review cadence, and stop/retraining rules; prospective record `run_result-48888888-8888-4888-8888-888888888888@sha256:4444444444444444444444444444444444444444444444444444444444444444` documents the hypothetical monitoring evidence and status.

Given only these fictional pass conditions, hypothesis `hypothesis-d4444444-4444-4444-8444-444444444444@sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd` is promoted to `research_stage: validated_edge`. Approval `approval-29999999-9999-4999-8999-999999999999@sha256:2222222222222222222222222222222222222222222222222222222222222222` records `approver: "Jordan Q. Example (fictional person)"`, `approver_role: "independent research approver (fictional)"`, `decision: approved`, `approval_validity: current`, a synthetic `decided_at` time, and a scoped `rationale`. Its explicit relation is `approves|hypothesis-d4444444-4444-4444-8444-444444444444@sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd`.

The hypothetical `P-approved.reviewed_revisions` pins every research/evidence dependency it reviewed:

```text
hypothesis-d4444444-4444-4444-8444-444444444444@sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd
experiment_specification-e5555555-5555-4555-8555-555555555555@sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee
run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff
run_result-37777777-7777-4777-8777-777777777777@sha256:3333333333333333333333333333333333333333333333333333333333333333
run_result-48888888-8888-4888-8888-888888888888@sha256:4444444444444444444444444444444444444444444444444444444444444444
claim-07777777-7777-4777-8777-777777777777@sha256:0000000000000000000000000000000000000000000000000000000000000000
evidence_assessment-18888888-8888-4888-8888-888888888888@sha256:1111111111111111111111111111111111111111111111111111111111111111
dataset-a1111111-1111-4111-8111-111111111111@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
variable-b2222222-2222-4222-8222-222222222222@sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
transformation-c3333333-3333-4333-8333-333333333333@sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc
method-59999999-9999-4999-8999-999999999999@sha256:5555555555555555555555555555555555555555555555555555555555555555
```

Its machine-consumed five-gate field is the following single physical line. This is a metadata fragment using the same illustrative references, not a complete hash-verified record. The data gate anchors `A-approved` on the explicit hypothetical assumption that its scoped assessment includes the data/QC and rights findings described above.

```text
gate_findings: ["data|passed|evidence_assessment-18888888-8888-4888-8888-888888888888@sha256:1111111111111111111111111111111111111111111111111111111111111111", "signal|passed|run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff", "robustness|passed|run_result-37777777-7777-4777-8777-777777777777@sha256:3333333333333333333333333333333333333333333333333333333333333333", "implementation|passed|run_result-f6666666-6666-4666-8666-666666666666@sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff", "monitoring|passed|run_result-48888888-8888-4888-8888-888888888888@sha256:4444444444444444444444444444444444444444444444444444444444444444"]
```

This set satisfies token shape, five-gate cardinality, allowed evidence types, and membership in the illustrative reviewed list. Acceptance of an actual approved/current record additionally requires all schema checks, resolved current content hashes, the permitted rights closure, and human review. Replacing the data token with `"data gate did not pass"`, duplicating a gate with a different reference, using `"data|failed|..."`, or pointing at a dataset rather than an evidence record rejects the approved/current claim.

For an exact staleness example, if the current authored `run_result-f6666666-6666-4666-8666-666666666666` changes from `sha256:ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff` to `sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef`, both the signal and implementation pins above remain on the old revision. The approval is stale for current use even if a permitted immutable snapshot still resolves the old bytes. Do not substitute the new digest, carry forward the label, or edit the historical approval silently; obtain a new review of the changed chain.

This is a narrative schema example only: its digests are illustrative and are not content-hash verified; it claims neither measured alpha nor actual approval. The fictional name does not authenticate a human. Any real `validated_edge` decision still requires the actual evidence chain and a genuinely authorized human review. The deferred `P-review` branch above and the missing-rights/clock/approver negative cases below remain unchanged and unapproved.

## Negative cases: remain unapproved

- **Missing or unknown rights:** dataset `rights_basis` absent, unknown, restricted for the intended use, or insufficiently scoped. Data gate fails; no eligible experiment or `validated_edge`.
- **Missing point-in-time clock:** publication, receipt, processing/feature-ready, decision cutoff, timezone, or vintage is missing/ambiguous for a required variable. Record the reasoned unknown; point-in-time data gate fails. A reference date is not a substitute.
- **Missing named approver or exact revision:** approval lacks a named human/role, exact hypothesis revision, or reviewed experiment/run/evidence revision set; or any pin is missing, malformed, unresolved, or stale. Approval is invalid for the current chain. A validator can detect missing metadata but cannot authenticate a person.
- **Gate absent, unknown, or failed:** any one of data, signal, robustness, implementation, or monitoring is not explicitly supported as passed. Keep the research stage below `validated_edge`.
- **Execution failure:** `execution_state: failed` or `cancelled` normally pairs with scientific outcome `not_evaluated`; preserve diagnostics and artifacts, do not call it refutation.
- **Completed but inconclusive/null:** no pre-specified falsifier met, wide uncertainty, low power, or non-significance alone does not establish refutation. Retain `null` or `inconclusive` as appropriate and disclose limitations.
- **Changed evidence:** a new dataset, method, result, or assessment revision makes an old approval stale for the new chain. Preserve the historical decision, but do not carry forward its label.
