---
schema_version: "1"
record_id: "concept-0a79de11-6609-4d35-b0a7-a3ee93eebb88"
record_type: "concept"
revision_id: "sha256:c725f5ca1f2694ea19770b2de7f3d83541c0fd4e0e55b1032dfff374569ef512"
title: "Statistical testing pitfalls in market data"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "LLM research library migration task 10"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original workspace-authored synthesis from Research/Research/Statistical testing pitfalls.md; no third-party text reproduced."
scope: "Conceptual failure modes and interpretation cautions in statistical testing and backtest evaluation for financial market data."
limitations: ["Illustrative base-rate arithmetic assumes a simple common test and is not an empirical market estimate.","Corrections and uncertainty methods depend on the tested family, dependence structure, and design assumptions."]
unknowns: []
relations: []
definition: "Statistical testing pitfalls are design, selection, dependence, information-timing, base-rate, and metric-interpretation problems that can make nominal inferential or backtest results misleading."
assumptions: ["Financial observations may be serially dependent, cross-sectionally exposed to common shocks, heteroskedastic, non-normal, or overlapping.","Research may involve repeated/adaptive choices among hypotheses, features, samples, models, parameters, subgroups, and metrics.","Data and labels can carry publication, revision, timestamp, and availability semantics that differ from their nominal dates."]
exclusions: ["This concept does not claim a particular strategy works or fails, assign an alpha threshold, or establish tradability.","A non-significant result or failure to reject a null is not automatically refutation; a justified falsifier or equivalence criterion and adequate design are needed.","No correction removes the need to disclose the search process or establishes truth independently of design and data quality."]
---
# Statistical testing pitfalls in market data

## Scope

This concept consolidates the source note's cautions about dependence, repeated looks, winner's curse, leakage, specification search, multiple comparisons, low base rates, and return metrics. It is a reusable interpretation framework, not an empirical finding.

## Failure modes

Returns can be serially dependent, assets can share shocks, and multi-day labels can overlap; iid standard errors may therefore misstate uncertainty. Repeatedly checking p-values, backtests, or validation scores and stopping when favorable changes false-positive behavior. Among many noisy estimates, the selected largest effect tends to overstate the underlying effect, whether selection is over features, models, parameter settings, dates, subgroups, or markets.

Look-ahead and leakage can enter through revised macro data or financial statements, index membership, corporate actions, bar timestamp conventions, full-sample normalization, or overlapping labels. Each feature needs an explicit availability-time model. Trying alternate filters, controls, windows, or transformations until a preferred result appears is specification search; preserve the attempted variants and distinguish exploratory from confirmatory work.

Multiplicity controls address different problems. False-discovery-rate and family-wise procedures, reality-check/SPA-style tests, deflated performance statistics, and selection-aware bootstrap methods are not interchangeable and depend on the hypothesis family and dependence. None substitutes for search disclosure. When useful tradable edges are rare relative to the number of tested ideas, a nominally strong positive may still have a low probability of being real; prior evidence, mechanism, independent replication, and realistic costs matter.

## Illustrative base-rate example

Suppose 1% of tested ideas are genuinely useful, a procedure has a 5% false-positive rate, and power is 80%. Of 10,000 ideas, about 100 are true (80 detected) and 9,900 are null (495 false positives). Thus about 80/(80+495), or 14%, of positive results are true under those assumptions. This is illustrative arithmetic for a simple common test, not an observed study or financial-search estimate; actual search is more complex.

## Backtest metric interpretation

Sharpe ratios can be inflated by serial correlation, non-normality, selection, and ignored costs. Annualization formulas rely on dependence assumptions that may fail. Report raw periodic returns, uncertainty, drawdown and tail behavior, and sensitivity to costs and aggregation. This does not prescribe an alpha cutoff.

## Related material

Allocating overview: [[Research/Statistical testing pitfalls]].

The unexecuted checking protocol is [[method-ced95ca7-5505-4fe9-8046-f2284ce97ad9|Statistical testing review and checking protocol]]. Related source notes include [[Statistical inference for trading]], [[Overfitting controls]], [[Edge validation]], and [[ML validation]].
