---
schema_version: "1"
record_id: "method-ce9a66fa-5adf-47bc-8c3c-b9bd46f2d4e1"
record_type: "method"
revision_id: "sha256:20becc370b55412422ec0cb985c2f637a4af2cb1c820e413716b62f93c752889"
title: "Practical dependence-aware statistical inference checklist"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "OmO task-9 migration curator"
origin: "record_synthesis"
access: "local_only"
rights_basis: "Local synthesis of the existing Statistics vault note; no external text or market observations are reproduced and no redistribution permission is inferred."
scope: "Reusable planning and reporting procedure for inference respecting temporal and cross-sectional dependence, search selection and an economically relevant hurdle."
limitations: ["This is an unimplemented procedure, not a frozen experiment specification or an executed study.","HAC and dependence-preserving bootstrap need justified assumptions and cannot repair leakage or arbitrary structural breaks.","No universal bandwidth, block length, clustering scheme or economic hurdle is supplied."]
unknowns: ["implementation_locator|not_applicable|No implementation is supplied; a future study owner must version code, configuration and environment before execution."]
relations: ["uses|concept-1609fbc0-83a5-406b-a699-b967a8ad3b9f@sha256:98ba40e907385bb548b84d810ea2e56cb9470e040b37cf5efc01425e4084116b"]
objective: "Plan and report uncertainty for an explicitly defined estimand, such as mean net expected return or an effect relative to a minimum economic hurdle, without treating a selected p-value as evidence of sufficient value."
inputs: ["Estimand, units, horizon, observation unit and target population or instrument universe.","Ordered observations with data-construction, timestamp and availability provenance; no dataset is attached to this method.","Time-overlap, asset/event/date-cluster and common-factor dependence map.","Complete candidate/search and selection history, retained null trials, proposed uncertainty settings and cost/capital hurdle."]
outputs: ["Planned report of point estimate, effect size, uncertainty interval, economically relevant hurdle and assumptions.","Declared HAC bandwidth and weights, cluster definition or bootstrap block design and sensitivity checks.","Full search/selection disclosure, tail/regime diagnostics and unresolved inference limitations; no observed outputs currently exist."]
assumptions: ["The estimand and economic comparison are meaningful for the sampling and decision design.","Covariance estimation or resampling has moment, dependence and stability conditions justified for the chosen procedure.","Selection-aware resampling repeats the search procedure it claims to account for; unrecorded selection remains a limitation.","Data measurement and availability checks precede statistical interpretation."]
steps: ["State estimand, units, horizon, observation unit and target population or universe.","Map temporal overlap, asset clustering, event clustering and common factors.","Choose an uncertainty method respecting that structure and declare bandwidth, weights, cluster or block choices without tuning for significance.","Report estimate, uncertainty interval, effect size and economic hurdle, including costs and capital charges where relevant.","Account for the full search and selection procedure and preserve null trials.","Stress tails and regimes and report sensitivity and unresolved failures rather than relying on one asymptotic p-value."]
applicability: "Planning and auditing dependence-aware inference for finite quantitative-research samples; actual use requires a study-specific design and justified uncertainty assumptions."
failure_modes: ["Using nominal rows as independent observations despite overlapping horizons or shared shocks.","Choosing HAC bandwidth or clusters to obtain significance.","Resampling individual dependent rows or keeping the selected winner fixed while claiming selection-aware uncertainty.","Interpreting confidence coverage as posterior parameter probability.","Testing zero when the decision requires costs plus capital charges or a minimum useful effect.","Using asymptotic significance to ignore tail dominance, structural breaks, leakage or invalid measurement."]
validation_checks: ["Confirm estimand, units, horizon and universe match the data construction and decision.","Reconcile dependence map with all HAC, cluster or block choices and document sensitivity.","If resampling, preserve relevant dependence and repeat the full declared selection process; disclose selection not reproduced.","Retain all candidate and null trials and distinguish chronological validation from in-sample selection.","Check reported intervals and effects against the stated net economic hurdle, avoiding double-counted costs.","Record tail/regime failures and missing prerequisites; make no coverage, return or edge claim without study-specific evidence."]
implementation_locator: "not_applicable"
---
# Practical dependence-aware statistical inference checklist

## State and estimand

This reusable procedure is synthesized from [[Statistics]]. It has no attached dataset, implementation or execution. It is not the HAC coverage simulation in [[Limit laws for dependent returns]] and does not repeat the likelihood/estimator exercise in [[Statistical estimation and inference]]. Define the target before choosing a standard-error formula.

## HAC, clustering and resampling

For a sample mean with an appropriate weak-dependence justification, estimate long-run variance from weighted sample autocovariances:

\[
\widehat\Omega=\hat\gamma_0+2\sum_{k=1}^{L}w_k\hat\gamma_k,
\qquad \widehat{SE}(\bar r)=\sqrt{\widehat\Omega/n}.
\]

Declare centering, covariance divisors, truncation lag \(L\) and weights \(w_k\). Choose them from the sampling and overlap design, not the resulting significance. HAC does not by itself handle every cross-sectional dependence pattern: in panels, asset/date/event clustering must follow the economic sampling design and the assumptions of the selected estimator.

Bootstrap must preserve relevant dependence, for example moving or stationary blocks for time series with justified block choices. If the uncertainty target includes winner's-curse effects, repeat the entire search and selection process inside resampling rather than treating the selected model as fixed. Dependence-preserving bootstrap alone does not fix multiplicity or an undisclosed search history. Permutation methods likewise require a justified exchangeability or design-based scheme; arbitrary shuffling of dependent rows is not valid.

## Economic comparison and reporting checklist

A test of \(\mu=0\) need not answer the decision when the hurdle includes costs and capital charges. Prefer an interval for net expected return or a minimum economically meaningful effect. State gross versus net units and avoid subtracting costs twice. Evidence against zero is distinct from evidence of sufficient value.

1. State the estimand, units, horizon, observation unit and target population/universe.
2. Draw the dependence structure: time overlap, asset clustering, event clustering and common factors.
3. Choose uncertainty respecting that structure; disclose bandwidth, weights, cluster or block choices and sensitivity.
4. Report point estimate, uncertainty interval, effect size and economically relevant hurdle.
5. Account for the full search and selection procedure; preserve null trials.
6. Stress tails and regimes; do not substitute one asymptotic p-value for robustness.

An interval's interpretation is conditional on the analysis procedure and assumptions. Selected models, revised targets and rare tails can invalidate conventional coverage. Neither a small p-value nor a more elaborate variance estimator fixes leaked information, incorrect measurement or impractical costs. No empirical result or executed coverage study is asserted.

## Dependency and navigation

The exact `uses` relation pins the concept supplying the dependent-mean variance, effective-sample-size approximation and Sharpe aggregation caveats. Its equations are not duplicated as a simulation design here.

Original lossless overview: [[Statistics]]. Related: [[Probability]] · [[Time series]] · [[Forecast evaluation]] · [[Statistical inference for trading]] · [[Statistical testing pitfalls]] · [[Overfitting controls]] · [[Edge validation]] · [[Statistical estimation and inference]].
