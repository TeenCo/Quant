---
schema_version: "1"
record_id: "concept-efdcdbab-a298-4c1a-a00b-fcbd81eca85f"
record_type: "concept"
revision_id: "sha256:66c56acc674e827b254679690097adeec82c6433baa4e03be04006f747a0d4df"
title: "Conditional expectation and squared-error forecasts"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "Research library curation"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original mathematical synthesis; no source text reproduced."
scope: "Conditional means, squared-error optimal forecasts, and coherent conditioning for integrable outcomes."
limitations: ["Forecast optimality is loss-specific and does not establish predictive stability or economic value."]
unknowns: []
relations: []
definition: "For an integrable outcome Y and information sigma-field F, E[Y|F] is an F-measurable random variable whose integrals over events in F equal those of Y; it is defined up to almost-sure equivalence. Under finite conditional second moment, it minimizes conditional expected squared error among F-measurable forecasts."
assumptions: ["Y is integrable for the conditional expectation; finite conditional second moment is additionally required for the squared-error decomposition.", "The compared forecast a is F-measurable.", "The tower property requires nested sigma-fields H subset G and integrability."]
exclusions: ["It is not generally optimal for absolute, quantile, asymmetric, or decision-weighted loss.", "A mathematical conditional mean is not evidence of an estimated forecast's accuracy, stability, profitability, or tradable edge."]
---
# Conditional expectation and squared-error forecasts

For m = E[Y|F] and an F-measurable forecast a, the conditional squared loss decomposes as E[(Y-a)^2|F] = Var(Y|F) + (a-m)^2 when the relevant second moments exist. The conditional mean therefore minimizes squared loss; conditional medians and quantiles correspond to other losses.

For H subset G, E[E[Y|G]|H] = E[Y|H] (the tower property). Also, Var(Y) = E[Var(Y|F)] + Var(E[Y|F]) when second moments exist. Conditioning on a continuous variable's exact value requires a regular conditional distribution; conditional expectations are otherwise identified only almost surely.

Original overview: [[Mathematics/Conditional expectation and forecasts]]
