---
schema_version: "1"
record_id: "hypothesis-a343d76f-3563-4a77-aa37-824dac0a3ed1"
record_type: "hypothesis"
revision_id: "sha256:4d6c553fde2165c58cf7e926f94d07cefa36044393e9e93b3318447cdc5f13e4"
title: "CPI surprises and five-minute front-end yield changes"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "Research vault curator"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original proposed research design; no third-party text or data reproduced."
scope: "Proposed event-study hypothesis for scheduled CPI releases and a prespecified short-maturity US front-end yield response; no observed return or validated effect."
limitations: ["The mechanism and directional prediction are unverified; this record reports no acquired dataset, measured result, or empirical estimate.", "Official FRED API behavior is documented separately from the proposed CPI-to-rate effect.", "Event-window association is not automatically causal and does not establish executable profitability."]
unknowns: []
relations: []
research_stage: "proposed"
mechanism: "An upside CPI surprise relative to a timestamped pre-release consensus may revise expected near-term policy rates; repricing of that expected policy path may raise a short-maturity front-end yield. CPI is an imperfect proxy, and simultaneous information or risk-premium changes can produce the same observed movement."
prediction: "Across the prespecified sample of 100 scheduled releases, larger positive first-print-minus-consensus surprises predict larger positive five-minute changes in the selected short-maturity yield, with a positive prespecified slope and uncertainty interval excluding zero. This is a proposal, not an established effect."
universe: "US scheduled CPI release events and one explicitly selected, liquid short-maturity OIS or Treasury futures contract with a documented yield conversion; define event inclusion, contract roll, historical identifiers, and market calendar before outcome inspection."
decision_rule_time: "The hypothetical feature cutoff is immediately before the scheduled CPI release. Consensus must be timestamped and available before that cutoff; first-print data enter only after official publication, receipt, and processing. The event-study outcome window starts at the scheduled release and ends exactly five minutes later in the contract's market timezone."
horizon: "Fixed five-minute post-release yield change, measured in basis points from the last valid pre-release observation to the prespecified five-minute endpoint; each release is one event and overlapping releases are flagged or excluded under the prespecified rule."
target_estimand: "Predictive event-study slope of the five-minute front-end yield change on the CPI first-print surprise, over the eligible scheduled-release population, conditional on the declared exclusions and control set; this is not a causal estimand or portfolio return."
baseline: "Zero surprise-response slope and the unconditional mean five-minute yield change; report the matched point-in-time reconstruction as primary and latest-vintage reconstruction only as a look-ahead diagnostic."
falsifier: "The directional implication is falsified if the prespecified slope is nonpositive under the prespecified uncertainty interval, or if the apparent positive association disappears after excluding observations with revisions or stale consensus. Report both conditions and interval construction without post hoc changes."
data_requirements: ["100 scheduled CPI release records with reference month, official scheduled and actual publication timestamps, first-published value, subsequent revision vintages, and source provenance.", "Pre-release consensus snapshots with value, constituent coverage, capture timestamp, and an objective staleness rule.", "One-minute observations for the selected front-end contract with timestamp, price, contract identifier, roll mapping, market calendar, and documented yield conversion sufficient to derive the fixed five-minute yield change.", "Rights and retention terms permitting the intended historical event study; independent QC for missing, duplicated, stale, and out-of-session observations."]
availability_constraints: "Enforce six separate clocks for every event and feature: reference period; official publication time; local receipt time; processing/feature-ready time; decision cutoff; and market event/execution time. Timestamp, timezone, source, and evidence basis must be recorded separately. The consensus snapshot must be received and usable before release; the first print only after publication and receipt; revised values are never substituted for the historical first print at the original decision. If historic receipt or ready time is unavailable, that event is not eligible for a strict point-in-time claim."
cost_capacity: "This is an event-study yield estimand, not a trading strategy or return claim. If later translated to a trade, separately prespecify bid-ask spread, fees, slippage and market impact, latency, position limits, contract liquidity, roll effects, and capacity; no positive net utility is presumed."
validation_design: "Freeze event eligibility, instrument, yield conversion, time zones, five-minute window, consensus staleness rule, revision handling, exclusions, and uncertainty method before examining outcomes. Reconstruct first prints and pre-release consensus for 100 scheduled releases; estimate the signed-surprise slope with uncertainty appropriate to event dependence and inspect point-in-time versus latest-vintage reconstruction. Flag or exclude overlapping releases and disclose simultaneous-news, liquidity, anticipation, leakage, and risk-premium confounders. Treat latest-vintage results as a look-ahead comparison, not the primary test. No dataset has yet been acquired or analyzed."
stop_rules: ["Stop or mark not evaluable if release, consensus, market, or six-clock provenance is missing or cannot be independently reconstructed.", "Stop confirmatory interpretation if consensus coverage or staleness fails its frozen rule, if release timestamps cannot be aligned to the market clock, or if contract identity/yield conversion is ambiguous.", "Falsify the directional implication under the stated nonpositive-slope or revision/stale-consensus condition; retain the result and do not retune the window or sample.", "Downgrade to descriptive association if simultaneous news, anticipation, leakage, liquidity, or risk-premium confounding cannot be adequately assessed.", "Do not promote beyond proposed without completed, selection-aware validation, independent evidence, and the applicable human review gates."]
---
# CPI surprises and five-minute front-end yield changes

## Mechanism and prediction

The proposed chain is an inflation-information shock, measured as the scheduled CPI first print less a pre-release timestamped consensus, followed by a possible revision in expected near-term policy rates and repricing of a named short-maturity front-end instrument. The hypothesis predicts a positive signed-surprise slope for the fixed five-minute yield change. The mechanism motivates the prediction but does not serve as evidence for it.

## Measurement and timing

Preserve reference month, scheduled/actual official publication time, first print, revision vintage, consensus value and capture time, contract identity, and the six distinct clocks: reference period; publication; local receipt; processing/feature-ready; decision cutoff; and market event/execution. Use only consensus known before release and the first print after it became available. Keep revisions separate. A latest-vintage historical series can leak information and is only a comparison diagnostic.

## Falsification and confounders

The proposed falsifier is a nonpositive prespecified signed-surprise slope under the frozen uncertainty interval, or disappearance of the apparent positive relation after excluding revisions or stale consensus. Anticipation, leakage, simultaneous releases/news, consensus coverage and staleness, market hours, liquidity, contract rolls, and risk-premium repricing can confound interpretation. An event association is not automatically causal.

## Evidence status

The source note grades official FRED API behavior 1/10 based on official documentation accessed 2026-10-18, narrowly supporting existence of observation retrieval and series vintage-date endpoints. That is distinct from the CPI-to-rate transmission, which remains grade 4/10 as an unverified, context-specific hypothesis. No empirical source or observed return is claimed; research stage remains proposed.

Original overview: [[Economics/Macro mechanism to market data and vintages]]
