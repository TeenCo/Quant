---
schema_version: "1"
record_id: "method-a8ba887f-f140-45cf-ad72-f2d49e4bf8e4"
record_type: "method"
revision_id: "sha256:e09dd0f671eb769ed1af95ab525d2d5edf8b94379b1844eafd7e4f4a2b2333ca"
title: "Experiment Reproducibility and Audit Trail"
status: "draft"
created_at: "2026-10-27T00:00:00Z"
updated_at: "2026-10-27T00:00:00Z"
curator: "research-library migration"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Synthesized from the vault's authored research method; permitted for sharing."
scope: "Reusable procedure and templates for documenting research experiments and audit trails."
limitations: ["A complete record improves auditability but does not establish valid data rights, point-in-time fitness, scientific validity, or external validity."]
unknowns: []
relations: []
objective: "Enable an independent researcher to reconstruct what was run, on which data version, using which code, parameters, and validation design, and determine what the result does and does not establish."
inputs: ["A bounded research question and validation design.", "Exact source/product, query, terms, data version and permitted snapshot or a documented reason it cannot be retained.", "Code revision or digest, dependency/environment lock or container digest, parameters, seed where applicable, and data ordering and execution details.", "Universe, dates, feature cutoff, validation splits, benchmark, costs, uncertainty method, and limitations."]
outputs: ["A run manifest recording identity, UTC creation time, hypothesis, code, environment, sources, sample, validation, model, execution assumptions, results, artifacts, and limitations.", "A compact report linking its hypothesis, estimand, source/vintage, universe, split and selection protocol, baseline, net-cost assumptions, uncertainty, results by time/regime, diagnostics, limitations, and next falsification to the run ID and data/code digest.", "An explicit achieved reproducibility level and a record of negative and failed runs."]
assumptions: ["Inputs may be recorded only to the extent permitted by source terms and rights.", "A reproducibility level describes reconstructability, not truth, predictive value, or broad external validity.", "A seed alone does not guarantee repeatability when code, library versions, data ordering, or distributed execution differ."]
steps: ["Define the run identity, hypothesis, code revision or digest, environment, data sources and terms, immutable data version or retention limitation, universe, sample dates, and feature cutoff.", "Record the validation design, folds, final holdout policy, model class and explicit parameters, seed or not-applicable status, benchmark decision price, fees, spread, impact and latency assumptions.", "State whether the numerical goal is bitwise identity, metric agreement within a tolerance, or conceptual replication; record package/runtime/hardware, deterministic settings, seeds, and tolerances.", "Preserve the compact report and permitted output artifact paths, connecting tables and plots to the run ID and data/code digest; do not publish screenshots without underlying computation metadata.", "Retain failed, null, and negative runs and their limitations as part of the audit trail.", "Check a rerun or independent reproduction where possible; report the achieved level and what remains unreconstructed."]
applicability: "Use for planning and documenting research executions and audit trails; the procedure and manifest are reusable templates and do not imply that any particular experiment was scheduled or run."
failure_modes: ["Credentials, personally identifying information, or restricted raw data are placed in a shared manifest or vault.", "A source label or mutable path is mistaken for an immutable version or hash.", "A seed is treated as sufficient for bitwise reproducibility across differing hardware, BLAS libraries, GPU kernels, parallel reduction order, or nondeterministic algorithms.", "A screenshot or artifact is detached from its run ID and data/code digest.", "Prospective testing is treated as proof of broad external validity.", "Failed or negative runs are omitted, hiding trial history."]
validation_checks: ["Verify source/product, query, terms, snapshot/version, schema, source time semantics, and validation findings are recorded or explicitly unavailable with a reason.", "Verify code revision and dependencies, universe, feature/label definitions, costs, splits, model parameters, and validation/selection design are pinned.", "Verify the stated reproducibility level matches what can actually be reconstructed and identifies any missing inputs.", "Verify numerical identity/tolerance goals and relevant runtime, package, hardware, deterministic settings, seeds, and tolerances are stated.", "Verify output metrics, uncertainty, artifacts, limitations, and negative/failed trials are linked to the run identity and exact data/code digests.", "Verify a rerun or independent reproduction is recorded only if it was actually performed."]
implementation_locator: "Not implemented as a dedicated runner; this record specifies a documentation procedure and manifest/report contract."
---
# Experiment Reproducibility and Audit Trail

Reproducibility means an independent researcher can reconstruct what was run, on which data version, using which code, parameters, and validation design—and can determine what the result does and does not establish.

## Run manifest fields

```yaml
run_id: unique-id
created_at_utc: timestamp
hypothesis_id: link-or-id
code_revision: commit-or-digest
environment: lockfile-or-container-digest
data_sources:
  - source: provider/product/endpoint
    query: redacted-query-parameters
    retrieved_at_utc: timestamp
    snapshot_id: immutable-version-or-hash
    license_reference: source-terms-link
sample:
  universe_version: identifier
  start: YYYY-MM-DD
  end: YYYY-MM-DD
  feature_cutoff: timestamp-rule
validation:
  design: walk-forward/purged/etc
  folds: list-or-specification
  final_holdout_policy: description
model:
  class: model-or-rule
  parameters: explicit-values
  seed: integer-or-not-applicable
execution:
  benchmark: decision-price-definition
  fees_spread_impact_latency: assumptions
results:
  metrics: names-and-values
  uncertainty: method-and-values
  artifacts: paths
limitations: list
```

Do not place API keys, credentials, personally identifying data, or restricted raw data in the vault or a manifest committed to a shared repository. Store secret references, not secret values.

## Reproducibility levels

1. **Narrative:** a human-readable report explains the idea, but exact inputs/configuration may be missing.
2. **Scripted:** code and parameters can rerun against the same source, but source history may have changed.
3. **Snapshot-pinned:** inputs are versioned/hashed where terms permit; code and environment are recorded.
4. **Point-in-time reproducible:** vintage data, release/arrival clocks, historical universe, and decision cutoffs are reconstructable.
5. **Prospective:** the method is locked before new observations arrive and results are recorded prospectively.

Research claims should state which level was achieved. Prospective testing does not automatically imply broad external validity.

## Determinism and numerical reproducibility

Exact bitwise reproduction may be impossible across hardware, BLAS libraries, GPU kernels, parallel reduction order, or nondeterministic algorithms. State whether the goal is bitwise identity, metric agreement within a tolerance, or conceptual replication. Record package/runtime/hardware, deterministic settings, seeds, and tolerances. A seed alone does not guarantee repeatability when code, library versions, data ordering, or distributed execution differ.

## Artifact and report contract

Keep a compact report with hypothesis, estimand, source/vintage, universe, split and selection protocol, baseline, net-cost assumptions, uncertainty, results by time/regime, diagnostics, limitations, and next falsification. Link tables/plots to their run ID and data/code digest; do not publish screenshots without the underlying computation metadata. Preserve negative and failed runs as part of the reproducibility record.

## Experiment tracking tools

MLflow Tracking, DVC, Git, dependency lockfiles, and data-package descriptors can help record code/data/metrics/artifacts. They are optional implementations, not substitutes for a clear hypothesis, source permissions, timestamp logic, trial accounting, and methodological review.

## Reproducibility checklist

- [ ] Exact source/product, query, and terms recorded.
- [ ] Immutable raw snapshot or a documented reason it cannot be retained.
- [ ] Data dictionary, schema, source time semantics, and validation results saved.
- [ ] Code revision and dependencies pinned.
- [ ] Universe, feature/label definitions, costs, splits, and model parameters specified.
- [ ] All trials, including failed/null runs, preserved.
- [ ] Output metrics/artifacts and limitations linked to the run.
- [ ] Re-run or independent reproduction checked where possible.

Related: [[Research pipeline architecture]], [[Research pipelines]], [[Overfitting controls]], [[Data provenance and point-in-time]], [[Research workflow]], [[Manifests tracking security and licensing]], [[Data contracts and lineage]].

Typed source backlink: [[Experiment reproducibility]].
