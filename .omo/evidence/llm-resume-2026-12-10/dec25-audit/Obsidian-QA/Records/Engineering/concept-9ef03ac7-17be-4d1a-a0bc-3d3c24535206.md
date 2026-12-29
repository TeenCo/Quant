---
schema_version: "1"
record_id: "concept-9ef03ac7-17be-4d1a-a0bc-3d3c24535206"
record_type: "concept"
revision_id: "sha256:80c05f1614dd90c23d6f6c9b63a4b18c537ea421d86cf71747dc89f88f06cf2c"
title: "Research pipeline stages and artifact boundaries"
status: "draft"
created_at: "2026-10-27T00:00:00Z"
updated_at: "2026-10-27T00:00:00Z"
curator: "OmO task-11 migration; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original library synthesis of the local authored overview; no provider-derived observations or restricted source assets retained."
scope: "Provider-neutral architecture for repeatable quantitative data research, from source registration through reports; no particular provider or deployed pipeline."
limitations: ["Architecture and declared boundaries do not establish that a pipeline, dataset, experiment, or validation run exists.","Schema conformance alone cannot establish economic correctness or point-in-time fitness.","Retention and reproducibility depend on source-specific terms and the artifacts permitted under them."]
unknowns: []
relations: []
definition: "A research pipeline is a sequence of source registration, reproducible acquisition, immutable raw snapshots, validation, canonical and derived data layers, experiment records, and reports, with explicit lineage, time semantics, rights, and failure boundaries between stages."
assumptions: ["Sources, revisions, timestamps, keys, data rights and permitted retention can be described before downstream use.","Raw observations are preserved when permitted and transformations are deterministic and versioned.","A consumer checks the producer's contract and availability semantics before using an artifact."]
exclusions: ["Not an acquired dataset, implemented transformation, executed experiment, or measured outcome.","Not proof of unbiased evaluation, reproducible raw access, historical completeness, predictive value, or tradable edge.","A point-in-time join is not interchangeable with a descriptive join against latest revised history."]
---
# Research pipeline stages and artifact boundaries

## Lifecycle and separation of concerns

The provider-neutral architecture in [[Research pipeline architecture]] is:

```text
source registry → acquisition → immutable raw snapshot → validation → canonical tables
               → point-in-time features/labels → experiment run → report/artifacts
```

The registry describes the owner, dataset/product and endpoint, authentication, rate limits, terms, native schema, timestamps, revisions, expected updates and fallback. Acquisition records explicit range, symbol, request parameters, API/package version, retrieval time and required user agent. Keep secrets outside source control. An original response is a different artifact from a cleaned or adjusted table: preserve each version and correction rather than overwriting history. Validation examines structural, domain and temporal conditions before transformation. Quarantine and exception disposition retain the reasons for exclusion, including cases where crashes, illiquid instruments or failed issuers might otherwise disappear through selective cleaning.

Canonical layers retain provider identifiers alongside normalized identifiers; original event, publication, receipt and timezone information survives normalized time representation. Distinguish raw, cleaned, adjusted, feature and label layers. Point-in-time joins enforce actual availability before the decision cutoff; a latest-history join is only a descriptive view. Each derived layer has deterministic versioned input lineage and declares schema, primary key, sort order, clocks, units/currency, null policy and invariants at its boundaries. A valid schema is an engineering check rather than proof of economic correctness.

Experiment records have run ID, hypothesis, data/source snapshot IDs, commit or code digest, environment/lockfile, configuration, seed, sample and split boundaries, feature and label versions, costs, metrics, warnings and artifacts. Failed and null trials remain visible under their experiment. A report should be reconstructable from its run manifest and include the source card, split, benchmark, uncertainty, net costs, regime breakdown, limitations, tested variants and next falsification. A tracking tool such as MLflow can collect these fields but cannot itself prevent biased splitting or repair missing lineage.

## Example layout and rights boundary

The original overview's illustrative layout separates `configs/` without secrets, `manifests/` with metadata and checksums, `src/` with acquisition/validation/transforms/models, `tests/` with schema/time/mapping/leakage invariants, `data/raw/` with immutable or object-store-backed snapshots, `data/processed/` with canonical features and `reports/` with decisions; `README.md` names the hypothesis, owner and terms, while `pyproject.toml` pins the environment. This layout is an example, not an assertion that such a project exists. Keep bulky data outside ordinary Git history and version authorized pointers or manifests. Credentials stay in ignored configuration or a secrets manager.

If source terms prohibit raw retention, a run may lack snapshot-level reproducibility. Preserve only permitted query metadata, source version, retrieval time, field dictionary, license reference and response hash if allowed, while explaining that re-query may return a different historical revision. Rights and lineage restrictions still apply to derived artifacts. State the attained reproducibility level rather than claiming full replay from a checksum.

## Navigation and origin

Migrated from [[Research pipeline architecture]], retained as the lossless overview. The linked [[method-8d548cd5-8897-4a65-97bf-0cfe020f95e7|Pipeline acquisition, validation and recovery protocol]] describes the proposed procedure, not an executed pipeline. See [[Data provenance and point-in-time]], [[Data contracts and lineage]], [[Experiment reproducibility]] and [[Research pipelines]] for related boundaries.
