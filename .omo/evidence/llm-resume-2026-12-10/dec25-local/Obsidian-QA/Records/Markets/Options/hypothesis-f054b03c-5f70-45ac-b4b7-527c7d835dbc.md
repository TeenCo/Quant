---
schema_version: "1"
record_id: "hypothesis-f054b03c-5f70-45ac-b4b7-527c7d835dbc"
record_type: "hypothesis"
title: "Proposed incremental implied variance forecast test"
status: "draft"
created_at: "2026-12-04T00:00:00Z"
updated_at: "2026-12-04T00:00:00Z"
curator: "Task 13 remediation; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis of the linked vault note; no restricted source text or market data redistributed."
limitations: ["No historical coverage, permissions, experiment, outcome or trading edge has been established by this record."]
unknowns: []
relations: ["derived_from|concept-d54b1af5-eefe-4695-8fee-cae16cd82816@sha256:c8cb59e9964e3d83dbc21adf937e68302d151854bcf1d5ca0229c5cab41a1916", "uses|method-a109fe38-ccf8-45b7-ab60-1a774f08747f@sha256:a642454ef0e81ffe9e76e636963322278c55089c3349547c0f8ddffc3800c6e7"]
scope: "Forecast-only design; a strategy test is a separate extension."
research_stage: "proposed"
mechanism: "Option prices may convey forward variance information beyond past returns, mixed with risk premia, tail demand and market frictions."
prediction: "A prespecified implied variance measure improves held-out matched-horizon variance forecast loss over historical benchmarks."
universe: "One preselected underlying/index and the then-listed eligible strikes and expiries; retain expired and missing series in coverage accounting."
decision_rule_time: "Freeze each observation, publication, receipt and feature-ready cutoff before computing the forward outcome."
horizon: "Frozen matched horizon and variance units; 30 calendar days for the VIX comparison."
target_estimand: "Out-of-sample forecast loss differential with calibration and dependence-aware uncertainty."
baseline: "Rolling and EWMA variance and an unconditional benchmark."
falsifier: "No prespecified improvement on an adequately covered untouched sample, or improvement disappears with plausible quote delay and bid/ask treatment."
data_requirements: ["Timestamped permissioned implied inputs, contract/expiry and session history, and underlying returns including specified overnight and holiday treatment. Daily VIX OHLC supports only a limited forecast exercise."]
availability_constraints: "Confirm licenses and source timestamp semantics; use no later marks, revisions or realized outcomes at the forecast origin."
cost_capacity: "No strategy evaluated; define contracts, fills, funding, hedging, fees, margin, roll and capacity before any trading claim."
validation_design: "Chronological rolling or expanding origins, QLIKE where appropriate, overlap-aware inference, trial log and untouched or prospective evaluation."
stop_rules: ["Block on unknown clocks, rights or coverage; do not reinterpret leveraged short-tail exposure or forecast gains as alpha.","For any strategy extension, do not claim variance-specific performance until equity-beta attribution and explicit tail-risk stress reporting have been checked."]
revision_id: "sha256:89998122962e1cc3d0711479ab63782e465619d9906cfaa28cfa31c735086ee2"
---
# Proposed incremental implied variance forecast test

Original note (worked example, caveats and source leads): [[Markets/Options/Implied volatility, variance risk premium and VIX]]. Market workspace: [[Markets/Options/Options]]. Shared guides: [[Markets/Market microstructure]], [[Research/Research workflow]].
