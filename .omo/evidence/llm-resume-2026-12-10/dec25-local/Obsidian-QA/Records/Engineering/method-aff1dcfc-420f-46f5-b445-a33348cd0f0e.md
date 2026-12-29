---
schema_version: "1"
record_id: "method-aff1dcfc-420f-46f5-b445-a33348cd0f0e"
record_type: "method"
revision_id: "sha256:f1acb2284ae66f29fa3744e5e7dac2e970acb37619677fab7bd8dfd94e640592"
title: "Contract validation and lineage review"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "OmO task-11 migration; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original library synthesis of the local authored overview; external works are linked and summarized, not reproduced as retained source assets."
scope: "Reusable contract validation and lineage review, including an unexecuted synthetic exercise; no executed experiment."
limitations: ["A declared contract is not proof that a producer or consumer enforces it.","No raw market observations, independent QC findings, implementation run, or empirical edge evidence is supplied.","Primary reference grades and scope are inherited from the overview, not newly assessed source revisions."]
unknowns: ["implementation_locator|not_applicable|This reusable procedure and toy exercise have no supplied versioned implementation or execution."]
relations: ["uses|concept-e2b3e1d0-26dd-418c-9779-6c728d86325d@sha256:32c59ca9a39109056e54a8b347662fd2bbe818adb9325c98f6847e9ad6c423a6"]
objective: "Determine whether a producer/consumer boundary can be accepted under its declared schema and semantic contract and whether derived lineage resolves to exact permitted source and derivation versions."
inputs: ["Proposed producer/consumer contract and schema version, keys, order, clocks, units, null rules, invariants, coverage expectations and failure policy.","Source snapshot/version locators, query and universe definitions, entity-mapping and filtering versions, code digest, parameters and environment.","Declared validation outcomes and permitted retained artifacts or compliant metadata/checksums; unresolved items remain explicit."]
outputs: ["Boundary-by-boundary acceptance, rejection or unresolved findings with quarantine/block disposition where specified.","Auditable lineage review identifying exact input/output IDs, versions, source and cutoff resolution, omissions, and rights-constrained reproducibility limits.","Proposed toy mutation and failure assertions only; no observed exercise result is reported."]
assumptions: ["Boundary versions and source locators can be inspected under the applicable access and retention rules.","The reviewer distinguishes documented policy from validation actually executed and retained.","Any concrete cutoff must respect publication, receipt and processing availability, not merely event time."]
steps: ["Freeze producer, consumer and contract version; reject ambiguous breaking changes rather than reinterpret a column.","Check structural schema, key uniqueness/order, units/currency, null rules, invariants, coverage and clock/cutoff semantics against the declared contract.","Follow each lineage branch to source snapshot/version; inspect code, parameters, environment, query, universe, entity mapping, filtering and validation status.","Review retention permissions and retained artifacts; record reduced reproducibility when raw data cannot be retained or reconstructed.","Record failures, omissions and unknowns; quarantine and block downstream publication for a failed required boundary.","If later implemented, use the documented three-stage toy exercise to attempt to falsify version sensitivity and failure propagation; do not treat the proposed assertions as observations."]
applicability: "Ingestion, normalization, mapping, filtering, feature/label derivation and report boundaries where a named producer and consumer exchange versioned research artifacts."
failure_modes: ["Permissive parsing hides contract drift.","Downstream artifacts lose source IDs or mutable upstream tables alter historical inputs.","Code digest is recorded while query or universe versions are omitted.","Branch-specific cleaning creates undocumented selection.","Units, clock meanings or permitted nulls change without a contract version change.","Restricted raw data leak into retained lineage or report artifacts.","A failed boundary still publishes a feature, or materially different inputs resolve to indistinguishable lineage."]
validation_checks: ["Compare contract fields and versions on both sides; distinguish structural acceptance from semantic and temporal fitness.","Resolve each feature to source snapshot/version and decision-cutoff logic through every branch and join.","Check that mapping, filtering, query and universe changes are explicit dependencies rather than hidden state.","Check stated failure disposition and quarantine/block behavior using authorized fixtures only if implementation is later supplied.","Review rights, retention and reproducibility claims against the actual permitted evidence retained.","For the proposed toy exercise, require changed lineage to identify each mutated upstream cause and prohibit publication after required-field failure; these checks have not been run."]
implementation_locator: "not_applicable"
---
# Contract validation and lineage review

## Objective and handoff

Apply [[concept-e2b3e1d0-26dd-418c-9779-6c728d86325d|Data boundary contracts and lineage DAG]] to a named boundary. The result is a review with reasons and unresolved items, not a schema-validity certificate for an unseen pipeline. Before accepting a consumer's input, identify its producer and exact contract/schema version. Establish key/granularity and ordering, timestamp meaning and availability cutoff, units/currency, null policy, invariants, coverage expectation and the disposition of each failure. Compatible additions require an agreed consumer interpretation; a breaking semantic change requires an explicit new version rather than silent reinterpretation.

## Review procedure

1. Freeze the proposed boundary definition and its intended use. Read the producer's emitted schema and the consumer's expected meaning together; a permissive parser must not conceal drift. Verify keys and ordering as well as field presence. Separate a missing required value from a permitted null; do not let coercion invent observations.
2. Review units and domain invariants with clocks: event/reference, publication, receipt and processing/feature-ready time must support the decision cutoff, with declared timezone, calendar, precision and any tolerance. Review coverage expectations independently of row counts. A valid numeric value can still be a wrong currency or unavailable at the decision.
3. Walk backward from each output ID through parse, normalization, mapping, filtering, features, labels, model and report to raw source snapshot/version. For every node, inspect code digest, parameters, environment, exact input/output IDs and the validation result. Include query and universe versions and branch-specific cleaning; unchanged code over a mutable source does not pin historical inputs. No branch may discard source identity or selection history.
4. Match claimed source/version and artifact locators to the retained evidence. Review rights and retention before keeping raw bytes, metadata or a checksum. For non-retainable data, keep only permitted metadata/checksum and state the resulting reduced reproducibility; do not describe a non-reconstructable chain as a full rerun capability.
5. Record each acceptance, rejection or unresolved dependency with a scoped reason. A required-boundary failure follows the declared quarantine-and-block policy: preserve a compliant failure record and stop downstream publication. Merely logging an exception while publishing the feature fails the policy. Unknown clock tolerances, cutoff rules or source versions are unresolved obligations, not passing results.

## Unexecuted three-stage toy falsifier: exercise only

The overview proposes a three-stage toy pipeline: stage 1 parses a synthetic raw input version; stage 2 normalizes units and applies an explicitly versioned mapping table; stage 3 produces a feature. This is a teaching design, not an allocated input/output dataset pair, transformation record, frozen experiment specification or execution. No fixtures, artifacts, quarantine records or measured outcomes have been produced here.

If implemented later with authorized synthetic fixtures, establish a baseline lineage, then change one raw input version, one unit conversion and one mapping table version **in turn**, keeping other factors fixed. Each mutation must change the derived artifact ID/lineage and identify its exact upstream cause. Test the dependency change even when a coincidental numerical feature value stays equal: lineage must distinguish materially different inputs and derivations, not just hash the final feature value. Preserve the mutation-to-cause trace rather than reporting only that a digest changed.

Then break a required field. The proposed assertion is that downstream computation is blocked and a quarantine record explains the boundary failure. Subscribe to or inspect the actual publication/block outcome in any later implementation; the presence of an error message alone is insufficient. The falsification criterion is unchanged: **two materially different inputs resolve to indistinguishable lineage, or a failed contract still yields a published feature**. These are proposed pass/fail conditions, not observed passing checks or scientific results. No transformation or run-result record is created from this exercise.

## Failure modes and validation limits

The review targets drift hidden by permissive parsing; lost source IDs; mutable upstream tables altering old runs; lineage that pins code but omits query/universe versions; branch-specific cleaning with undocumented selection; and retention policies that allow prohibited raw data to leak into artifacts. Each failure can invalidate the relevant boundary or restrict reproducibility without establishing anything about forecast quality or tradability. Exact revisions and readable DAGs support audit but cannot authenticate the original observations or substitute for independent QC.

## Primary reference scope carried from the overview

- [W3C PROV Overview](https://www.w3.org/TR/prov-overview/) - **Grade 1** for the W3C primary provenance model overview (2013), foundational/novel vocabulary for entities, activities, and agents. It is a generic provenance model, not a finance-specific contract or proof of point-in-time correctness.
- [OpenLineage specification](https://openlineage.io/docs/spec/) - **Grade 5** for primary project specification/docs described in the overview as actively maintained; useful run/job/dataset event model. Adoption and completeness depend on implementation; no current release or adoption audit was performed in this migration.
- [Data Contract Specification](https://github.com/datacontract/datacontract-specification) - **Grade 5** for the primary open-source, versioned technical specification repository. It is evolving, and schema conformance does not guarantee semantic validity.

These are inherited, claim-scoped reference annotations, not new evidence-assessment records or document-wide quality scores. Only the local overview was reviewed for this migration; no external full text, repository version, or endpoint was retrieved. No grade supports predictive utility, historical coverage, latency, or a tradable edge. Citation locators remain navigational prose until exact reviewed source revisions are authored; no invented typed citation targets are supplied.

## Navigation and origin

Migrated from [[Data contracts and lineage]], retained as the lossless overview with its original YAML. Connected: [[Research pipeline architecture]] · [[Experiment reproducibility]] · [[Data validation patterns]] · [[Data provenance and point-in-time]]. The typed uses relation pins the exact concept revision defining the boundary being reviewed; external references remain scoped prose locators, not fabricated source-revision records.
