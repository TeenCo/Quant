---
schema_version: "1"
record_id: "experiment_specification-31a1b549-098d-4649-bea0-a842ce85405e"
record_type: "experiment_specification"
title: "Chronological regime-stability forecast comparison"
status: "draft"
created_at: "2026-10-28T00:00:00Z"
updated_at: "2026-10-28T00:00:00Z"
curator: "project author via OmO"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original project-authored test design derived from the preserved exercise; contains no licensed observations or external results."
scope: "Proposed, unexecuted comparison of one candidate forecast with one simple baseline for one preselected liquid series and point-in-time-safe target."
limitations: ["Exact series, target, horizon, data and method revisions, dates, sample adequacy and calibrated costs remain unresolved.","No specification freeze, holdout inspection, acquisition, execution, measured result or approval is asserted."]
unknowns: []
relations: ["tests|hypothesis-6ff20b87-487c-4fe2-856c-8b1c77bd37df@sha256:32d8890ef648656d3736228cfa0cf3c5766908d94e2100210dee7e25189cea57"]
specification_state: "draft"
estimand_universe: "Paired candidate-minus-baseline forecast loss on eligible origins for one series and target, overall and within predeclared chronological windows and regimes; forecast loss is not portfolio utility."
baseline: "One simple naive benchmark fixed before final results are reviewed, using only information eligible at each origin and the same forecast target, horizon, and scoring timestamps as the candidate."
chronological_splits: "After rights and feasibility review, pre-register calendar boundaries and origin eligibility: earliest 60% of eligible chronology for training, next 20% for design validation, final 20% for one untouched confirmation. Purge overlapping outcome labels across boundaries and embargo at least the target horizon where appropriate. Determine adequate independent blocks without examining final-window outcomes; if inadequate, do not freeze."
dependence_controls: "Choose inference for serial dependence and overlapping horizons before final evaluation, such as a justified HAC estimator or block bootstrap with block length and effective-block adequacy fixed from training/design information. Do not treat forecast origins as iid; report sensitivity and uncertainty."
selection_controls: "Define the complete search family across targets, horizons, candidate models, feature sets, training windows, regimes, and scoring rules; log every tried variant and prior result exposure. Restrict fitting and selection to training/design-validation data, account for multiplicity and selection, and treat any accessed final confirmation outcomes as exposed/exploratory."
exposure_history: ["The preserved educational exercise contains design questions but no reported model outcomes; external prior exposure history is unknown and must be inventoried before freezing.","No data, forecast origins, final-window summaries, trial execution or tuning occurred for this migration."]
holdout_policy: "Do not inspect final-window targets or performance summaries until series, target, horizon, model, baseline, feature availability, split dates, scoring, regime definitions, uncertainty method, search family and falsifier are frozen. Log authorized access; if exposed, retire that holdout for confirmation and reserve a new later untouched period."
parameters: "Freeze instrument/series, target construction, forecast horizon, rolling training window, refit cadence, candidate and baseline parameters, feature transformations, origin cutoff, eligible calendar, regime labeling rule and scoring implementation before final-window access. Fit scales and thresholds on training only; record forecast, origin, data vintage, fit window and realization for each eligible origin. Exact values are intentionally unresolved pending metadata and rights review."
costs: "For forecast-loss comparison, specify the selected loss and do not subtract trading costs or call the result economic value. If a separate trading translation is later proposed, use executable prices and separately account for bid/ask, fees, slippage, latency, impact, funding/margin and capacity; calibrate on training only and stress delayed execution and doubled variable costs. Missing quote/depth or cost evidence blocks net-utility claims."
uncertainty_method: "Pre-register a one-sided 95% confidence bound for candidate-minus-baseline loss using the selected serial-dependence and overlap method, with adequacy and block choices set without final outcomes. Report per-window estimates, intervals, calibration and effective sample/block counts; apply selection-aware inference to the full search family. Inadequate power or dependence support is inconclusive."
falsifier_equivalence: "The hypothesis's pre-specified lower confidence bound at or above zero contradicts improvement; an interval spanning zero is inconclusive. Define any economically meaningful equivalence margin and power requirement before outcomes, justified in target units; absent that justification do not claim equivalence. A gain isolated to one predeclared regime/episode fails stability, while calibration deterioration or competitive baseline performance must be reported."
decision_gates: ["Data gate: establish rights, exact input revisions, target lineage, vintage/release/receipt/processing clocks, coverage, missingness, QC and point-in-time eligibility.","Signal gate: verify rolling-origin construction, equal information sets, baseline and candidate fitting, calibration, and pre-arrival/negative-control checks.","Robustness gate: report all chronological windows and predeclared regimes, dependence-aware uncertainty, full search/exposure history, alternative economically equivalent loss and baseline, and untouched confirmation; preserve nulls and contradictions.","Economic gate: forecast loss alone cannot pass a trading-value gate; any separate decision rule requires executable data, realistic net costs, capacity, robustness and independent review."]
stopping_monitoring: "Keep this specification draft until the unresolved series, target, horizon, exact input/method revisions, calendar splits, dependence method, search family, costs if applicable, and exposure history are resolved and frozen in a new revision. Stop on rights or point-in-time failure, inadequate sample/dependence, invalid calibration, or holdout contamination; classify failed runs as not evaluated, preserve all trials and nulls, and require prospective monitoring and human review before any later implementation or approval."
revision_id: "sha256:4c995c027493e04068e2b2d83f127717a9ceffd5489d09136db731ab42286b7b"
---
# Chronological regime-stability forecast comparison

This draft tests the exact pinned hypothesis revision above and translates [[Regime-stability and forecast comparison exercise]] into a candidate protocol. It is not frozen or executed. The exercise's prompts are not evidence of forecast performance.

Before any final outcome review, specify the target and units, instrument/series, forecast horizon, rolling-origin fit window and cadence, candidate model, naive baseline, eligible vintages and cutoffs, loss, regime rule, split dates, overlap treatment, dependence-aware uncertainty, full search family and prior result exposure. Keep final confirmation untouched. A null or mixed result is valid; a failed run is not refutation.

Forecast loss and economic utility are separate. No trading interpretation is permitted without a distinct action rule, executable prices, complete costs and capacity assumptions, and a separately evaluated net-utility design.
