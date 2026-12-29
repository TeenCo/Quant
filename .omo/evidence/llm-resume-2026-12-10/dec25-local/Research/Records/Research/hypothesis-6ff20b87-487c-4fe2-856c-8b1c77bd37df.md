---
schema_version: "1"
record_id: "hypothesis-6ff20b87-487c-4fe2-856c-8b1c77bd37df"
record_type: "hypothesis"
title: "Candidate forecast improvement stable across chronological regimes"
status: "draft"
created_at: "2026-10-28T00:00:00Z"
updated_at: "2026-10-28T00:00:00Z"
curator: "project author via OmO"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original research design synthesized from the preserved project exercise; no external text or market observations reproduced."
scope: "Unexecuted, target-agnostic proposal to compare one preselected forecasting candidate with a simple baseline on one liquid series; final instrument, target and horizon must be selected and frozen before outcome inspection."
limitations: ["No data, point-in-time fitness, model result, calibrated economic effect, executable strategy or approval is established.","An improvement in forecast loss does not imply profitable or causal trading value."]
unknowns: []
relations: []
research_stage: "proposed"
mechanism: "A candidate may extract stable predictive information beyond a simple baseline, but apparent gains may instead reflect regime concentration, leakage, selection, target construction or chance."
prediction: "On a single predeclared target and series, the candidate will have lower mean out-of-sample forecast loss than the locked simple baseline across chronological test windows, with no single predeclared volatility regime or calendar episode accounting for the entire average improvement. No magnitude or profitable edge is asserted."
universe: "One liquid instrument/series selected before final-window access, with point-in-time-safe identifiers and a target appropriate to its documented frequency; no universe expansion after evaluation."
decision_rule_time: "Each rolling forecast origin uses only observations and data vintages demonstrably received and feature-ready before that origin's declared cutoff; the cutoff, timezone, release clocks and forecast issue time are frozen in the experiment specification."
horizon: "One forecast horizon chosen before outcome inspection and held fixed across baseline and candidate; exact horizon and overlapping-label treatment remain to be specified."
target_estimand: "Mean paired difference in preselected forecast loss, candidate minus baseline, over eligible chronological out-of-sample origins, overall and within predeclared regimes; negative difference favors the candidate. Forecast loss is distinct from portfolio utility."
baseline: "One simple naive benchmark chosen before reviewing final results and receiving the same eligible information at each origin. If a trading action is later proposed, assess net decision utility separately against no trade and a matched public-information rule."
falsifier: "A dependence- and selection-aware one-sided 95% lower confidence bound for the candidate-minus-baseline loss difference at or above zero contradicts the predicted loss improvement. A confidence interval crossing zero is inconclusive, not proof of equivalence or a refutation. If improvement appears only in one predeclared episode/regime, the stability prediction fails even if pooled loss is lower."
data_requirements: ["Point-in-time-safe target inputs, candidate and baseline features, forecast origins, realized outcomes, data-vintage identifiers and model-fit windows; record coverage, units, missingness, source revisions and QC.","Historical volatility/regime labels must be defined using information available at each origin or explicitly analyzed as retrospective description only; no full-sample label may enter a real-time decision.","Rights and permitted retention/use of all inputs must be established before acquisition or testing; no dataset or variable revision is allocated here."]
availability_constraints: "Keep reference/event time, source publication/release time, actual receipt time, feature-ready processing time and decision cutoff distinct. Use archived vintages where required; revised-only or uncertain-availability values are excluded from strict historical forecasts, not presumed available at their reference date."
cost_capacity: "Forecast-loss evaluation has no trading cost deduction and cannot be described as net economic value. Any translated trading rule must separately specify executable bid/ask, fees, slippage, latency, impact, funding/margin, capacity and missing-depth treatment; unknown costs block an economic-value claim."
validation_design: "Use rolling-origin evaluation with training, design-validation and final chronological confirmation windows frozen before final outcomes are accessed. Fit preprocessing, thresholds, feature selection and model parameters on training only; keep the candidate and baseline information sets comparable. Predefine regime labels and per-window summaries, record every target/model/horizon/window/loss variant and prior result exposure, and use uncertainty appropriate to serial dependence and overlapping horizons. Reserve the final window from tuning; if exposed, classify it as exploratory and obtain a new untouched period for confirmation."
stop_rules: ["Stop before evaluation if rights, point-in-time availability, target construction or required vintages cannot be established.","Mark results inconclusive if dependence blocks, sample size, calibration or uncertainty are inadequate; do not interpret a failed run as scientific refutation.","Preserve null, contradictory and failed outcomes and the complete search/exposure history; no holdout-driven retuning or validated-edge status without separate evidence and human approval."]
revision_id: "sha256:32d8890ef648656d3736228cfa0cf3c5766908d94e2100210dee7e25189cea57"
---
# Candidate forecast improvement stable across chronological regimes

This is a proposed model-inference research lead based on [[Regime-stability and forecast comparison exercise]]. It is not an empirical finding, and it does not assert a profitable strategy. The exercise's questions motivate the prediction but provide no observed results or claim-specific support.

The test is meaningful only after the series, target, horizon, baseline, candidate, regime definitions, eligible vintages, split dates and loss are specified without access to the final evaluation outcomes. Report per-window performance, calibration, uncertainty, nulls and contrary episodes. Forecast accuracy and trading utility remain separate estimands.
