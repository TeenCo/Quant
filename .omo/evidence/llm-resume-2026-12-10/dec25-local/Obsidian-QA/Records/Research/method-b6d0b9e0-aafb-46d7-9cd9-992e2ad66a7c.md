---
schema_version: "1"
record_id: "method-b6d0b9e0-aafb-46d7-9cd9-992e2ad66a7c"
record_type: "method"
revision_id: "sha256:6ee7e27fe17578894ef8e8b4e396fd0550920f8ecb52fcb438df247b1b3c2e82"
title: "Historical-universe reconstruction and delisting return audit"
status: "draft"
created_at: "2026-10-27T00:00:00Z"
updated_at: "2026-10-27T00:00:00Z"
curator: "LLM research library migration task 10"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Workspace-authored procedure synthesized from the linked overview; no external text or provider observations are reproduced."
scope: "Unexecuted comparison of current constituents, point-in-time membership with terminal outcomes, and conservative unknown-delisting bounds under one frozen portfolio rule."
limitations: ["No dataset, implementation, executed audit, coverage measurement or return result is supplied.","Membership vintages, identifier history, availability clocks and terminal consideration must be obtained and audited before execution.","Survivorship sensitivity alone cannot establish a tradable edge or explain every possible backtest bias."]
unknowns: ["implementation_locator|not_applicable|No implementation is registered; this is an unexecuted method specification."]
relations: ["uses|concept-fd2b1c8f-d62c-4f95-999e-5768581eb48c@sha256:09d1c76f10576773107872d6c86b9affafad06c5d1716a451eda8e228c7a7968"]
objective: "Estimate the change in a frozen portfolio rule's excess return and risk when current-survivor selection is replaced by point-in-time historical eligibility and complete or bounded terminal holding outcomes."
inputs: ["Frozen universe scope, rebalance schedule, cutoff clock, portfolio and benchmark rules, horizon, costs, risk metrics and chronological evaluation design.","Versioned effective-dated membership, listing lifecycle, issuer/security/share-class mappings, IPOs and trailing price/liquidity observations with availability clocks.","Regular holding returns, corporate-action adjustments, delisting returns or terminal consideration, payment timing and documented missingness.","Predeclared conservative bounds for unresolved terminal outcomes and an economically meaningful excess-return threshold."]
outputs: ["Per-cutoff eligible sets with input versions, inclusion/exclusion reasons, identifier mappings and unresolved-clock dispositions.","Holding-level regular and terminal outcome attribution with no double counting, coverage and unknown-outcome bounds.","Matched comparisons of return, benchmark excess return, risk and coverage by formation year; no values are observed in this record."]
assumptions: ["Only input versions effective and usable by each decision cutoff determine eligibility; unknown clocks cannot establish point-in-time eligibility.","The portfolio, benchmark, screen lookbacks, costs, evaluation periods and uncertainty design stay fixed across comparisons.","Terminal outcomes are measurement data attributed to the actual holding, not information available to the earlier selection rule.","Unknown-outcome bounds are explicit scenarios, not fabricated observed returns."]
steps: ["Freeze the rule, benchmark, screens, clock conventions, evaluation periods, excess-return threshold, uncertainty method and missing-outcome bounds before inspecting comparison results.","Audit effective-dated membership and security/share-class mappings; retain IPOs and terminal events and distinguish reused tickers from stable security identities.","Reconstruct U_t at each cutoff using only then-effective and then-available membership, listing status and trailing screens; quarantine unknown clocks and record their coverage effect.","Build the current-constituent comparator separately without claiming historical investability; use the same frozen rule and evaluation design.","Attribute regular returns, corporate actions and delisting consideration to each held security; document return conventions, currency, payment timing and any delayed realization; reconcile adjustments to avoid double counting.","Retain unresolved terminal outcomes in coverage reports and apply the predeclared conservative scenarios rather than silently dropping them.","Compare current constituents, historical constituents with terminal outcomes and bounded historical outcomes; report excess return, risk, uncertainty and coverage by formation year.","Apply the predeclared falsifier and preserve null or contrary findings without changing the frozen rule or selecting favorable missingness assumptions."]
applicability: "Historical portfolio research where membership, identifier and delisting records can support a point-in-time reconstruction; unresolved availability or terminal outcomes restrict conclusions."
failure_modes: ["Projecting current membership backward or screening on future liquidity or prices.","Ticker reuse or issuer/share-class conflation causing invalid joins or duplicated holdings.","Omitting delisting returns, silently dropping unknown outcomes or treating every delisting as a total loss.","Using later corporate adjustments in trade-time prices or double counting terminal consideration already embedded in returns.","Treating membership effective date as its publication or feature-ready time.","Changing rules, bounds or evaluation windows after seeing the historical-universe result."]
validation_checks: ["Trace every eligibility decision to effective and availability times no later than the cutoff, with exact input versions and trailing-only screen windows.","Check mapping interval overlaps, duplicate security keys, IPO entry, ticker reuse and terminal-event continuity using manually traced lifecycle cases.","Reconcile regular and terminal components to source return conventions and record unresolved amounts, payment timing and adjustment treatment.","Reconcile included, excluded and unresolved counts at each cutoff and report terminal-outcome coverage by formation year.","Confirm frozen rules and periods are identical across comparators and publish every predeclared unknown-outcome scenario.","If the apparent excess return no longer clears the predeclared threshold under historical eligibility with terminal outcomes, record failure of the survivor-sample historical-investability claim; if it persists across conservative bounds, survivorship alone is insufficient. Inconclusive coverage remains inconclusive."]
implementation_locator: "not_applicable"
---
# Historical-universe reconstruction and delisting return audit

This procedure has not been implemented or executed. It uses the definition in [[concept-fd2b1c8f-d62c-4f95-999e-5768581eb48c]] through the exact metadata pin. No data acquisition, measured coverage, historical-universe result or validated-edge claim is implied.

## Inclusion and outcome clocks

For each cutoff, retain membership effective intervals separately from publication, receipt, processing/feature-ready and decision timestamps, including timezone, precision and vintage. Require eligibility inputs to be both applicable and usable then. Apply liquidity and price screens only to trailing observations. Keep IPOs and exits visible even when an event's outcome is unresolved.

Carry holdings through identifier changes using security and share-class identity, not current ticker or issuer identity alone. Measure the eventual terminal outcome when established, but never use that later information to decide earlier inclusion. Record whether terminal consideration is already embedded in a return series; do not add it twice. Delayed payments and unresolved recoveries require explicit horizon and valuation conventions.

## Frozen comparison and falsifier

Compare (1) current constituents, (2) effective-dated, point-in-time eligible constituents with documented terminal outcomes, and (3) the historical reconstruction under predeclared conservative bounds for unknown delistings. Freeze the portfolio and benchmark rules, costs, chronological periods and economically meaningful excess-return threshold before results are inspected. Report risk, uncertainty and coverage by formation year alongside excess return.

The falsifier targets the claim that survivor-sample excess return represents historical investability: failure to clear the frozen threshold after historical reconstruction and terminal attribution fails that claim under this design. An apparent advantage that vanishes is consistent with survivorship bias; persistence across the conservative scenarios means this bias alone is insufficient. Neither outcome is observed here. Missing histories that prevent a decisive comparison produce an inconclusive audit, not a passing result.

## Source context and navigation

The original exercise and graded citations remain at [[Research/Historical-universe reconstruction and delisting outcomes]]. Shumway (1997) is a database-specific delisting-bias reference; CRSP documentation is a scope reference, not validation of this procedure or a universal correction factor. No new source assessment is asserted.

Related: [[Survivorship, identifiers and universe]], [[Feature engineering]], [[Edge validation]].
