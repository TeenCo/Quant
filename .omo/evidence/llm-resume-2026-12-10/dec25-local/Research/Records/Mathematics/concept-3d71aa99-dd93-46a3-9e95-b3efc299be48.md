---
schema_version: "1"
record_id: "concept-3d71aa99-dd93-46a3-9e95-b3efc299be48"
record_type: "concept"
revision_id: "sha256:d2f589803b878738de916dae7ab4f9773f6658b2259866839585618896ae16a8"
title: "Estimators, likelihood and frequentist uncertainty"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "OmO task-9 migration curator"
origin: "record_synthesis"
access: "local_only"
rights_basis: "Local synthesis of the existing vault note; external works are linked, not reproduced; no redistribution permission is inferred."
scope: "Estimator properties, conditional MLE asymptotics and frequentist mean-inference interpretation; includes a hypothetical 252-day Sharpe-numerator illustration."
limitations: ["Asymptotic results are conditional, not finite-sample guarantees.", "The numerical illustration assumes iid returns and is not observed market evidence.", "Inherited source review is limited to a landing page and published PDF-link verification."]
unknowns: []
relations: []
definition: "An estimator is a random function of a sample; its realized value is an estimate. Bias, variance and mean squared error describe sampling properties; confidence coverage and p-values have repeated-sampling meanings under the specified analysis."
assumptions: ["Bias and MSE require the relevant moments to exist.", "MLE consistency and asymptotic normality require correct specification, identifiability, regularity and sufficient data; individual theorems impose additional conditions.", "Classical mean standard errors require the declared sampling and dependence model, a defensible stable mean and valid timestamp/universe construction."]
exclusions: ["No posterior probability for a fixed parameter is inferred from confidence coverage or a p-value.", "No empirical edge, executed study or full-text source review is asserted.", "Rolling interval diagnostics belong to the companion method; the separate Limit laws simulation is not reproduced."]
---
# Estimators, likelihood and frequentist uncertainty

## Estimators and likelihood

An estimator \(\hat\theta=T(X_1,\ldots,X_n)\) is a random variable; its realized value is an estimate. Bias is \(E[\hat\theta]-\theta\), variance measures sampling dispersion, and, when these moments exist,

\[
\operatorname{MSE}(\hat\theta)=E[(\hat\theta-\theta)^2]
=\operatorname{Var}(\hat\theta)+\{E[\hat\theta]-\theta\}^2.
\]

Maximum likelihood chooses \(\hat\theta=\arg\max_\theta\sum_i\log f(X_i;\theta)\) for the stated factorized sampling model. Dependent observations require an appropriate joint or conditional likelihood rather than an unjustified iid factorization. Under correct specification, identifiability, regularity, and sufficient data, MLEs are often consistent and asymptotically normal; these are not finite-sample guarantees.

## Coverage and p-values

A confidence procedure's 95% coverage means 95% coverage over repeated samples under its assumptions, not a 95% posterior probability for a fixed parameter. A p-value is a tail probability under the null and analysis procedure, not the probability that the null is true. The procedure includes relevant selection and testing choices; ignoring them can invalidate its interpretation.

Coverage for a fixed population mean is distinct from whether an interval contains a later period's noisy sample mean. That later sample mean is another random estimate, not ground truth. The companion method separates these targets.

## Worked example: noisy Sharpe numerator

Let 252 daily iid excess returns have true mean 0.05% and daily standard deviation 1%. The standard error of the sample mean is \(1\%/\sqrt{252}=0.0630\%\). A one-sided 95% lower normal bound is sample mean minus \(1.645(0.0630\%)\); even if the observed mean equals 0.05%, the bound is about −0.0536%. Positive observed performance alone is weak evidence of a positive population mean. Dependence and selection widen the uncertainty further.

This is the inherited hypothetical illustration, not a measured Sharpe ratio or a general claim that every dependence pattern increases variance. Its normal critical value is a normal-model or asymptotic approximation; estimating volatility and accounting for dependence and selection require the appropriate procedure.

## Assumptions and failure modes

Likelihood conclusions depend on the sampling model, stationarity, and correct timestamp/universe construction. Non-identifiability, parameter boundaries, heavy tails, dependence, regime shifts, and data snooping can invalidate standard errors and asymptotics. Bootstrap must preserve time dependence and repeat model/feature selection. Economic thresholds should include costs, not merely test against zero.

## Inherited sources and review boundary

- [NIST/SEMATECH e-Handbook of Statistical Methods](https://www.itl.nist.gov/div898/handbook/) — **Grade 2**, maintained online reference; novelty low; official technical handbook. Reviewed landing page; broad reference, not market-specific and some methods rely on classical designs.
- [ASA statement on statistical significance and p-values](https://www.amstat.org/asa/files/pdfs/P-ValueStatement.pdf) — **Grade 1**, 2016; novelty foundational; professional-society statement. Direct PDF link verified as published URL; clarifies interpretation, not a complete inference textbook.

These are inherited scoped source attributions, not document-wide evidence grades or new evidence assessments. No source was newly read, no PDF full-text review is claimed, and no observed study was performed during migration.

Original/lossless reference: [[Statistical estimation and inference]]. Applicable method: [[method-06aa179a-fe7d-4544-99c9-f507954c66f2|Preregistered rolling iid versus HAC mean-interval diagnostic]] (body navigation only, not a reverse revision dependency).

Related: [[Statistics]] · [[Statistical inference for trading]] · [[Overfitting controls]] · [[Edge validation]]
