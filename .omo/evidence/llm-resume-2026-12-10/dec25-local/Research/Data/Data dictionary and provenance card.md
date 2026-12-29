# Data Dictionary and Provenance Card

Copy this template into a dataset note before using new data.

Use one card per source product and one field-level dictionary for consequential variables. Preserve the distinction between a source's own description and empirical validation of its completeness, latency, and stability.

For a typed library record, use the `dataset` fields in [[LLM research library schema]] and preserve its stable `record_id` when the note moves. Revision IDs change with content; pin downstream variable, transformation, experiment, and approval references to exact revisions. This prose card is a capture aid, not itself a schema-valid record.

## Identity

- `record_id` / `record_type` / `schema_version` / `revision_id`:
- `status` / `curator` / `origin` (`user_input`, `web_source`, `model_inference`, `record_synthesis`):
- `access` (`shareable`, `local_only`, `restricted`, `unknown`):
- `rights_basis`: permission basis, product and agreement scope, retention, commercial use, derived-data, attribution, redistribution, expiry/termination, and permitted artifact destinations:
- Dataset / table / series name:
- Publisher / vendor:
- Official documentation and landing page:
- `provider_product_query` (endpoint / file product / query):
- Provider-asserted source claims and their exact documentation/version/locator:
- `source_version` (SDK / schema / provider version):
- `retrieved_at` (timestamp and timezone):
- Query parameters or redacted query digest; never include credentials, tokens, or secret-bearing URLs:
- Snapshot/manifest ID and content hash only when retention and hashing are permitted:

## Universe and identifiers

- `universe_identifiers`: instruments/entities/stations and universe definition:
- Stable identifiers:
- Symbol/entity mapping source and history:
- Delisted, merged, inactive, or missing entities retained?
- Venue, geography, reporting population:
- `advertised_coverage`: provider-claimed universe and coverage (locator, date/version, and scope):
- `acquired_coverage`: coverage actually observed (start/end, partitions/pages/rows or bounded inventory, retrieval time, and manifest evidence):
- Explicit gaps between advertised and acquired coverage; do not infer acquired completeness from a catalog or successful request:

## Time semantics

- Reference time / period described:
- Event time / when the underlying event occurred:
- Publication time / first public release:
- Receipt time / when this collector actually received this vintage:
- Processing time / feature-ready time after parsing, validation, and transformations:
- Decision time / simulated or intended action cutoff:
- Timezone and daylight-saving policy:
- Frequency / event granularity:
- Timestamp meaning (bar open/close, transaction, release, settlement):
- Trading/event calendar:
- Vintage/revision ID and policy; first-release versus later corrections:
- Availability rule and precision; date-only or ambiguous clocks are not proof of point-in-time availability:

## Revisions and transformations

- `revision_policy`: vintage history available and how retrieved:
- Correction policy and whether prior values are preserved:
- Preliminary/final/estimated/suppressed indicators:
- Corporate-action, roll, seasonal, inflation, currency, or benchmark adjustments:
- Native units and transformation formulas:
- Known methodology breaks and date ranges:

## Quality audit

- `acquisition_state` (`not_started`, `partial`, `complete`, `blocked`, `excluded`): bounded retrieval status, not data fitness.
- `qc_performed`: exact checks actually run and their code/version:
- Observed coverage start/end and count by period, keyed to the acquired snapshot:
- Missing intervals / duplicate keys / invalid values:
- Cross-source validation and discrepancies:
- Suspected survivorship, backfill, or stale-data risks:
- `qc_findings`: findings, exceptions, quarantines, and permitted artifact references:
- Separate provider assertions from observed results; a clean basic QC run is not proof of completeness or fitness:

## Research use

- Named estimand/use and hypothesis revision:
- `fitness` (`unknown`, `not_evaluated`, `fit`, `unfit`, `conditional`) for the named `fitness_use`, with rationale, evidence, scope, and required conditions:
- `schema_keys`: consequential fields and key/granularity contract.
- `time_semantics`: source clock meaning, timezone/calendar, precision, and availability rule.
- `missingness_biases`: known missingness, suppression, survivorship, backfill, and selection limitations.
- Point-in-time join logic:
- Rights, acquired coverage, QC, identifiers, clocks, and revisions sufficient for this specific use? Record each gate separately:
- Known limitations for the stated backtest/research use:
- Derived data/cache location and checksum if permitted:
- Follow-up / owner:

Acquisition completion is only a statement about a bounded retrieval inventory. It does not imply provider coverage was complete, QC passed, rights allow the intended use, or the data are fit for a research estimand. Keep fitness unknown or not evaluated until those separate checks are supported.

## Example: event and availability clocks

| Clock/field | Meaning | Synthetic example |
|---|---|---|
| `reference_time` | Period described by value | 2025-01 |
| `event_time` | When source event occurred | 2025-02-12 08:29:58 America/New_York |
| `publication_time` | First public release time | 2025-02-12 08:30:00 America/New_York |
| `receipt_time` | When collector received this vintage | 2025-02-12 13:30:02 UTC |
| `processing_time` | Feature became validated and usable | 2025-02-12 13:30:05 UTC |
| `decision_time` | Latest permitted feature cutoff | 2025-02-12 13:30:04 UTC |
| `revision_id` | Exact observed vintage | release-2025-02-12-v1 |

On this date, 08:30:00 in New York is 13:30:00 UTC. Receipt is two seconds after release, but this vintage is ineligible for the 13:30:04 UTC decision because the feature is not ready until 13:30:05 UTC.

For point-in-time use, the exact vintage is eligible only when its documented/publication and actual receipt clocks, plus required processing latency, establish feature-ready time no later than the decision cutoff. Do not collapse these six clocks (reference, event, publication, receipt, processing, decision) into a single timestamp. Record timezone and daylight-saving conversion explicitly. If a clock is unknown, retain that as an explicit limitation and block the dependent point-in-time gate.

## Example QC rule

For a daily OHLC series, assert unique `(instrument_id, session_date)` keys, `low <= min(open, close)`, `high >= max(open, close)`, positive prices where required, and valid exchange sessions. A failed condition should route to a quarantine/exception report with raw values preserved; do not silently drop the row. The precise rules depend on instrument conventions (negative futures prices are possible in some markets), so make checks market-aware.
