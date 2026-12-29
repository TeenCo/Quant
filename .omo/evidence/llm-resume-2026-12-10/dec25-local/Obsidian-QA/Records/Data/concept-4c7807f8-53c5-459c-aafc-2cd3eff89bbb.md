---
schema_version: "1"
record_id: "concept-4c7807f8-53c5-459c-aafc-2cd3eff89bbb"
record_type: "concept"
revision_id: "sha256:8729585dc4ce9a1412883a5ba4734d7aeaa4293378c3cb837d6adb74313ec442"
title: "Data provenance and point-in-time integrity"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "OmO task-11 migration; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis of the local authored overview; no provider data or external source assets are reproduced."
scope: "Reusable provenance, vintage, rights, clock and coverage distinctions for quantitative research; no concrete dataset or observed audit result."
limitations: ["Documented source policies do not establish actual historical availability, completeness or research fitness.","Only the local overview was reviewed; FRED and ALFRED behavior is carried as its reference, not independently reverified.","No data acquisition, raw-row review, lineage execution or empirical edge validation was performed."]
unknowns: []
relations: []
definition: "Data provenance identifies the source and version of an observation and its derivation; point-in-time integrity additionally requires evidence that the eligible version and all required dependencies were available by the stated decision cutoff."
assumptions: ["Source identity, version identity, entity identity and derivation history remain distinguishable.","Historical availability must be supported by release and operational clocks rather than inferred from an event date.","Retention, storage and redistribution follow the applicable data rights."]
exclusions: ["Not a dataset acquisition or completeness report.","Not an executed audit, transformation, experiment or evidence assessment.","Not proof of licensing permission, historical tradability or predictive utility."]
---
# Data provenance and point-in-time integrity

## Source identity, version and rights

An accurate value today need not be the value a researcher could have known then. Revision, backfill, adjustment, modern identifier mapping and correction can introduce look-ahead, survivorship and measurement bias. Identify the publisher, product, endpoint/file and documentation separately from the particular response or release version. Preserve original keys and dated ticker/name/venue mappings: a stable entity identifier is not a guarantee that the historical universe includes delistings, mergers, spin-offs, bankruptcies, suspensions or expirations. A modern continuous or adjusted series is not the same object as an individual historical security or contract.

A provenance card records source and claim-scoped evidence grade; identifiers and mapping history; universe/geography/venues and exclusions; clocks, timezone, precision and calendar; revision, backfill and corporate-action policy; native frequency and aggregation/bar convention; span, gaps and coverage changes; units, adjustment, currency, roll and other transformations; research/commercial/storage/retention/redistribution rights; retrieval query, parameters, time, package/schema version and permitted checksum; and validation results and caveats. A citation, source identity and permission are different facts. Raw snapshots are retained only when permitted; compliant metadata or checksums cannot reconstruct discarded responses or confer rights.

## Vintage and correction distinctions

- **Vintage-aware:** prior versions can be reconstructed by date, preserving initial release and later revisions.
- **Latest-history only:** corrected current history overwrites prior releases; without superseded values and correction timestamps it cannot establish historical knowledge.
- **Unknown:** revision behavior is not documented or tested.

Keep reference period and release timestamp separate. Final corrected values may improve descriptive analysis without supporting historical simulation. If vintage history is missing, label the affected field **not point-in-time verified**, then exclude it from strict historical tests or explicitly bound its potential effect; an unexplained timing assumption is not a verified vintage.

## Clock contract and decision cutoff

Reference/event time describes economic activity or a market event. Publication/availability time describes first access by the relevant decision-maker. Record vendor time, exchange sequence, ingestion/local receipt and processing/feature-ready time when relevant, alongside timezone, precision and trading calendar. None may silently stand in for another. Public release can precede actual receipt or feature readiness; an operational decision cutoff must respect all required availability dependencies rather than just the event date.

An as-of join selects the latest eligible version per series/reference period under the declared release and aggregation rule. The overview's publication-time condition is `published_at <= decision_time`; actual operational use also requires relevant receipt and processing availability. A version table ordered by publication/availability time is necessary; joining on reference month alone leaks later releases. If revisions are overwritten, exact reconstruction is unavailable and must be labeled accordingly.

## Coverage, validation and fitness

Separate provider coverage/access claims, acquired observations, independently sampled QC and suitability for a named research use. Catalog metadata and successful ingestion do not establish full coverage. Schema/type/unit checks, missing codes, key uniqueness, duplicates, gaps, sequence/clock monotonicity, coverage counts by instrument/date/region/venue/vintage, impossible values, jumps, adjustments, corporate-action reconciliation and cross-source checks each answer narrower questions. Preserve preliminary, revised, estimated, suppressed and stale flags.

Even passing those checks does not establish point-in-time fitness or predictive utility. Official, complete, real-time and free are distinct claims. A small access sample and terms review precede scaling or redistribution; neither is an executed result in this record. Trace derived fields through source record/version -> parsing -> unit/time normalization -> entity mapping -> cleaning -> feature aggregation with exact code, parameters and upstream IDs. A syntactically connected lineage graph can still omit a needed source vintage, mapping or availability clock.

## Reference scope and navigation

The original overview names FRED observation real-time periods and `vintage_dates`, and ALFRED dated vintages, as a macro-data pattern while warning that series have different release/revision semantics. This migration preserves that reference without fetching documentation, assigning a new evidence grade or claiming a verified current API contract. No typed source-revision citation is invented.

Origin: [[Data provenance and point-in-time]], retained as the lossless overview. Procedure: [[method-9c126db9-7a98-4b74-ae40-047bfc3c5cbf|Lineage and decision-cutoff audit]]. Connected: [[Source grading]] · [[Market data]] · [[Feature engineering]] · [[Alternative-data research design]] · [[Research pipelines]] · [[Financial data source directory]] · [[Bitemporal versioned joins]] · [[Identifier and security master lifecycle]] · [[API quotas retries and raw snapshots]].
