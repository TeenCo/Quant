---
schema_version: "1"
status: "draft"
created_at: "2026-10-24T11:50:21Z"
updated_at: "2026-10-24T11:50:21Z"
curator: "OmO research-library migration"
origin: "record_synthesis"
access: "local_only"
rights_basis: "User-directed synthesis of existing workspace notes for retention in this local research vault; no external redistribution permission asserted."
record_id: "concept-7c5be5f8-c23f-4c8a-8e87-eb5d215a48e4"
revision_id: "sha256:1b0b4bc8c8d613749c03d6202bf2454dba9db40d94e877a9a35a4527c94827b4"
record_type: "concept"
title: "Metric geometry and topology of market representations"
scope: "Definitions and interpretation boundaries for distances, manifolds, embeddings, and persistent homology in high-dimensional market-feature or state representations."
limitations: ["Scaling, sample size, noise, dependence and point density affect apparent structure.","This is a conceptual synthesis, not measured predictive or trading evidence.","No dataset, fitted covariance, embedding, or economic regime has been established here."]
unknowns: []
relations: []
definition: "Geometry describes metric-dependent distances, angles, curvature and shape; topology describes properties preserved under continuous deformation, including connectedness and holes. Persistent homology summarizes births and deaths of topological features along a nested filtration. Manifold embeddings preserve selected geometric properties rather than all distances."
assumptions: ["A representation and distance must be specified before interpreting neighborhoods or shape.","For Mahalanobis distance, covariance must be estimable and invertible for the chosen representation; an alternative estimator changes the geometry.","Estimated scaling, covariance and representation parameters must use only the training window when evaluated chronologically."]
exclusions: ["Visual separation is not sufficient identification of economic regimes.","Long persistence is not automatically economic significance or predictive value.","No empirical claim of forecast improvement, profitability or net tradability."]
---
# Metric geometry and topology of market representations

## Definition and boundaries

Euclidean distance is d(x,y) = ||x-y||_2. Coordinates with larger units or scales dominate unless a deliberate scaling rule changes the metric. Mahalanobis distance is sqrt((x-y)^T Sigma^-1 (x-y)); covariance estimation risk grows when dimension is large relative to the available sample. Robust or shrinkage estimation may be considered, but changes neighborhoods and must be trained without future observations.

A filtration expands nested neighborhoods with a scale parameter. Connected components, loops and higher-dimensional voids can appear and disappear; persistence records those lifetimes. Dependence, heavy tails, volatility changes and point density can generate apparent structure without a market mechanism. A manifold-learning algorithm preserves a chosen local or global property; distances on a two-dimensional display need not preserve global distances in the original space.

Possible uses are latent market-state exploration, time-series or correlation-network topology, covariance and portfolio geometry, and distances between distributions. These remain possible applications, not observed successes. The corresponding evaluation procedure is [[Records/Mathematics/method-3117735b-55be-4f4f-a3a3-18137e21d537|Chronological geometry and topology evaluation method]].

## Migration provenance

Synthesized from the complete [[Topology and geometry]] note, especially Metric choice changes the result, Persistent homology as an exploratory tool, and Manifolds and embeddings. The original remains the lossless reference. No external source review or experiment was conducted for this record. Navigation links are not evidence relations.

Related: [[Linear algebra]]; [[Unsupervised learning and regimes]]; [[Feature engineering]]; [[Overfitting controls]]; [[Mathematics]]; [[Alternative data]]; [[Persistent homology for market data]].
