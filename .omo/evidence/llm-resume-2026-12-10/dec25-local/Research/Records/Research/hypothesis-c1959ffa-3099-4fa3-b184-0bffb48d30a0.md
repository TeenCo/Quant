---
schema_version: "1"
record_id: "hypothesis-c1959ffa-3099-4fa3-b184-0bffb48d30a0"
record_type: "hypothesis"
title: "Hydro supply forecast shortfalls and exposed power-hub spreads"
status: "draft"
created_at: "2026-10-27T00:00:00Z"
updated_at: "2026-10-27T00:00:00Z"
curator: "project author via OmO"
origin: "model_inference"
access: "shareable"
rights_basis: "Original project-authored research design synthesized from the preserved vault note; no external text or market data reproduced."
scope: "Unexecuted proposal specializing the source note hydroelectric-weather example to a single preselected connected hub pair; predictive decision value only."
limitations: ["No acquired data, empirical evidence, executable strategy result or causal identification.","Hub pair, data permissions, sample adequacy, cost calibration and exact input revisions are unresolved; execution gate is closed."]
unknowns: []
relations: ["uses|method-d9ede102-5a6b-427a-9b6a-86dec0a99bab@sha256:d6d48dbdf7cc0c0f01f5453ea44cab7a3beef5edc0500f7399977d514d6c4197"]
research_stage: "proposed"
mechanism: "A newly available forecast hydro-supply shortfall in a constrained basin could raise marginal replacement costs more at its exposed power hub than at a connected low-hydro comparison hub when import capacity is tight; substitution and anticipation may eliminate the differential."
prediction: "For eligible days with a negative seven-day hydro-generation forecast revision of at least one training-window standard deviation and forecast available import capacity in its training-window bottom quartile, buying the exposed-hub next-day baseload contract and selling the matched comparison-hub contract should deliver mean net return greater than zero and incremental net value above the locked public-information baseline. No effect size is asserted."
universe: "One connected pair of power hubs, designated E and C, selected before return inspection from basin hydro dependence and interconnector topology; E must have greater hydro exposure than C. Exact hubs and matching next-day baseload products, units, delivery calendars and historical contract identifiers must be frozen after metadata feasibility review; no outcome-based pair replacement."
decision_rule_time: "At 12:00 UTC on each eligible business day, use only versions publicly released, received and feature-ready strictly before the cutoff; first executable paired quote at or after 12:05 UTC is entry. Skip if either contract cannot be entered before its documented gate closure or quotes/eligibility cannot be reconstructed."
horizon: "Entry to the same day 16:00 UTC paired executable exit for matched next-day delivery contracts; skip when closure prevents exit. One position per day, no overnight carry; serial dependence remains possible."
target_estimand: "Predictive mean paired net P&L per equal-MWh position on eligible origins, normalized by fixed ex-ante capital, and incremental net P&L versus a public-information rule on those origins; not a causal weather or hydro effect."
baseline: "No trade and a locked same-exposure rule using lagged hub spreads, calendar seasonality, public load/fuel forecasts and public hydro reports available at the same cutoff, without the candidate forecast-revision feature. Fit and risk-match baseline using training data only."
falsifier: "A dependence-aware one-sided 95% upper confidence bound at or below zero for either net paired return or incremental value over the public-information baseline contradicts the stated positive-value prediction. An interval crossing zero is inconclusive, not confirmation or automatic refutation; absent exposure ordering in placebo checks weakens the mechanism interpretation."
data_requirements: ["Require authorized versioned basin hydro forecasts and public hydro reports; historical topology, outages and forecast available interconnector capacity; hub load/fuel forecasts; paired executable bid/ask quotes, gate closures, fees and historical contract maps. Preserve units, missingness, revisions, coverage and QC. No exact dataset/variable/transformation revisions exist in this allocation; acquire no data and freeze no experiment until those contracts and rights for storage, analysis and artifact destinations are reviewed and pinned."]
availability_constraints: "Keep forecast reference/delivery period, weather/event time, publication time, actual receipt time, feature-ready processing time and decision time separately in UTC with source timezone and delivery/DST calendars. Use archived forecast revisions, never final observed generation or ex-post capacity. Both old and new forecast versions must be eligible at their respective cutoffs. Unknown release/receipt/processing precision or revised-only history excludes the origin, never implies immediate availability."
cost_capacity: "Equal-MWh paired positions, fixed training-only risk sizing, executable asks for buys and bids for sells at both legs; subtract fees, slippage, latency and impact plus any applicable funding/margin cost. No borrow assumed for the specified contracts, subject to venue verification. Cap each leg at 1% of documented executable displayed depth; absent depth, quote, venue access or calibrated cost evidence blocks execution. Stress delay and doubled estimated variable costs; a spread response alone cannot pass the net-value gate."
validation_design: "Before any outcome inspection, freeze exact hubs/products, data and method revisions, sample dates, thresholds, cost model and experiment specification. Use earliest 60% of eligible chronological history for training, next 20% for design validation and final 20% once for untouched confirmation; purge shared delivery labels at boundaries and cluster uncertainty by delivery week with adequacy checked before freezing. Fit all scales, quantiles and baseline parameters inside training only. Record every pair/feature/threshold/horizon/cost variant and prior exposure, adjust for the complete search family, and classify an exposed holdout as exploratory. Test calendar/fuel/load controls, pre-arrival returns and low-exposure or unconstrained-capacity placebo conditions. Require independent-vintage/source replication and prospective shadow evaluation before any implementation review."
stop_rules: ["Stop before testing if rights, point-in-time reconstruction, historical product mapping or executable paired quotes fail. Mark inconclusive if eligible sample/dependence blocks cannot support the frozen uncertainty design. Stop the positive-value claim under its falsifier; preserve null/contrary outcomes and all trials. No holdout-driven retuning or validated-edge status without separate evidence and human approval."]
revision_id: "sha256:44d44cd41d17f77529dc558b5905f6b3f1a5bac2265301c75fa8c06808c0df7e"
---
# Hydro supply forecast shortfalls and exposed power-hub spreads

## Origin and status

This is a model-inference proposal prompted by the hydroelectric-weather example in [[Economics-to-market hypotheses]]. [[method-d9ede102-5a6b-427a-9b6a-86dec0a99bab]] supplies the exact pinned design procedure, not supporting evidence. The original note supplies an idea, not an empirical finding. No source review, data acquisition, backtest or experiment has occurred.

## Measurement and feasibility gate

A rainfall average is not a basin-level generation forecast. Define the feature as the change between the latest eligible seven-day generation forecast and the preceding decision-day eligible vintage for the same future delivery window; align changing forecast horizons and use training-only dispersion. A more negative revision is a larger predicted shortfall. The capacity condition must also be forecast and usable at the cutoff, not realized congestion. Establish the exact window alignment and missing-vintage exclusion in a transformation record before execution.

The fixed clock and holding window are candidate design choices, not claims about any venue schedule. Feasibility review must establish that both hub products can be quoted and traded in that window; otherwise stop this design and record any replacement as a new proposal revision before return inspection. The unresolved named hubs and data rights deliberately prevent this proposal from being treated as a frozen specification.

## Competing explanations and interpretation

Fuel substitution, storage, load forecasts, plant outages, common weather, changing risk premia, simultaneous news and earlier public hydro reports may explain or anticipate the spread. Ex-ante network exposure, placebo hubs/conditions and pre-arrival checks can challenge this story but cannot by themselves establish exogenous treatment or causality. Do not choose regime thresholds after seeing outcomes.

Rights for this original design prose do not confer rights to any proposed input data. Unknown input rights, availability, coverage or QC keep the data gate closed. No supporting claim, evidence assessment, run result or approval is implied.
