---
schema_version: "1"
record_id: "hypothesis-208ff072-bab0-47b9-a639-99f66fbc44b8"
record_type: "hypothesis"
title: "Proposed futures roll proxy versus holdings-ledger diagnostic"
status: "draft"
created_at: "2026-10-30T00:00:00Z"
updated_at: "2026-10-30T00:00:00Z"
curator: "OmO wave 3 task 13; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original authored synthesis of the existing vault note; external sources linked only, without copied source text or provider observations. No permission for underlying historical market data is asserted."
scope: "Listed futures roll accounting and a proposed single-market measurement diagnostic; not an observed return premium."
limitations: ["No acquired dataset, implemented procedure, executed experiment, reviewed external source, or observed alpha is supplied.","Product-specific conventions, historical clocks, rights and executable costs require review before testing."]
unknowns: []
relations: ["derived_from|concept-40279962-4903-4caa-8a87-88cc3aaaafc1@sha256:fa360c027aa0f038505f291569909828dbeb343878b3673a9fd94674454245b2","uses|method-4249b998-6f4d-4f83-81b9-49d6c891486a@sha256:7ffae41f4c4afa7bffd9874507f1aee738e1740ec891be82ddfda7d49ea6581e"]
research_stage: "proposed"
mechanism: "A back-adjusted series encodes price continuity rather than actual timed contract holdings, fills and collateral. Exposure and execution differences can therefore produce accounting discrepancies; this is a measurement explanation, not a carry premium."
prediction: "In one preselected futures market and frozen out-of-sample window, at least one eligible completed roll episode will exhibit an absolute cumulative net proxy-versus-holdings-ledger P&L difference greater than a positive materiality tolerance frozen before holdout access."
universe: "One listed futures market and a dated historical contract universe including expired and discontinued contracts. Product, dates, roll episodes and minimum eligible coverage remain to be frozen before execution; the source arithmetic is illustrative, not sampled data."
decision_rule_time: "At the frozen timezone-specific cutoff and predeclared business-day roll trigger, use only then-known, received and feature-ready inputs; record daily weights and actual or modeled executable fills for both legs."
horizon: "Daily accounting aggregated over each complete roll episode in the frozen holdout; no forward return forecast."
target_estimand: "Absolute cumulative net P&L difference in a declared currency and exposure normalization between the declared back-adjusted proxy and actual-contract holdings ledger, with date/cost sensitivity."
baseline: "Equivalence within the frozen positive accounting/materiality tolerance under identical exposure and currency conventions; no trade is the implementation baseline."
falsifier: "With adequate frozen eligible coverage, all completed holdout roll episodes having absolute cumulative net proxy-minus-ledger differences at or below the frozen tolerance falsifies the prediction. Missing coverage, unavailable clocks or material unpriced costs is inconclusive, not falsification."
data_requirements: ["Permissioned raw contract bars and executable quotes/trades with sizes, both roll legs and fills, settlements, volume/open interest and adjustment methodology.","Historical exchange/root/contract identifiers and complete expired/discontinued-contract coverage audit; dated specifications, first notice, expiry, last trade, delivery, multiplier, tick, sessions, holidays and limits.","Exact dataset/variable revisions and rights/QC review; daily weights, timezone, rebalance time, full clocks and fee/spread/impact/margin/collateral/currency inputs."]
availability_constraints: "Keep reference/event, publication, receipt, processing/feature-ready and decision times distinct. Preserve timezone/DST and historical calendars/specifications; no revised schedule or volume crossover may become known retroactively. Quarantine missing historical availability and disclose survivorship and missing expired-contract history."
cost_capacity: "Model both-leg/calendar-spread bid/ask, fees, slippage, impact, latency, liquidity migration, margin/funding, collateral return and currency conversion at the stated size. Price limits, closed sessions, notice/delivery and last-trade constraints can block execution. No deployable capacity is claimed."
validation_design: "Freeze market, dates, roll rule/weights, proxy adjustment, narrow date band, observed-spread-quantile cost variants, positive tolerance, minimum eligible coverage and episode-level dependence/uncertainty treatment in an experiment specification. Develop chronologically then evaluate an untouched holdout; retain all variants and exposure history, handle multiplicity and seek independent reconciliation. No experiment specification or run is supplied here."
stop_rules: ["Do not execute before rights, acquired historical coverage, exact input revisions, QC and clock/cost review are established.","Stop or quarantine an episode for inconsistent identifiers, weights, clocks, missing legs, delivery risk or unreconciled cash/settlement; insufficient minimum coverage is inconclusive.","Freeze tolerance and variants before holdout; post-exposure changes require a new exposed specification.","A surviving measurement discrepancy supports further accounting investigation only, not observed alpha, a guaranteed carry premium or human approval."]
revision_id: "sha256:38f496ed9127a92918de3093f10ee95e5a9a3889fc2353a13ed6bf9332aac03f"
---
# Proposed futures roll proxy versus holdings-ledger diagnostic

## Proposed diagnostic, not a result

This lead extracts the falsifiable exercise in [[Futures roll execution and curve carry]]. The pinned concept and method define accounting and a planned audit; neither is empirical support. No data were acquired, no results inspected, and no evidence assessment, run or approval is created.

The prediction requires at least one completed eligible holdout episode above a positive tolerance. Its complement is that every eligible episode is within tolerance, conditional on adequate predeclared coverage. The tolerance, dates, episode definition and coverage threshold are deliberately unresolved design choices that must be frozen before any holdout exposure; this record is proposed, not a frozen experiment. Differences could reflect mismatched exposure or a broken ledger, so unit, currency, settlement and holdings reconciliation precede interpretation.

Retain contract timing, both-leg fills, daily weights and rebalance timestamp, historical expired-contract coverage and all costs through the predeclared date band and spread-quantile sensitivity. Curve slope must never be annualized into guaranteed carry. The original CME and CFTC leads remain source leads only, with their scoped grades and historical-data limitations, not new evidence for this prediction.
