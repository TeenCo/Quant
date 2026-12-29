---
schema_version: "1"
record_id: "method-99c19edb-3ddc-459c-a500-633bf84ae22f"
record_type: "method"
revision_id: "sha256:fff132227905f4caa38bc019d870c10233e378ec2e17359305c05e50c151f948"
title: "As-of version join review and falsification"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "OmO task-11 migration; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original library synthesis of the local authored overview; external references remain linked summaries, not retained source assets."
scope: "Unexecuted procedure for decision-time version joins and a synthetic three-period falsification exercise."
limitations: ["No fixtures, implemented join, observed QC, run result or dataset fitness assessment are supplied.","Illustrative SQL requires an explicit valid-time policy and deterministic tie handling before concrete use.","Only the local overview was reviewed; reference grades are inherited annotations."]
unknowns: ["implementation_locator|not_applicable|This is a reusable procedure, not a versioned executable implementation; the overview SQL is illustrative and its exercise is unexecuted."]
relations: ["uses|concept-a56a810f-3332-483e-a010-c1253cc5e3b1@sha256:3cc876f99bd1a24cab5bef3336b448ebe6154dba9b3506c3bfa8d7527ba8030b"]
objective: "Check that a declared as-of join selects only versions defensibly available at each decision cutoff, preserves revision history and blocks eligibility when required clocks cannot establish availability."
inputs: ["Versioned fact contract with reference/valid and knowledge intervals, vintage/release IDs, publication, receipt, ingestion and any processing clocks.","Decisions, keys, cutoff periods, timezone, precision, calendar, null policy, aggregation semantics and deterministic tie rules.","For later implementation: authorized synthetic three-period fixtures with initial release, later correction and expected selected version IDs."]
outputs: ["Scoped accepted, failed or unresolved temporal-review findings with selected version IDs and retained lineage if later executed.","Explicit blocked or unmatched decisions with reasons for unavailable clocks; no inferred fitness.","Proposed synthetic assertions only; no observed pass/fail outcome in this record."]
assumptions: ["The consumer declares latest observation versus latest release, fixed reference period or window aggregate.","Historical availability evidence is inspectable or its absence explicitly blocks the required point-in-time use.","Null known_to means an open upper bound only by contract; unknown lower clocks are never favorable defaults."]
steps: ["Freeze decision cutoff, join keys, reference/valid-time selection policy, aggregation, timezone and precision.","Inspect required publication, receipt and processing clocks and null meanings; block eligibility that cannot be established.","Select half-open eligible knowledge intervals and apply the declared valid-time policy with deterministic release/sequence tie handling; retain unmatched decisions and release IDs.","Close old knowledge intervals and append corrections without overwriting prior values or inventing historical receipt.","If implemented later, construct the three-period fixture and compare exact expected versions before release, between releases and after correction.","Inject overlaps, timezone-offset errors and same-timestamp ties independently; require explicit failure findings.","Append a future vintage and compare earlier selections; report unresolved dependencies and actual results separately from planned assertions."]
applicability: "Versioned fact histories with retained historical knowledge states; event streams require their own declared selection semantics. Latest-only corrected history is not point-in-time history."
failure_modes: ["Final corrected values leak into old decisions.","Date-only releases or timezone errors make pre-release decisions eligible.","Overlapping intervals or unresolved same-timestamp ties produce ambiguous selection.","Ingestion is mistaken for publication, or corrections are backdated into knowledge history.","Null or unavailable required clocks are replaced with reference dates, zero or an always-eligible past.","Silent dropping hides unmatched decisions; overwritten versions erase history."]
validation_checks: ["Require selected versions to satisfy half-open knowledge intervals and the declared publication/receipt/processing availability policy at every cutoff.","Compare exact expected release IDs before initial release, between releases and after correction; prohibit future-known selection.","Check inclusion at known_from and exclusion at known_to under declared precision.","Reject overlaps, timezone-offset errors and unresolved same-timestamp ties rather than hiding them with LIMIT 1.","Test unavailable publication/receipt evidence and null lower clocks as blocked/unresolved; test value nulls separately and known_to null only as a declared open upper bound.","Append a later vintage and require unchanged pre-publication decisions; a changed earlier selection falsifies temporal isolation.","All checks are planned, not observed results or proof of fitness."]
implementation_locator: "not_applicable"
---
# As-of version join review and falsification

## Review procedure

Apply [[concept-a56a810f-3332-483e-a010-c1253cc5e3b1|Bitemporal clocks and versioned knowledge]] under the exact concept revision pinned in relations. Freeze the consumer, decisions, keys and cutoff periods. Specify latest observation versus latest release, fixed reference period or window aggregate; do not substitute the pattern blindly for event streams. Establish timezone offsets, precision and calendar before comparing clocks.

Review availability against retained publication, local receipt and any required processing evidence. Reference period and valid time do not establish availability; ingestion is not publication. If only latest corrected history exists, label the review latest-history and block a point-in-time claim. Do not invent past receipt times or fitness.

## Illustrative join and correction review

The original SQL remains in [[Bitemporal versioned joins]]. Its lateral left join matches series, restricts `reference_period <= cutoff_period`, requires `known_from <= decision_time` and `decision_time < COALESCE(known_to, 'infinity')`, then orders by reference period and known-from descending. This selects a latest eligible reference period under its declared policy, not a universal release/window rule. Apply the declared valid-time policy too. Add an explicit deterministic source sequence/release ID tie-break before concrete use. Overlapping knowledge intervals are failures, not ambiguity to conceal with `LIMIT 1`.

Retain unmatched decisions and selected release IDs with permitted lineage. On correction, close the old half-open knowledge interval and insert a new version; never overwrite history or backdate knowledge as though the correction were always known.

## Null and unavailable clocks

A null `known_to` may represent infinity only under an explicit open-upper-bound contract. Null `known_from`, publication or receipt must not make a version always eligible. SQL null comparisons yielding no match are not an adequate failure report by themselves. Distinguish unavailable historical evidence, unknown clock semantics, legitimate no-eligible-version decisions and permitted fact nulls such as suppression or invalid values. Block or quarantine cases lacking required availability evidence and record affected decisions and follow-up. Never coerce null values to zero or infer availability from reference period or current ingestion. Date-only publication cannot justify an earlier intraday cutoff.

## Unexecuted three-period QC exercise

Construct a synthetic three-period series with an initial release and one later correction. At cutoffs before release, between releases and after correction, assert exact expected version IDs and no future-known record. Check inclusion at `known_from` and exclusion at `known_to` under declared timezone and precision. Independently inject an overlapping interval, a timezone-offset error and a same-timestamp tie; each must fail loudly. An undeclared tie-break is unresolved, not an arbitrary passing selection.

Extend the planned cases to unavailable publication/receipt evidence, null lower clocks, permitted open upper bounds, null values and unmatched decisions; preserve their different reasons. Append a later vintage and compare earlier selections. The original falsification criterion remains: **any pre-publication decision changes when a later vintage is appended**. Later information must not rewrite earlier decisions.

This is a proposed exercise only: no fixture, implementation run, observed QC, transformation, experiment specification or run-result record is created. No dataset is declared fit. Parser success checks metadata and revisions, not empirical temporal correctness.

## Reference scope carried from the overview

- [FRED API observations](https://fred.stlouisfed.org/docs/api/fred/series_observations.html) - **Grade 1** in the overview for official endpoint semantics and real-time/vintage parameters; not evidence of every series' release schedule or local receipt latency. The overview calls it current and highly novel for versioned macro joins; current endpoint behavior was not checked here.
- [Temporal data management (Snodgrass, book/site)](https://www2.cs.arizona.edu/~rts/tdbbook.pdf) - **Grade 2** in the overview for the foundational 1999 primary academic reference, with high conceptual novelty; its older database context is not a finance-feed specification.

These inherited, claim-scoped annotations are not new evidence assessments or source-revision records. Only the local overview was reviewed; external full text, endpoint behavior and historical coverage were not reviewed or acquired. Neither grade establishes data fitness, timestamp accuracy, predictive utility or tradability.

## Origin and relation scope

Migrated from [[Bitemporal versioned joins]]. Connected: [[Data provenance and point-in-time]] · [[Data vintage and real-time testing]] · [[Research pipeline architecture]]. The typed uses relation declares a conceptual dependency, not support. Reverse navigation is a body link rather than a revision cycle.
