---
schema_version: "1"
record_id: "method-1027ac7c-c7d2-407c-b456-d3e3b8ec1fac"
record_type: "method"
title: "Event variance surface construction and diagnostics"
status: "draft"
created_at: "2026-12-04T00:00:00Z"
updated_at: "2026-12-04T00:00:00Z"
curator: "Task 13 remediation; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis of the linked vault note; no restricted source text or market data redistributed."
limitations: ["No historical coverage, permissions, experiment, outcome or trading edge has been established by this record."]
unknowns: ["implementation_locator|not_applicable|This record describes event variance surface construction and diagnostics; no versioned executable implementation is supplied."]
relations: ["derived_from|concept-b68d6f87-06dd-4e49-a962-505ca0712cbb@sha256:6592ce81688df0ac12897f1dac44a26a02b98445b413e3bd8ab6b6cb46e7565a"]
scope: "One scheduled event per comparison; use a historical forward-moneyness grid across two eligible expiries, recording expired contracts and gaps."
objective: "Estimate event variance under alternative non-event term baselines and expose quote and model sensitivity."
inputs: ["Option ID, right/style/settlement, strike, expiry/last trade, bid/ask/size/trades, synchronized underlying and forward inputs, dividends/borrow/rates, open interest, sessions and corporate actions.", "Quote, publication, receipt and processing times, event announcement and calendar vintage, IV/version and delta/vega conventions. Confirm historical rights including raw chain retention."]
outputs: ["Event variance by baseline, raw input and exclusion lineage, surface-fit residuals and later calibration errors."]
assumptions: ["Additive variance is a model assumption; expiry and event membership must use actual clocks and settlement."]
steps: ["Freeze calendar vintage, scheduled-event definition, expiries and grid before outcomes; distinguish one-event and both-expiry cases.", "Apply predeclared stale/crossed filters; fit at least two non-event interpolation baselines using consistent annualization and quote sides.", "Compare later event-window moves in an untouched sample; report spreads and sensitivity to skew, jumps and discrete hedging."]
applicability: "A permissioned, synchronized historical chain with sufficient overlap and calendar lineage."
failure_modes: ["Revised event calendar, wide stale midpoints, cross-event interpolation, mixed American/European models or vega scales."]
validation_checks: ["Reproduce the simplified .00887 example; verify expiry membership, moneyness, clock ordering, quote availability and unmatched-leg exclusions."]
implementation_locator: "not_applicable"
revision_id: "sha256:d5cc1cb41c6c108de480e3e9528662329ea8f6a34bd7cd3ab17fdae8b553a09f"
---
# Event variance surface construction and diagnostics

Original note (worked example, caveats and source leads): [[Markets/Options/Volatility surface Greeks and event variance]]. Market workspace: [[Markets/Options/Options]]. Shared guides: [[Markets/Market microstructure]], [[Research/Research workflow]].
