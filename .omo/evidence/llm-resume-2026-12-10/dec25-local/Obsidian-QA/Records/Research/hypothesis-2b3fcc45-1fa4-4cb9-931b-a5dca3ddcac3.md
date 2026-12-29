---
schema_version: "1"
record_id: "hypothesis-2b3fcc45-1fa4-4cb9-931b-a5dca3ddcac3"
record_type: "hypothesis"
revision_id: "sha256:5c27163fcc19dfb0f9ef0d0709f99cf96563e8d931848bad9a56222222e85f88"
title: "Option-implied variance forecasts of subsequent realized variance"
status: "draft"
created_at: "2026-10-28T00:00:00Z"
updated_at: "2026-10-28T00:00:00Z"
curator: "OmO migration task 10; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original authored synthesis of the existing vault exercise; linked sources only, with no market observations or third-party text reproduced."
scope: "Proposed comparison of one preselected option-implied variance forecast with simple variance benchmarks for one named underlying and fixed horizon; no observed effect or trade result."
limitations: ["The underlying, sample dates, exact implied-variance construction, matched realized-variance estimator, authorized revisions, clocks, power and executable strategy inputs are not established.","No data were acquired, forecasts or tests run, outcomes inspected, or profitability established."]
unknowns: []
relations: []
research_stage: "proposed"
mechanism: "Option-implied variance may contain information about subsequent physical realized variance and a variance-risk premium, but differences in risk-neutral and physical expectations, measurement, maturity matching, liquidity and information timing can explain associations; this mechanism is not evidence."
prediction: "For one underlying, fixed horizon and eligible point-in-time origins declared before evaluation, a single option-implied variance forecast will have lower mean squared error in variance units than each prespecified rolling historical-variance, EWMA and lagged/unconditional benchmark on identical chronological test origins. This is a proposed forecast comparison, not a claim of profitable options trading."
universe: "One liquid underlying and a fixed option-implied forecast source/construction, contract maturity and sample selected before test outcomes are viewed; exact identifiers and dates remain to be frozen."
decision_rule_time: "At each declared origin, use only option inputs published, received and feature-ready by a fixed cutoff; define market timezone/calendar and cutoff before acquisition. Historical reference dates alone do not prove availability."
horizon: "One fixed forecast horizon matched to a declared realized-variance interval, including explicit treatment of overnight returns, holidays, jumps and annualization; do not mix variance and volatility units."
target_estimand: "Paired difference in mean squared forecast error, option-implied variance minus each named benchmark variance, on the same eligible chronological origins and fixed target horizon; negative difference favors the option-implied forecast."
baseline: "Rolling historical variance, EWMA, and lagged realized variance or unconditional variance as appropriate, with parameters selected using training data only; compare identical origins and target units."
falsifier: "Under the frozen selection- and dependence-aware uncertainty procedure, a nonnegative option-implied-minus-benchmark loss difference against the designated primary benchmark fails the directional prediction; an interval spanning zero is inconclusive, not proof of equality. Missing clocks, mismatched horizons, inadequate eligible coverage or insufficient power make the test unevaluable rather than favorable."
data_requirements: ["Authorized option-implied inputs with exact source/version, construction, contract/maturity, units, timestamps, revision history and data rights.","Separate underlying observations sufficient to compute the fixed realized-variance target, with exact dataset/variable revisions, calendar, overnight/jump treatment and historical availability.","Training-only benchmark inputs, point-in-time source/publication/receipt/processing clocks, and coverage/QC records aligned to each forecast origin.","If a separate strategy study is later proposed: point-in-time contracts, executable bid/ask or modeled fills, fees, slippage/impact, hedging, rates/dividends/borrow, settlement, margin/funding, roll and capacity inputs."]
availability_constraints: "Keep reference/event time, source publication/update time, local receipt, processing/feature-ready, decision cutoff and target interval distinct. Admit features only when provably available by the origin cutoff; do not substitute revised/latest history for then-available information. If historical receipt or ready-time evidence is unavailable, block strict point-in-time claims."
cost_capacity: "Forecast-loss comparison is not a strategy return. Any strategy translation is a separate study requiring named contracts, executable entry/exit timestamps, bid/ask, fees, latency, impact, hedge frequency and instrument, residual Greeks, dividends/rates/borrow, exercise/settlement, margin/funding, rolls and participation/capacity; idealized midpoint or continuous hedging does not establish net tradability."
validation_design: "Freeze one primary forecast, target estimator, origin cutoff, horizon, eligible sample, benchmark definitions, chronology, loss, dependence-aware paired uncertainty, missing-data rules and complete trial family before test outcomes are inspected. Fit preprocessing and benchmark parameters on past data only; report per-origin losses, aggregate paired differences, calibration, uncertainty and declared secondary regime summaries. Overlapping targets require serial-dependence treatment. Preserve all variants and exposure history. No empirical analysis is supplied."
stop_rules: ["Stop at a documented data/rights audit if matched authorized inputs or their time/vintage semantics cannot be established; do not invent a proxy and label it a matched test.","Do not freeze or interpret a point-in-time forecast comparison without exact target, horizon, units, input revisions, clocks, QC, chronological split and adequate eligible origins.","A forecast improvement cannot be promoted to profitable trading; any strategy translation requires a distinct preregistered execution and risk study.","Keep null, failed and exposed trials; holdout exposure retires that block as confirmation and requires a later untouched period.","No run, evidence assessment, approval, acquisition or validated edge is created by this proposed record."]
---
# Option-implied variance forecast hypothesis

The preserved exercise [[Options volatility exercise]] distinguishes implied quantities, realized-variance forecasting and strategy tradability. This record extracts only the proposed forecast comparison; linked concepts and sources motivate design but do not support an empirical effect. No underlying, option series, realized-variance sample, estimate or test result was supplied in the exercise.

The prediction concerns variance-unit forecast loss on identical origins, not volatility-level correlation, a variance-risk-premium estimate by itself, causal information, or trading P&L. A nonnegative primary paired loss improvement under the frozen uncertainty method fails the directional prediction; inadequate provenance, coverage or power is inconclusive. Strategy profitability remains outside this hypothesis.

Related experiment: [[Records/Research/experiment_specification-786326d1-984f-41aa-92e8-71760def2947|proposed chronological forecast comparison]].
