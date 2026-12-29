---
schema_version: "1"
record_id: "concept-eba78c1b-889d-4a1c-abd0-02586cde080f"
record_type: "concept"
revision_id: "sha256:ce0dafc376d0c563afc7ba4a67d3be42cbdffa040386bcc2a212fc6f583a580b"
title: "Probability, conditional expectation, and tail dependence"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "Research vault curator"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis of the linked educational note; no external text reproduced."
scope: "Probability concepts used to represent uncertainty, conditional forecasts, dependence, and tail risk in quantitative research."
limitations: ["Definitions do not establish empirical distributional properties or a profitable strategy."]
unknowns: []
relations: []
definition: "Probability assigns a coherent distribution to uncertain outcomes; conditioning represents distributions or expectations given a declared information set. Dependence describes joint behavior that marginal distributions alone do not determine, including co-movement concentrated in extreme outcomes (tail dependence)."
assumptions: ["Every conditional statement is interpreted relative to a specified information set and probability model.", "The squared-error conditional expectation identity requires the relevant second moments to exist.", "An iid model requires identical distributions and independence across observations; neither follows from stationarity alone.", "A martingale statement is relative to a filtration and probability measure and requires integrability and adaptedness."]
exclusions: ["Real financial returns are not presumed iid or Gaussian; heavy tails, volatility clustering, jumps, and regime changes may matter.", "A martingale under an appropriate pricing measure for a correctly discounted traded asset is not a claim that physical-measure returns have zero conditional means or lack risk premia.", "A lower conditional-mean squared forecast error is not by itself evidence of economic value or net profitability.", "A mean and variance do not characterize tail loss or dependence in extremes."]
---
# Probability, conditional expectation, and tail dependence

For a target \(Y_{t+h}\) and information set \(\mathcal{F}_t\) available at time \(t\), the conditional mean forecast is
\[
m_t=\mathbb{E}[Y_{t+h}\mid\mathcal{F}_t].
\]
Under squared-error loss, this conditional expectation is optimal among forecasts measurable with respect to \(\mathcal{F}_t\). For any such forecast \(g_t\),
\[
\mathbb{E}[(Y-g_t)^2\mid\mathcal{F}_t]
=\operatorname{Var}(Y\mid\mathcal{F}_t)+(m_t-g_t)^2.
\]
Writing \(Y-g_t=(Y-m_t)+(m_t-g_t)\) makes the cross term vanish because \(\mathbb{E}[Y-m_t\mid\mathcal{F}_t]=0\). The result concerns conditional squared error, not portfolio utility, tail loss, trading costs, constraints, or profitability. Conditional quantiles or other tail functionals are generally more relevant for tail-risk decisions.

An iid assumption combines independence and identical distribution, and is often an especially strong simplification for financial returns. Heavy tails, volatility clustering, jumps, structural changes, and dependent extremes can invalidate iid Gaussian approximations. In particular, dependence in joint extremes (tail dependence) can make simultaneous large losses more likely than a model built only from marginal behavior suggests.

A process \(M_t\) is a martingale relative to \(\mathcal{F}_t\) when it is integrable, adapted, and \(\mathbb{E}[M_{t+1}\mid\mathcal{F}_t]=M_t\). In idealized frictionless pricing, an appropriately discounted traded price may be a martingale under an appropriate pricing measure. This measure-specific pricing statement does not imply that real-world returns are iid, that physical-measure conditional patterns vanish, or that risk premia, information, constraints, and transaction costs are irrelevant.

## Scope

This record captures reusable probability concepts and their interpretation boundaries. The original overview contains the full surrounding topic map and worked exposition. For a chronological comparison of forecasts against a null baseline and reporting tail risk, see [[method-fb4f68ed-0327-459a-89c7-f3c492e9c61e]].

Original overview: [[Mathematics/Probability]]
