---
schema_version: "1"
record_id: "method-7b7bacd0-1210-4732-bb50-ddfefd4065b6"
record_type: "method"
revision_id: "sha256:336b78d21ec1c13ff0dd1040e886f0c4fb57cd740fd9dd418af9261de907826c"
title: "Chronological filtered HMM state evaluation"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "Quant research library curator"
origin: "record_synthesis"
access: "local_only"
rights_basis: "Local synthesis of existing vault-authored explanatory material and bibliographic citations; no external source text or redistribution permission asserted."
scope: "Proposed, unexecuted walk-forward comparison of 2-4 state Gaussian HMM risk controls with a lagged-volatility threshold baseline."
limitations: ["Latent states are model-dependent summaries, not discovered economic truths.","Gaussian emissions may be fragile under heavy tails and crisis-driven scaling.","Original source grades are scoped bibliographic judgments, not empirical evidence of profitable regimes; reviewed editions and review depth are not established."]
unknowns: ["implementation_locator|not_applicable|This migration describes an unimplemented research procedure; curator must specify code, data, splits and costs before execution."]
relations: ["uses|concept-9a950ee6-8cfb-4c32-8457-3410969d35a1@sha256:25819d4d46de73e714501e94829e41c639c99d4e06339f0162e9e7f5f6870aa9"]
assumptions: ["All preprocessing and HMM fitting use training-window observations available before each evaluated decision.","The candidate Gaussian emissions and Markov transitions are modeling assumptions, not established economic regimes.","Outer windows remain untouched by feature, state-count and strategy selection."]
objective: "Assess state persistence, posterior uncertainty, transition stability and net out-of-sample utility of a predeclared risk-scaling rule, without using future state information."
inputs: ["Daily lagged realized volatility and spread measures with documented decision-time availability; lagged volume is an optional feature candidate.","Chronological training, inner selection and untouched outer evaluation windows.","Predeclared lagged-volatility threshold baseline, robust/simple state-rule comparator and risk-scaling rule with cost assumptions."]
outputs: ["Proposed filtered probabilities, refit parameter-availability and state-label mapping logs.","Proposed state persistence, posterior entropy, transition stability and net utility comparisons.","Retrospective smoothed-state diagnostic chart, excluded from deployable decisions; no observed outputs exist yet."]
steps: ["Predeclare risk-scaling decisions, availability cutoffs, baselines, costs and chronological inner/outer splits before examining outer returns.","At each walk-forward refit, fit scalers and candidate 2-4 state Gaussian HMMs on the training window only.","Choose state count and features within inner chronological validation, never by best outer-period strategy return; then freeze the selected specification for outer evaluation.","Log parameter availability and the state-label mapping at each refit because indices can permute; do not retrospectively relabel historical decisions using future data.","Use one-step filtered probabilities online and compare the frozen risk rule with a lagged-volatility threshold and robust/simple state rules.","Measure state persistence, posterior entropy, transition stability and net out-of-sample utility under predeclared costs.","Separately contrast with a smoothed-state retrospective chart to quantify look-ahead optimism, without allowing smoothed states into model selection or deployable decisions."]
applicability: "Prospective research on lagged volatility-liquidity state summaries as risk-control inputs, conditional on verified availability, training-only fitting and chronological selection."
failure_modes: ["Full-sample centroids or scalers leak future distribution information.","Smoothed posterior or retrospective state relabeling leaks future observations.","State permutation makes unlogged labels incomparable across refits.","Outer-period return selection contaminates performance evaluation.","Heavy tails and crises destabilize Gaussian fitting; apparent cluster stability does not imply predictive or net utility validity."]
validation_checks: ["Audit feature and parameter availability at each decision cutoff.","Verify all preprocessing, features and state-count selection stay inside training/inner chronological windows.","Verify outer results never feed selection; retain trial and refit histories.","Check filtered versus smoothed conditioning sets and exclude smoothing from online decisions.","Check state mapping, persistence, posterior entropy and transition stability through refits.","Compare net utility after predeclared costs against the lagged-volatility threshold and robust/simple rules; no successful result is asserted."]
implementation_locator: "not_applicable"
---
# Chronological filtered HMM state evaluation

## Proposed research exercise, not an executed result

Fit 2-4 state Gaussian HMMs to daily lagged realized volatility and spread measures. Compare one-step filtered probabilities to a lagged-volatility threshold through walk-forward refits. Measure state persistence, posterior entropy, transition stability, and net utility of a predeclared risk-scaling rule; contrast against a smoothed-state retrospective chart to quantify look-ahead optimism. This exercise remains proposed and unexecuted: no data acquisition, model fit, measured utility or profitable regime is claimed.

## Selection and leakage controls

Fit scalers and models on the training window. Choose state count and features in inner chronological validation, not by best outer-period strategy return. Freeze selection before each outer evaluation; preserve chronological trial/exposure history. Log parameter availability and state-label mapping at every refit because state indices can permute. Do not use future data to rewrite earlier labels or decisions. Filtered probabilities condition on data through time t; smoothed probabilities condition through T and are retrospective diagnostics only when t < T.

Gaussian emissions are fragile under heavy tails and crisis-dominated scaling or fitting. Compare robust/simple state rules and inspect posterior uncertainty. Cluster stability alone cannot establish predictive validity; the relevant question is net out-of-sample utility beyond lagged-volatility baselines. Cost model, dataset, dates, implementation and numerical outcomes are not supplied by this conceptual exercise and must be specified before any run.

## Dependency and provenance

`uses|concept-9a950ee6-8cfb-4c32-8457-3410969d35a1@sha256:25819d4d46de73e714501e94829e41c639c99d4e06339f0162e9e7f5f6870aa9` pins the state-inference definitions and limitations used in this procedure. Non-anticipative filtering is not causal identification. The relation expresses a methodological dependency, not evidential support.

Original overview: [[Clustering and HMM state inference]]. Concept: [[concept-9a950ee6-8cfb-4c32-8457-3410969d35a1|Clustering and filtered HMM state inference]]. The original overview remains the lossless reference.

## Sources and scoped grades

Original bibliographic grades and limitations follow. They support the methodological context only in their stated scopes, not observed net utility or tradable market regimes. Review depth and exact reviewed source editions are not established; this migration performed no source retrieval, independent review or typed evidence assessment.

- **Grade 1** — Rabiner (1989), *A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition*, Proceedings of the IEEE. Recency: classic (1989); novelty: comprehensive algorithmic exposition. Type: peer-reviewed tutorial. Direct: https://doi.org/10.1109/5.18626 . Limit: speech examples; state models require careful financial specification.
- **Grade 2** — Hamilton (1989), *A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle*, Econometrica. Recency: foundational (1989); novelty: regime-switching macro time series. Type: peer-reviewed primary paper. Direct: https://doi.org/10.2307/1912559 . Limit: macro model application, not proof of tradable market regimes.
