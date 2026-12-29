---
schema_version: "1"
record_id: "concept-eebdadb9-c169-412e-a7a6-570efa9dbf4c"
record_type: "concept"
revision_id: "sha256:4ca1ee04d669b5a239a0684f5ffdba208748e218a0d3dc720330ef489b520ec6"
title: "Limit laws and long-run variance for dependent returns"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "OmO task-9 migration curator"
origin: "record_synthesis"
access: "local_only"
rights_basis: "Local synthesis of the existing vault note; external works are linked, not reproduced; no redistribution permission is inferred."
scope: "LLN and Gaussian mean-inference approximations for iid and weakly dependent returns, with a stationary AR(1) illustration."
limitations: ["Summable autocovariances alone do not establish a CLT; additional moment and dependence conditions are essential.","Heavy tails, long memory, unit roots and structural breaks can invalidate the stationary Gaussian approximation.","The AR(1) illustration is algebra, not an observed return estimate or trading result."]
unknowns: []
relations: []
definition: "LLN concerns convergence of sample averages; CLT concerns their normalized sampling distribution. For suitable stationary weak dependence, long-run variance includes serial autocovariances rather than just the one-period variance."
assumptions: ["For iid LLN, observations are integrable; for the standard iid CLT, variance is finite and strictly positive.","For a dependent LLN, use an integrable stationary ergodic sequence or another explicitly justified LLN, not stationarity alone.","For the dependent Gaussian CLT, require an appropriate stationary weak-dependence and moment theorem, summable autocovariances and finite strictly positive long-run variance.","The AR(1) illustration assumes a stationary process with absolute rho below one and finite-variance independent innovations."]
exclusions: ["No assertion that individual returns are Gaussian.","No universal HAC validity under arbitrary dependence or variance breaks.","No executed simulation, empirical coverage estimate, source assessment record or evidence of a tradable edge."]
---
# Limit laws and long-run variance for dependent returns

## Two different limits

For iid integrable observations, the law of large numbers gives \(\bar X_n\to E[X]\), almost surely under the usual iid strong-law conditions. This convergence supplies no finite-sample error bar. Under dependence, stationarity alone is insufficient: an integrable stationary ergodic process supplies one standard LLN route, and a different theorem requires its own stated assumptions.

With iid finite variance \(0<\sigma^2<\infty\), the standard CLT gives

\[
\sqrt n(\bar X_n-\mu)/\sigma\Rightarrow N(0,1).
\]

This is a statement about a normalized sample mean's sampling distribution, not Gaussian individual returns. Consistency of an average does not by itself imply a Gaussian limit or a particular convergence rate.

## Weak dependence and the variance that belongs in an interval

Write \(\gamma_k=\operatorname{Cov}(X_t,X_{t-k})\). For a stationary finite-variance sequence,

\[
\operatorname{Var}(\bar X_n)=\frac{1}{n}\left[\gamma_0+2\sum_{k=1}^{n-1}(1-k/n)\gamma_k\right].
\]

When autocovariances are absolutely summable, the limiting variance scale is

\[
\Omega=\gamma_0+2\sum_{k\ge1}\gamma_k.
\]

A suitable moment/mixing or other weak-dependence theorem is still needed for \(\sqrt n(\bar X_n-\mu)\Rightarrow N(0,\Omega)\). Summability identifies a variance limit, not a complete CLT proof. For finite positive \(\Omega\), the asymptotic mean standard error is \(\sqrt{\Omega/n}\). Replacing it by \(\sqrt{\gamma_0/n}\) discards serial covariance; its direction of error depends on the covariance pattern.

## Preserved worked example

For stationary AR(1) daily returns with lag correlation \(\rho=0.2\), \(\gamma_k=\gamma_0\rho^k\), so

\[
\frac{\Omega}{\gamma_0}=1+2\sum_{k\ge1}\rho^k=\frac{1+\rho}{1-\rho}=1.5.
\]

At \(n=1000\), the iid standard error is \(\sigma/\sqrt{1000}\), where \(\sigma^2=\gamma_0\) is the marginal daily variance, not the innovation variance. The long-run standard error is about \(\sqrt{1.5}=1.225\) times larger. A nominal t-statistic of 2 becomes approximately \(2/\sqrt{1.5}=1.63\) under this simplified dependence model. These are theoretical approximations, not simulated coverage or observed market results.

## Boundaries and source-review depth

Infinite variance removes the standard finite-variance CLT; even finite but heavy tails can make its finite-sample approximation poor. Long memory can make autocovariances nonsummable and change the normalization. Unit roots and structural breaks defeat the assumed stationary setup. Overlapping horizons induce dependence mechanically, and volatility dynamics require conditions suited to the chosen theorem. HAC bandwidth affects estimation, and no asymptotic variance correction removes look-ahead or multiple-selection bias.

The inherited primary reference is [Newey & West (1987), A Simple, Positive Semi-definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix](https://www.jstor.org/stable/1913610). The original note labels the estimator-foundation citation **Grade 1**, 1987, foundational novelty, peer-reviewed econometrics, but records only bibliographic-page review and possible full-text paywall restrictions. Preserve that claim-scoped attribution without upgrading it to full-text review, replication, a document-wide grade or universal validity under breaks/arbitrary dependence. No new external review was performed for this migration.

The inherited [Statlect conditional-expectation lecture](https://www.statlect.com/fundamentals-of-probability/conditional-expectation) is labeled **Grade 3**, 2021, low novelty, for supporting expectation concepts; it is not the source of the dependent CLT conditions.

## Navigation

Original lossless overview: [[Limit laws for dependent returns]]. Planned application: [[Records/Mathematics/method-746787fb-6487-4642-8f7e-cc4345ce4f2e|HAC versus iid mean-interval coverage exercise]]. Related: [[Probability]] · [[Statistics]] · [[Time series]] · [[Forecast evaluation]]. The application link is navigation, not a reverse revision dependency.
