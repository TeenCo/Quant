---
schema_version: "1"
record_id: "method-87f2ed7e-3eda-4cd2-87e6-c539afcc0d1e"
record_type: "method"
revision_id: "sha256:c60339b6a16afe8448739b252aa91e06071bbfdc30bc0ab07bc671642cee9879"
title: "Rolling shrinkage and robust portfolio construction evaluation"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "Research library curation"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original procedural synthesis; no source text reproduced."
scope: "Unexecuted chronological comparison of constrained covariance-based portfolio rules against simple allocation baselines."
limitations: ["No dataset, implementation, experiment, or result is claimed.", "A risk-allocation comparison alone does not establish forecast skill or a validated trading edge."]
unknowns: ["implementation_locator|not_applicable|This is a prose protocol, not an implemented or executed analysis."]
relations: []
objective: "Compare a preregistered rolling shrinkage or robust mean-variance construction with equal-weight, sample-covariance minimum-variance, and benchmark allocations using chronological out-of-sample realized risk, turnover, and net return."
inputs: ["Point-in-time returns, asset identifiers, universe membership, and investability records with declared units and clocks.", "Frozen rolling-window rules, covariance/shrinkage or robust-set specification, risk aversion, constraints, benchmark, rebalance schedule, and cost model.", "Preregistered chronological splits, weight perturbation range, uncertainty method, and result-exposure history."]
outputs: ["Per-rebalance target and realized weights, constraint status, and turnover for every comparator.", "Chronological out-of-sample realized risk and net returns after modeled trading and financing costs.", "Weight sensitivity and prespecified uncertainty summaries; no empirical finding before execution."]
assumptions: ["All inputs and universe constituents are available at each historical decision cutoff; delistings and membership changes are retained.", "Comparators share the same eligible universe, rebalance times, return convention, and executable constraints.", "Covariance estimation, robust sets, costs, and reporting rules are fixed before outer test outcomes are inspected."]
steps: ["Define point-in-time universe, return horizon, decision and rebalance clocks, benchmark, and estimands.", "Freeze expanding or rolling training windows and estimate covariance using training data only; preregister shrinkage targets/intensity or robust uncertainty sets without outer-test tuning.", "At each rebalance, construct constrained shrinkage/robust, equal-weight, sample-covariance minimum-variance, and benchmark portfolios from the same then-eligible universe.", "Apply gross/net leverage, concentration, sector, liquidity, borrow, and turnover limits as specified; record binding constraints, partial fills, and realized holdings.", "Perturb expected-return and covariance inputs within the prespecified uncertainty range and record weight changes and concentration sensitivity.", "Evaluate only on chronological outer periods; calculate realized risk, turnover, exposures, drawdown/tail summaries, and net returns after spread, fees, financing, impact, and capacity assumptions.", "Use the preregistered dependence-aware uncertainty procedure, retain every trial and deviation, and compare net outcomes without selecting on the outer test.", "Report null, adverse, or inconclusive findings as well as favorable ones; this unexecuted protocol itself is not evidence."]
applicability: "Prospective comparison of portfolio risk-allocation rules when point-in-time universe and cost data and a frozen chronological design are available."
failure_modes: ["Look-ahead or survivorship bias in the universe, identifiers, prices, or revised data.", "Unstable expected-return or covariance estimates and sensitivity hidden by constraints.", "Unequal comparator universes, rebalance schedules, or execution assumptions.", "Outer-test tuning, omitted trials, or uncertainty estimates that ignore serial dependence and search.", "Unrealistic transaction costs, liquidity, borrow, capacity, or target-to-fill assumptions."]
validation_checks: ["Audit point-in-time membership, identifiers, return construction, and decision cutoffs.", "Confirm each estimate uses only its training window and that all comparator rules and constraints were frozen.", "Reconcile target weights to realized holdings, turnover, costs, constraint breaches, and missing fills.", "Recompute all risk and net-return metrics from frozen inputs and preserve complete trial history.", "Report sensitivity and dependence-aware uncertainty separately for risk, turnover, and net return; do not infer alpha from low in-sample variance."]
implementation_locator: "not_applicable"
---
# Rolling shrinkage and robust portfolio construction evaluation

This is a prospective method, not an executed experiment. No data were acquired, no portfolio was backtested, and no realized risk, turnover, or net return is asserted.

The primary comparison is a preregistered rolling shrinkage or robust construction against equal-weight, sample-covariance minimum variance, and a named benchmark. Keep the covariance/PCA estimation procedure distinct from the allocation objective: [[Regression covariance and PCA]] owns its separate rolling shrinkage and PCA diagnostics; this method evaluates resulting portfolio rules and their constraints and costs.

Freeze training-window lengths, robust uncertainty sets or shrinkage choices, risk aversion, bounds, rebalance timing, eligible point-in-time universe, and costs before opening outer test outcomes. Report risk, turnover, and net returns as separate outcomes. Perturb inputs within a declared estimation range and retain weight sensitivity. Chronological results do not establish a forecasting claim unless forecasts are separately specified and tested; favorable net results alone remain subject to uncertainty, selection, capacity, and implementation review.

The source overview cites Markowitz (1952), Grade 2 for foundational mean-variance theory, and Ledoit and Wolf (2004), Grade 2 for shrinkage methodology. Those grades do not support this protocol's future empirical outcomes or guarantee utility under arbitrary costs.

Original overview: [[Mathematics/Portfolio construction and estimation risk]]
