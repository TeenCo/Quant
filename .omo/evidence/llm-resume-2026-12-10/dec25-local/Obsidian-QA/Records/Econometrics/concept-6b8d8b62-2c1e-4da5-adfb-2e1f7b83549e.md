---
schema_version: "1"
record_id: "concept-6b8d8b62-2c1e-4da5-adfb-2e1f7b83549e"
record_type: "concept"
title: "Causal effect, estimand, and counterfactual"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "Research vault curator"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis from the linked vault note; no third-party text reproduced."
scope: "Potential-outcomes interpretation of causal effects and the distinction between predictive association and an explicitly defined causal estimand."
limitations: ["Definition and design principles only; no treatment effect, empirical result, or market utility finding is supplied.", "Identification depends on design-specific substantive assumptions that cannot generally be proven by observed-data robustness checks."]
unknowns: []
relations: []
definition: "A causal estimand is a precisely defined contrast between outcomes under specified interventions or treatment states for a target population and scope. In potential-outcomes notation, unit i has outcomes Y_i(1) and Y_i(0), and its individual effect is Y_i(1)-Y_i(0); ordinarily only one potential outcome is observed, so the other is a counterfactual. Prediction concerns forecasting observed outcomes and need not identify an intervention effect; a causal effect can exist without improving a profitable forecast."
assumptions: ["Treatment, outcome, units, target population, intervention, timing, and effect summary are defined consistently.", "Identification requires assumptions linking observed assignments and outcomes to missing counterfactuals; random assignment or design-specific observational assumptions must be stated."]
exclusions: ["Forecasting association alone is not a causal effect.", "A causal effect does not by itself imply forecastability, trading utility, or executable alpha.", "A citation, placebo, sensitivity analysis, or robustness check is not proof of an untestable identification assumption."]
revision_id: "sha256:b16211d4046749881e40763ac79da5386d3e1cb20becdee07b3750143aee28ad"
---
# Causal effect, estimand, and counterfactual

State the estimand before estimation: prediction, policy effect, event response, treatment effect, or mechanism are different targets. For a treatment effect, specify the intervention or treatment, outcome, units, population, time horizon, and aggregation. The individual contrast \(Y_i(1)-Y_i(0)\) is generally unobserved because only one state occurs for each unit.

Identification asks what comparison recovers the target counterfactual and under which assumptions. Random assignment can make treatment independent of potential outcomes in expectation. Observational designs require explicit assumptions such as conditional independence, exclusion, continuity, or parallel trends, as appropriate. Confounding, anticipation, selection, inconsistent measurement, and interference can invalidate the comparison.

Markets are forward-looking and endogenous. A public announcement may be anticipated; observed reactions may reflect overlapping news, selection, changing equilibrium, or market microstructure. A causal effect need not be a tradable forecast, and a forecast need not identify a cause.

Original overview: [[Causal inference]]. Related: [[Econometrics]] · [[Economics]] · [[Economics-to-market hypotheses]] · [[Statistical inference for trading]] · [[Research workflow]].
