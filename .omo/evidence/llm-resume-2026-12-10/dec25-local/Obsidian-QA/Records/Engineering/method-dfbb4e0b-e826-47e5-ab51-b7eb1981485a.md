---
schema_version: "1"
record_id: "method-dfbb4e0b-e826-47e5-ab51-b7eb1981485a"
record_type: "method"
revision_id: "sha256:f1fba9f7570519c515c6984d862d9fe254f3b256a91d41531ee5f69014c121a2"
title: "Layered validation and reconciliation procedure"
status: "draft"
created_at: "2026-10-27T00:00:00Z"
updated_at: "2026-10-27T00:00:00Z"
curator: "OmO task-11 migration; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original library synthesis of the local authored overview; no restricted observations or external documents are reproduced."
scope: "Reusable structural, instrument-domain, temporal and cross-source validation design and reporting; not an executed dataset review."
limitations: ["No actual dataset, provider snapshot, validation implementation, exception log or measured quality outcome was supplied.","Cross-source agreement alone cannot establish source accuracy or point-in-time fitness.","Quality thresholds and hard-failure policy must be justified for a named instrument, source and research use, not tuned to strategy performance."]
unknowns: ["implementation_locator|not_applicable|This reusable procedure is not tied to a supplied versioned validator implementation; a curator must identify one before claiming execution."]
relations: ["uses|concept-6c825bf1-c689-44f1-99f2-05642f3960d9@sha256:a986af4829f78928bc2f83340c8153b19118ebf331eb2bfafa043903beaef45a"]
objective: "Specify and review layered data-quality gates and a traceable disposition report for a named dataset and research use, without treating a proposed check as an observed result."
inputs: ["A named source's permitted raw input or source locator, declared schema, keys, completeness/pagination expectations, requested range and intended use.","Instrument-specific domain rules for units, identifiers, adjustment, sign, quote or bar semantics and missingness.","Event, publication, vintage, receipt, processing and decision clocks as applicable, source calendar and timezone policy.","Optional independent sample source or official release matched by venue, contract, price type, units and vintage; previous source vintages and provider notices when available."]
outputs: ["A proposed or, if later executed, observed per-rule report with counts, examples, rule versions, offending keys and values, source/run identity, pass/warn/quarantine disposition and reviewable exceptions.","Scoped unresolved findings for missing source clocks, rights, mappings or independent comparisons; no inferred passing result.","Documented cross-source differences and source-vintage/drift diagnostics when actual observations are available."]
assumptions: ["Rules and warning/failure severities are predeclared for the source, instrument and intended use.","Raw observations and diagnostics are retained only when permitted by rights and privacy constraints.","Comparison sources are aligned by identifiers, units, clock, adjustment, session and vintage before discrepancy analysis."]
steps: ["Declare dataset and research-use scope, source/status, expected columns/types, keys/duplicate policy, nulls, pagination and coverage; version the rules before interpretation.","Evaluate structural parseability and completeness separately from instrument-aware domain invariants, preserving malformed examples rather than silently coercing them.","Check event order, sequence gaps and duplicates, market sessions/holidays/DST, source release vintages, receipt and feature-ready times against the proposed decision cutoff.","For any permitted sample comparison, align identifiers, venue, timestamp, price type, units, adjustments and macro vintage/seasonal status before computing discrepancy distributions.","Review missingness, stale marks, impossible jumps, unit distributions, symbol counts, latency, quote age, duplicate rate, schema changes and source-vintage row/value changes with provider notices.","Assign justified hard-fail, warning or informational disposition; quarantine invalidating errors, keep plausible anomalies under review and record each exception explicitly.","Preserve permitted raw input, rule and version, row key, observed value, examples/counts, operator or run ID and final disposition in the quality report."]
applicability: "Research data ingestion and review across price bars, quotes, fundamentals, futures, options, macro releases and event-time feeds, with rules adapted to each source and intended use."
failure_modes: ["Schema passes while wrong units, time meanings, identifiers or missing pagination corrupt interpretation.","Generic positive-price or quote-order rule rejects legitimate instrument states without an explicit exception policy.","Corporate-action or futures-roll mismatch manufactures returns or false cross-source differences.","Stale prices, DST shifts, market holidays or unavailable source vintages masquerade as usable point-in-time history.","Sequence gaps invalidate reconstructed book state but are downgraded to warnings.","Distribution shift is attributed to a market regime without investigating pipeline and provider changes.","Warnings are deleted automatically or exceptions are selected because observations harm a strategy."]
validation_checks: ["Structural columns/types, non-null rules, key uniqueness or duplicate policy, parseable timezone-aware fields, status, nonempty response, pagination and coverage.","OHLC ordering, market-aware price/size signs, bid/ask locked/crossed policy, corporate-action alignment and returns, contract/option and macro field coherence.","Monotone sequence and duplicate/out-of-order counts, sessions/holidays/DST, release/vintage and availability cutoffs.","Sampled second-source or official-release differences after matching units, price type, identifiers, adjustments, session and vintage.","Complete report fields, rule versions, reasoned severity, explicit exception approvals and no silent anomaly deletion."]
implementation_locator: "not_applicable"
---
# Layered validation and reconciliation procedure

## Objective and design boundary

Apply [[concept-6c825bf1-c689-44f1-99f2-05642f3960d9|Structural, domain, and temporal data quality]] to a specific research use only once the input contract and source clock are known. This method describes checks to design and what a report must contain. The source [[Data validation patterns]] is a reusable overview, not an execution log; no source dataset, rule run, exception approval, provider sample or empirical result is asserted here. A declared rule does not establish that any observation passed it.

## Structural gate

Declare expected columns and types, nullable/non-null obligations, unique key or duplicate policy, parseability and timezone awareness. Check nonempty response, acceptable source status, pagination completion, expected coverage and plausible row counts for the requested range. A parseable value may still carry the wrong unit or identifier, and an apparently sparse valid table may reflect a missing page. Preserve the offending key and raw value where retention permits.

## Instrument-domain gate

For OHLC bars, test `low <= min(open, close) <= max(open, close) <= high` and source/instrument-specific price and volume signs. For quotes, test bid/ask ordering under an explicit locked/crossed-state policy and nonnegative sizes. Reconcile returns against correctly aligned, corporate-action-adjusted prices. Fundamentals need coherent units, reporting period, filing accession and availability timestamp; futures need contract code, expiry, multiplier, delivery month and roll mapping; options need underlying, strike, expiry, call/put, multiplier, quote quality and Greeks/model version. Macro values need units, seasonal adjustment, reference period, release/vintage and preliminary/final status. Do not impose a generic rule that erases valid instrument-specific observations.

## Temporal and comparison gate

Count out-of-order and duplicate events, and check monotone event/sequence order where required. An invalidating order-book sequence gap is a hard-failure candidate, not just a cosmetic count. Review sessions, holiday calendars, daylight-saving shifts and outages. Align reference/event time with publication, receipt, processing/feature-ready and decision cutoff before calling a record point-in-time usable; the source note does not supply those clocks for a particular dataset.

For a sample of liquid contracts, align venue, contract code, timestamp, price type and units across sources, including corporate-action/roll conventions, then inspect difference distributions, systematic offsets, session mismatches and stale marks. Official macro comparisons require matching release/vintage and seasonal-adjustment state, not just reference dates. Compare previous and current source vintages, counting changed rows and values. Agreement limits observed discrepancies, but neither source is proven correct. No actual sample or distribution is measured in this migration.

## Report, severity and drift review

Version each validation rule and store counts and examples with source/run or operator identity, row key, observed value, disposition and explicitly approved exceptions. A malformed schema or gap invalidating book state may be hard failure; an unusual but plausible return merits warning, while a source-update count may be informational. A warning must not automatically remove an observation; quarantine hard failures without silently coercing inputs or defining invalidity by whether a row harms backtest performance.

Track coverage, missingness, duplicate rate, quote age, latency, symbol counts, unit distributions, schema/version changes and cross-source residuals over time. A sudden feature shift may be a collection change or a real regime shift: compare provider notices and source metadata before attribution. Pandera is one possible Python library for declaring schemas and coded checks, but its presence cannot choose economically valid rules; no library version or script is implemented here. The broader [[Schema domain temporal validation]] includes a separate proposed synthetic QC exercise; it is not a fixture run or measured result of this method.

## Navigation and origin

Migrated from [[Data validation patterns]], retained as a lossless overview. Connected: [[Data provenance and point-in-time]] · [[Market data]] · [[Research pipeline architecture]] · [[Order book data and event-time reconstruction]] · [[Schema domain temporal validation]] · [[Data contracts and lineage]]. The typed `uses` relation pins the finalized concept definition; these topic links are navigation, not additional fabricated revision dependencies.
