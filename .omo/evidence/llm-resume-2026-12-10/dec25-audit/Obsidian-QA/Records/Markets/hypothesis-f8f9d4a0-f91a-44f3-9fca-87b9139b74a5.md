---
schema_version: "1"
record_id: "hypothesis-f8f9d4a0-f91a-44f3-9fca-87b9139b74a5"
record_type: "hypothesis"
title: "Proposed impact curve holdout comparison"
status: "draft"
created_at: "2026-12-10T00:00:00Z"
updated_at: "2026-12-10T00:00:00Z"
curator: "Markets migration; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original vault synthesis only; no permission for underlying records, retention or redistribution is implied."
scope: "Shared market reference; no market data acquired or empirical test performed."
limitations: ["Source links are research leads, not newly reviewed evidence."]
unknowns: []
relations: ["derived_from|concept-3247a960-19a3-47b3-abe5-34c2fdf3e512@sha256:64fe6f280e085ebea200f1704a21363d70028364cab55099a778954ae91790d0","uses|method-d64beaec-5878-442e-bfd1-0e74d3a0022e@sha256:90d6ef577067789a3a20d1aab1c31a5c2864f84d4506e8371756c3a47f39550d"]
research_stage: "proposed"
mechanism: "Select a decision benchmark and terminal mark before execution; benchmarks, sides, fees and horizons matter. Spread, latency, market movement, impact, queue losses and financing differ across auctions, OTC, fragmented and crypto markets."
prediction: "A prespecified nonlinear participation curve lowers chronological holdout shortfall error relative to a linear curve at matched size and market state."
universe: "One preselected venue, instrument class and order policy; keep partial, unfilled and rejected orders, unavailable periods and historical exits in coverage."
decision_rule_time: "Decision reference before order send; only received and feature-ready quotes are eligible. Align arrival, fills and terminal marks; outcome marks cannot set the benchmark."
horizon: "Frozen execution and terminal-mark horizon"
target_estimand: "Difference in held-out signed shortfall prediction loss by participation/state, with uncertainty"
baseline: "Linear participation specification and a state-bucket baseline"
falsifier: "No meaningful loss improvement under the frozen rule; poor high-size coverage is inconclusive."
data_requirements: ["Permissioned historical order/fill/quote and benchmark clocks; historical rules, costs and multipliers."]
availability_constraints: "Only then-known versions available by the stated cutoff are eligible; unknown availability or rights block use."
cost_capacity: "Report cost ranges and break-even sizes; never extrapolate from small-size support. Include funding, borrow, margin and roll where applicable."
validation_design: "Freeze universe, horizon, coverage threshold, meaningful effect and dependence-aware uncertainty before a chronological untouched holdout. Log variants and exposures; retain nulls and seek later replication."
stop_rules: ["Stop if permission, coverage, chronology or required inputs cannot be shown. No positive edge or approval is implied."]
revision_id: "sha256:655d6ceb15056a3048c18d56cd8cfff34f34cd661f1284743122919374f4f7a1"
---
# Proposed impact curve holdout comparison

Unexecuted research lead from [[Markets/Execution costs and market impact]]. The concept and written method pins are design dependencies, not empirical evidence. No sample or effect has been observed.
