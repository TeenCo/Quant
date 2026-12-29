---
schema_version: "1"
record_id: "concept-531a15ad-c4e5-468c-b7ec-889e4923cae4"
record_type: "concept"
revision_id: "sha256:752669978cd642de686eee7b48f2b7b144f2082e5f244a1f257f823d8fd6b9ac"
title: "ARIMA differencing and real-time state-space filtering"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "Research library curation"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original research synthesis; cited source links and summaries only."
scope: "Conceptual distinction among ARIMA differencing, sequential state-space filtering, retrospective smoothing, and the information clocks governing real-time forecasts."
limitations: ["Model form and filtering equations do not establish forecast accuracy or financial usefulness.", "The source note's Grade 2/10 assessments are claim-scoped methodological relevance, not evidence of market forecast performance."]
unknowns: []
relations: []
definition: "ARIMA represents observed dependence through autoregression, differencing, and moving-average innovations, while a state-space model represents observations conditional on latent states and updates estimates sequentially. Differencing addresses stochastic trends and stationarity assumptions; filtering estimates the current latent state from information available through the current observation; smoothing conditions a historical state estimate on later observations."
assumptions: ["ARIMA differencing order and autoregressive/moving-average orders are modeling choices requiring diagnostic assessment; differencing can discard long-run information or mistake a structural break for a unit root.", "The stated Kalman recursions assume a linear state/observation system with specified covariance matrices; exact Gaussian likelihood and Gaussian interval interpretations require Gaussian disturbances.", "Filtering at time t uses only observations and parameters available under the declared information set through t; full-sample smoothing uses later observations and is retrospective."]
exclusions: ["A filtered latent state is not automatically a point-in-time feature unless every input, parameter estimate, release vintage, receipt time, and processing time was available by the decision cutoff.", "Smoothing is not a valid substitute for filtering in historical real-time forecasts or trading features.", "An innovation or a well-fitting model alone is not evidence of predictive advantage, calibrated intervals, or tradability."]
---
# ARIMA differencing and real-time state-space filtering

ARIMA models forecast observed dependence:

\\\\[
\\\\phi(B)(1-B)^d y_t=c+\\\\theta(B)\\\\epsilon_t.
\\\\]

Here differencing order \\(d\\) is intended to make the modeled series sufficiently stationary for the chosen ARMA dynamics; it is not interchangeable with removing a deterministic trend, and excessive differencing can remove meaningful low-frequency structure. Breaks can also resemble unit roots, while short samples make order selection fragile.

State-space models distinguish noisy observations from latent dynamics:

\\[
y_t=Z_t\\alpha_t+\\varepsilon_t,\\qquad \\alpha_{t+1}=T_t\\alpha_t+R_t\\eta_t.
\\]

Given prior state mean \\(a_t\\) and covariance \\(P_t\\), the observation innovation and its variance are

\\[
v_t=y_t-Z_ta_t,\\qquad F_t=Z_tP_tZ_t'+H_t,
\\]

and the Kalman gain and filtered state are

\\[
K_t=P_tZ_t'F_t^{-1},\\qquad a_{t|t}=a_t+K_tv_t.
\\]

Filtering incorporates observations only through t. Smoothing estimates a historical state using later observations and is therefore retrospective. Missing observations may omit measurement updates when missingness is ignorable under the model; state-dependent missingness needs its own model. Near-zero state variance can weaken identification and make likelihood optimization sensitive to initialization. Non-Gaussian tails undermine Gaussian interval interpretations.

For an illustrative local linear trend, let \\(\\alpha_t=(\\mu_t,\\nu_t)'\\) denote level and slope, \\(Z=(1,0)\\), and

\\[
T=\\begin{pmatrix}1&1\\\\0&1\\end{pmatrix}.
\\]

A noisy daily macro-surprise index can be modeled as an observation of \\(\\mu_t\\). Level, slope, and measurement variances are estimated on training data; each state update is then performed only when its corresponding release becomes available. Greater measurement noise relative to state noise yields a smaller gain and a smoother level estimate. Any historical feature must use the filtered state and the parameter estimates that were actually available at its decision time, not a full-sample smoothed state.

Real-time observations have multiple clocks: reference period, first publication, release/vintage revision, local receipt, processing/feature-ready time, and decision cutoff. A reference date alone does not establish availability. A release-aware evaluation must join the vintage known at each origin and expose the feature only after its documented receipt and processing times. Filtering is sequential conditional on the supplied information set; it does not repair a retrospectively revised input series.

The source note grades the FPP ARIMA chapter **2/10** for the bounded claim about ARIMA construction, differencing, order selection, and diagnostics; it was directly checked, is a living open textbook accessed 2026-10-18, and does not evidence financial forecast performance. The official statsmodels local-linear-trend example is graded **2/10** for the bounded implementation-form claim; the stable documentation page was directly checked 2026-10-18, but is an implementation example rather than independent evidence of a market signal. These grades are retained as source-note assessments, not upgraded evidence or forecast results.

Navigation: [[ARIMA and Kalman filtering in real time]] · [[Records/Econometrics/method-366c4e07-f91b-46ea-8bcf-65c82df0e71a]]
