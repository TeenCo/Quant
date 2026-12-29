---
schema_version: "1"
record_id: "hypothesis-f7d591e0-adbc-4f62-ba5a-8d509880e48f"
record_type: "hypothesis"
title: "Proposed bond price attribution diagnostic"
status: "draft"
created_at: "2026-12-04T00:00:00Z"
updated_at: "2026-12-04T00:00:00Z"
curator: "Task 13 remediation; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis of the linked vault note; no restricted source text or market data redistributed."
limitations: ["No historical coverage, permissions, experiment, outcome or trading edge has been established by this record."]
unknowns: []
relations: ["derived_from|concept-e73a96f8-c2cb-4477-833a-553c0f702d35@sha256:9ed8b46389a98b2f47b35c5675760257e1ef73410d131d0c9410672dc23d98a1", "uses|method-8efe65a8-17e5-4f8a-b002-4206a7e245c5@sha256:f9321b4fda0cd010cd25cc978892a8283e146b300bce0291ee0af8c8a1e39660"]
scope: "A proposed reconciliation test of price variation; no alpha or executed portfolio claim."
research_stage: "proposed"
mechanism: "Disclosed cashflows and ex-ante curve sensitivities should explain part of bond price changes when curve and credit spread exposures are separated."
prediction: "Key-rate and spread decomposition improves fixed-window reconciliation versus parallel duration alone in a preselected liquid universe."
universe: "Prespecified liquid cash bonds with dated membership and identifiers; log stale/missing quotes, exits, call events and default/recovery rather than picking current survivors."
decision_rule_time: "Choose a fixed origin and settlement/session conventions. Exposure inputs must be effective, published, received and processed at origin; retain TRACE execution separately from dissemination."
horizon: "Predeclared fixed windows, consistently measured on the selected clean/dirty price and accrual basis."
target_estimand: "Residual price-change distribution and improvement over parallel duration on comparable windows and mark types."
baseline: "Parallel modified duration with consistent yield units; report evaluated and trade-based outcomes separately."
falsifier: "No prespecified residual improvement on adequate held-out coverage or reconciliation fails with timestamped trades and stale-mark controls."
data_requirements: ["Dated bond terms, permissioned quote and TRACE history with flags, curve construction inputs and vintages, spreads, rating effective times, optionality and credit events."]
availability_constraints: "Do not confuse execution with publication or broker access; block where permissions, vintage data or mark clocks are unknown."
cost_capacity: "A diagnostic only; marks do not imply fills. A trading extension needs executable sides/size, liquidity, tax and cost/capacity tests."
validation_design: "Freeze universe, stale exclusion, outcome windows and curve and spread conventions; compare mark types and report held-out residuals, uncertainty and coverage."
stop_rules: ["Stop if rights, point-in-time data or adequate coverage cannot be demonstrated; retain adverse results."]
revision_id: "sha256:b343d639b3a797a17be50bd1401ca06807aefd36bb3a8a384c894b6338695130"
---
# Proposed bond price attribution diagnostic

Original note (worked example, caveats and source leads): [[Markets/Fixed Income/Bond duration curve and credit decomposition]]. Market workspace: [[Markets/Fixed Income/Fixed Income]]. Shared guides: [[Markets/Market microstructure]], [[Research/Research workflow]].
