---
schema_version: "1"
record_id: "concept-9d6e94f9-3b45-466f-a659-eaffb7f47b04"
record_type: "concept"
revision_id: "sha256:8e9e43d0754305e0340437a06915a96f9636312cd452e2bca8d786f8cf931bcb"
title: "Financial feature construction and point-in-time meaning"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "Research library curation"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis from the linked vault note; no third-party text reproduced."
scope: "Reusable meaning and design contract for financial model features, including transformations, units, clocks, missingness, revisions, and economic interpretation."
limitations: ["A candidate feature family or plausible mechanism is not evidence of predictive value or net trading performance.", "Point-in-time availability depends on source-specific publication, receipt, processing, and decision clocks that may remain unknown.", "A transformation's meaning may vary across assets, venues, calendars, and regimes."]
unknowns: []
relations: []
definition: "A feature encodes observations into information a model or decision rule can use; its economic and temporal meaning is as important as its numeric transformation."
assumptions: ["Timezone, calendar, event-time convention, and availability cutoff are declared for each feature version.", "Source time and feature-ready time are distinct when processing latency matters.", "Historical universe, identifier history, revisions, and missingness semantics are preserved rather than inferred from current data."]
exclusions: ["This definition does not assert that any feature is predictive or tradable.", "Executable point-in-time construction and validation are specified separately in the linked method record."]
---
# Financial feature construction and point-in-time meaning

Intellectual origin: [[Research/Feature engineering]]. This record defines reusable feature meaning and design; it does not claim a feature was built, evaluated, or found useful.

## Design questions

- What observation does the feature represent, and what mechanism connects it to the target?
- When was the value first observable to the simulated decision-maker?
- Is it revised, backfilled, restated, adjusted, or subject to publication delay?
- Does aggregation use event time, arrival time, exchange time, or vendor time?
- Is it missing because of data collection, market closure, or an economically meaningful zero?
- Does it encode market access, liquidity, survivorship, or future universe membership inadvertently?

## Meaning and candidate families

Returns, volatility, volume, spreads, order imbalance, yield curves, carry, funding, basis, option-implied moments, calendar events, and macro surprises may all be candidate feature families. Each has distinct units, clocks, market conventions, and transaction-cost relevance. A transformation may change meaning across assets or regimes; normalize only with an explicit interpretation.

For every feature version, record definition/equation, source fields, unit, aggregation window, decision-time availability, time zone, missingness semantics, revision behavior, historical coverage, transformations, fit window, and expected economic mechanism. Store both source time and feature-ready time where processing latency matters. Use a no-feature baseline and ablations to estimate incremental value, but include those choices in trial accounting.

## Transformation semantics

For raw feature \(x_t\), a rolling standardization is \(z_t=(x_t-\hat\mu_{t-1})/\hat\sigma_{t-1}\), where mean/scale use observations strictly available before the decision at \(t\). Choose window, minimum observations, and missing-value policy in advance; handle \(\hat\sigma=0\) explicitly. If a model uses fold-based standardization, fit parameters on training data and apply frozen parameters to validation/test within that fold. A full-sample z-score leaks future distribution information even though it does not use future labels.

Missing can mean unavailable, not applicable, market closed, zero activity, provider outage, or an economically meaningful absence. Do not collapse these into a single numeric zero without justification. Winsorization thresholds and imputation models must be fitted using past/training data; report sensitivity because extreme observations may be valid crash/liquidity events rather than errors.

## Boundaries

Feature-specific source fields, units, coverage, licensing, and historical availability are unresolved until a concrete feature is specified.

Scaling, imputation, winsorization, PCA, and feature selection are fitted within the training fold. Point-in-time joins for fundamentals, macro releases, index membership, corporate actions, and alternative data use the time values became available. Cross-sectional features use the actual historical universe and document delisted/failed firms. Feature-target lead/lag audits and simple controls are necessary for evaluation; application and its validation are covered by [[Records/Research/method-ce5e8180-0756-4441-8208-4942782c713f]].

Related source-note navigation: [[Market data]], [[Data provenance and point-in-time]], [[Survivorship, identifiers and universe]], [[Edge validation]], [[Time series]], [[London Strategic Edge]], [[Research pipelines]], and [[Point-in-time feature availability contract]]. These links are not reviewed source revisions or evidence assessments.
