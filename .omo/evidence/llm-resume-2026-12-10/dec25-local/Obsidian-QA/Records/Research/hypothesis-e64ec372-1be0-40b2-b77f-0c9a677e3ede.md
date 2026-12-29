---
schema_version: "1"
record_id: "hypothesis-e64ec372-1be0-40b2-b77f-0c9a677e3ede"
record_type: "hypothesis"
title: "Physical crude-flow delays and nearby calendar spreads"
status: "draft"
created_at: "2026-10-27T00:00:00Z"
updated_at: "2026-10-27T00:00:00Z"
curator: "project author via OmO"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Project-authored research design synthesized from the preserved vault note; no third-party observations, licensed rows or source text reproduced."
scope: "Unexecuted candidate for a preselected crude-oil tanker route into the Rotterdam/ARA delivery region and a physically aligned nearby crude calendar spread, conditional on contract-mapping feasibility."
limitations: ["No route, grade, contract, historical AIS license, vintage archive, quotes or empirical effect has been verified.","AIS receiver gaps, retrospective cargo inference, route substitution and anticipatory pricing can invalidate a congestion proxy even if a correlation is measured."]
unknowns: []
relations: []
research_stage: "proposed"
mechanism: "A genuine delay in physical crude-oil arrivals on a route supplying the delivery region could reduce near-term availability relative to later delivery, increasing a physically aligned nearby-minus-deferred calendar spread; inventories, alternate routes, substitutes and anticipated delays can absorb the shock."
prediction: "For a preselected route and eligible decision days when the point-in-time observed queue or voyage delay exceeds a seasonal threshold learned exclusively in training, a long nearby and short deferred matched crude position has positive mean five-business-day net P&L and positive incremental net P&L against the locked public-information baseline; no observed profitability or effect size is asserted."
universe: "One US Gulf-to-Rotterdam/ARA crude tanker route and one corresponding nearby/deferred crude futures contract pair selected before return inspection by grade, delivery location and window. The contract and route mapping must pass physical exposure review; if no credible pair exists, stop rather than use a broad benchmark as though it were matched."
decision_rule_time: "Candidate 16:00 UTC each eligible exchange business day, conditional on documented trading hours and viable quotes: classify only AIS messages and other records actually received and processed before the cutoff, then enter at the first executable quotes at or after 16:05 UTC. Skip if receipt history, contract eligibility or executable quote reconstruction is missing."
horizon: "Close both matched legs at the first executable quote at or after 16:00 UTC five exchange business days after entry, before either contract's last trading or delivery-risk cutoff; exclude any origin whose exit cannot be reconstructed."
target_estimand: "Mean per-unit paired net calendar-spread P&L across eligible signals and incremental per-unit net P&L against a risk-matched, same-cutoff public-information rule; predictive rather than causal effect of vessel delay."
baseline: "No trade plus a frozen same-exposure rule using previously released EIA inventories, known weather forecasts, public port notices, available futures curve and seasonality, with training-only parameter fitting and identical executable cost assumptions."
falsifier: "A selection- and serial-dependence-aware one-sided 95% upper confidence bound at or below zero for either the net return or incremental net value contradicts positive predictive value. A wide interval crossing zero is inconclusive; a comparable placebo response on unaffected routes or commodities challenges the physical mechanism."
data_requirements: ["Obtain separately licensed historical raw AIS messages, port calls and receiver coverage snapshots with voyage, ship/cargo-class and route histories; retain initial destination declarations and later corrections distinctly.","Obtain permissioned point-in-time inventories, public-release calendars, weather, port notices and futures curve vintages, contract/grade/delivery maps, executable bid/ask quotes, depth, fees and costs; no dataset, variable, method or transformation record revision is allocated or pinned here."]
availability_constraints: "Keep physical event time, AIS reception time, provider publication and ingestion/feature-ready time, official reference and public release times, futures quote time and decision time distinct, with source time zones and exchange/holiday calendars. Never substitute retrospectively inferred cargo/destination, a revised release, backfilled AIS or a reference date for information known at the cutoff. Missing timestamps or historical receiver coverage block PIT use."
cost_capacity: "Enter nearby at ask and deferred at bid, reverse at exit; subtract both legs' fees, crossing spreads, latency/slippage, impact and any financing or margin cost. Set position size from training-only risk estimates and cap participation using observed executable depth; absent depth or calibrated costs prevents a tradability claim. Stress delayed entry and doubled variable costs."
validation_design: "Freeze route/grade/product feasibility, event definition, seasonal threshold family, dates, vintages, horizon, baseline and costs before examining outcomes. Split chronologically 60% training, 20% validation and final 20% untouched confirmation; purge overlapping five-day outcomes and embargo shared voyage events. Preserve all searched route/threshold/horizon variants, account for multiplicity and cluster uncertainty by event/voyage or calendar block. Compare unaffected routes, placebo dates, official releases and pre-signal returns; evaluate against the same-cutoff baseline and report null results."
stop_rules: ["Stop before execution if data rights, archived receipt/coverage clocks, physical contract mapping, venue hours or executable bid/ask evidence cannot be established.","Stop positive-value progression on the specified falsifier or material placebo failure; a statistically unresolved effect remains inconclusive, never a validated edge.","Do not reopen a revealed holdout, discard unsuccessful trials or claim approval without separately recorded gate evidence and a human decision."]
revision_id: "sha256:38181b81d912fb939eb300a8b50dd2f3f276a8dda7148511c5ff53da07ba05ff"
---
# Physical crude-flow delays and nearby calendar spreads

This is an untested specification candidate derived from [[Alternative data case study - physical supply chain]]. The original note proposes a mechanism, possible observations and failure modes; it reports no measured effect. Route, grade and contract alignment, source rights and historical receipt clocks require independent feasibility checks before an experiment can be frozen.

An AIS queue is a proxy, not physical inventory. Document missing receivers, classification revisions, rerouting, changes in port operations and previously priced public expectations. Do not infer a shortage or profitable execution from AIS alone. No source review, data acquisition, backtest, result or approval is represented here.
