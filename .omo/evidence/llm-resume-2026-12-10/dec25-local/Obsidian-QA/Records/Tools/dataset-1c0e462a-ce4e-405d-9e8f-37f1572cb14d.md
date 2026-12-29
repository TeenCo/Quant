---
schema_version: "1"
record_id: "dataset-1c0e462a-ce4e-405d-9e8f-37f1572cb14d"
record_type: "dataset"
revision_id: "sha256:edb9b15f9706b870aa967735dd606fbbc46a5d220637eab010e14cb2603eb78a"
title: "LSE daily-candle ten-call acquisition pilot - 2026-10-18"
status: "draft"
created_at: "2026-10-29T00:00:00Z"
updated_at: "2026-10-29T00:00:00Z"
curator: "OmO task-11 migration; human review pending"
origin: "record_synthesis"
access: "local_only"
rights_basis: "User-authorized local pilot documented in authored notes; retain private JSONL and SQLite under provider terms. Product-specific research, retention, redistribution and external-model rights remain unverified; SDK licensing is not data permission."
scope: "Only the first 2026-10-18 ten-call synchronous daily-candle pilot: six completed symbol tasks and 28,475 reported rows in ten partitions. Excludes later 1,000/10,000-call batches, all series, reference exports, raw ticks, options, streams and current provider coverage."
limitations: ["Authored aggregate documentation reviewed only; no private JSONL, SQLite manifest or raw sample artifact read in this migration.","Reported QC is historical, not newly rerun or independently replicated.","The note reports 3,194 rows for each crypto instrument and four 5,000-row FX pages; those figures alone sum to 26,388, so remaining continuation-page counts and the 28,475 total cannot be independently reconciled from the prose.","The later sections of the pilot note describe different batches and are outside this dataset identity."]
unknowns: ["retrieved_at|unknown|Only the pilot date 2026-10-18 is documented; exact first/last request UTC instants are not established. Curator must recover private run timestamps.","fitness|unknown|Named-use rights, independent accuracy, acquired date bounds, calendars, vintage clocks and complete QC are unresolved; curator must establish them before research use."]
relations: ["derived_from|method-e65b6768-b60e-4667-8638-e12b7cf47ad4@sha256:c09ca9b7abc06d029417680008367378553283bf5ed74c21b2c9b35d44592539"]
provider_product_query: "London Strategic Edge SDK 0.14.0; user ran sync_lse_daily_and_series.py --execute --max-calls 10 and confirmed FETCH DAILY/SERIES, yielding ten synchronous 1d-candle requests capped at 5,000 rows each; no history(), dataset() or stream() call."
source_version: "SDK 0.14.0; catalog lse_catalog_20261018T135141Z.json and preflight lse_metadata_preflight_20261018T135558Z.json; first pilot described in LSE daily series acquisition pilot, Scope and provenance through Result, dated 2026-10-18."
retrieved_at: "unknown"
universe_identifiers: "Six candle tasks: BTC/USD, ETH/USD and four FX pairs whose exact symbols and mappings are not enumerated in the reviewed prose. No series instruments were acquired in this pilot."
advertised_coverage: "Historical manifest target: 4,243 candle/synthetic symbols and 15,537 series symbols, 19,780 tasks based on provider catalog bounds capped at snapshot date. These are planning metadata, not acquired or independently complete histories."
acquired_coverage: "Reported ten-call pilot only: six completed candle tasks, ten JSONL page partitions, 28,475 returned rows and approximately 10.6 MB local output. Four FX pages reached 5,000 rows and continued from the next observed date; BTC/USD and ETH/USD reportedly returned 3,194 rows each. At this checkpoint 4,237 candle plus 15,537 series tasks remained, 19,774 total. Exact per-symbol spans, continuation counts and private checksums are not supplied."
qc_performed: ["Historical pilot note reports checking duplicate (dataset, symbol, timestamp) keys, basic OHLC bounds and within-partition timestamp order across the pilot.","Migration reviewed the authored guide, companion and dated pilot/catalog/schema notes only; no row-level validation rerun."]
qc_findings: ["Historical report: zero duplicate keys, zero low <= open/close <= high violations and no backwards within-partition timestamp sequences.","Six completed candle tasks are reported; pagination without overlap is reported, not independently reproduced.","Simple invariants do not establish prices, volume meaning, coverage, source correctness or point-in-time availability.","Per-page prose does not provide the complete arithmetic needed to independently reconstruct 28,475; retain the reported total without inventing continuation counts."]
acquisition_state: "complete"
fitness: "unknown"
fitness_use: "Bounded pilot lineage and structural-QC planning only; not established fit for point-in-time forecasting, execution simulation, strategy returns or comprehensive market-history research."
schema_keys: "Daily candle fields reported in separate bounded-schema context: symbol, open, high, low, close, volume, timestamp; pilot QC key (dataset, symbol, timestamp). Preserve provider fields and task/page lineage. Exact pilot schema, null/type behavior and manifest columns were not inspected. Series date/symbol/value schema is a distinct unacquired family."
revision_policy: "Freeze this identity to the first ten-call 2026-10-18 pilot; later acquisitions require separate bounded identities/revisions, never widening this one. Provider historical corrections, adjustment rules and vintage retention are not established."
time_semantics: "1d candle timestamps require vendor-specific event/session, timezone/calendar and publication/receipt analysis. Separate schema samples show ISO Z daily timestamps, but do not validate pilot clocks. Exact retrieval instants, historical availability, revisions and decision-time cutoffs are unknown; do not infer them from catalog dates or library creation time."
missingness_biases: ["Six early manifest tasks are not a representative full-universe sample.","Four FX identities, acquired spans, missing-session expectations and mapping history are unavailable in the reviewed aggregate prose.","Provider history may be revised, survivor-selected or venue-specific; volume units and corporate-action semantics require separate review.","Neither the 29-call/80-row endpoint schema sample nor later bulk batches belong to this ten-call collection."]
---
# LSE daily-candle ten-call acquisition pilot - 2026-10-18

## Historical boundary

This record was split from [[Tools/Run LSE daily series sync]]. Only the first sections of [[LSE daily series acquisition pilot]] document this collection. The subsequent batch sections are excluded. [[LSE catalog coverage review 2026-10-18]] and [[LSE bounded schema sample findings 2026-10-18]] supply context, not additional acquired rows or QC for this collection.

`acquisition_state: "complete"` means only the reported bounded ten-call collection was written; it does not mean all 19,780 target tasks were acquired or that independent completeness was established. `fitness: "unknown"` and unresolved product rights block downstream research conclusions.

## Lineage and review depth

Private outputs are JSONL page partitions and acquisition_manifest.sqlite under the local lse_daily_series directory outside the vault. Their checksums and exact row contents were not inspected. The pinned derived_from relation identifies the reusable documented method, not an exact historical code digest or evidence of newly executed calls.
