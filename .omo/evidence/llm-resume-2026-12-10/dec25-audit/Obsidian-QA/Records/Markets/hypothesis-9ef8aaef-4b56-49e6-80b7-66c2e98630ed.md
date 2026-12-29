---
schema_version: "1"
record_id: "hypothesis-9ef8aaef-4b56-49e6-80b7-66c2e98630ed"
record_type: "hypothesis"
title: "Proposed depth imbalance robustness test"
status: "draft"
created_at: "2026-12-10T00:00:00Z"
updated_at: "2026-12-10T00:00:00Z"
curator: "Markets migration; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original vault synthesis only; no permission for underlying records, retention or redistribution is implied."
scope: "Shared market reference; no market data acquired or empirical test performed."
limitations: ["Source links are research leads, not newly reviewed evidence."]
unknowns: []
relations: ["derived_from|concept-fe2f62c6-6cde-43d3-920e-bf39a4bb582f@sha256:d4f8d33012438ab03b9310a82b56dfb27f05c040d45bd422d63ed961808a359d","uses|method-85316cff-ee43-44dc-af81-02b6474047be@sha256:9490a90e21f3f12f532f0ce514fa0907de477eaea4fb2aa8ef3026e9f1c14a64"]
research_stage: "proposed"
mechanism: "Verify venue, feed version, message semantics, resets and corrections. Hidden/auction interest may be absent; no global queue or consolidated NBBO follows from one venue. Coarse clocks or ties do not establish sequence."
prediction: "A fixed depth imbalance feature improves short-horizon prediction over spread/depth controls and survives plausible receive-clock perturbation."
universe: "Preselect dated feeds, instruments and trading phases. Retain discontinued listings, outages and invalid post-gap states in coverage; test out of time and across predeclared venues separately."
decision_rule_time: "Separate exchange event, vendor, bar-open/close, receive and feature-ready clocks. Earliest action is after usable receipt and processing plus compute/route latency; perturb clock alignment conservatively."
horizon: "Frozen horizon after eligible latency"
target_estimand: "Holdout incremental forecast loss with latency sensitivity; executable net value reported separately"
baseline: "Lagged midpoint, spread and depth baseline"
falsifier: "No meaningful improvement, loss under plausible delays or disagreement across healthy feed segments contradicts the relevant proposal; invalid state is excluded, not imputed."
data_requirements: ["Permissioned historical feed, snapshots, rule versions, independently measured clock bounds and feasible execution data."]
availability_constraints: "Only then-known versions available by the stated cutoff are eligible; unknown availability or rights block use."
cost_capacity: "Use bid/ask and feasible size, latency and queue/cost sensitivity. Do not infer cross-venue lead-lag from unaligned clocks."
validation_design: "Freeze universe, horizon, coverage threshold, meaningful effect and dependence-aware uncertainty before a chronological untouched holdout. Log variants and exposures; retain nulls and seek later replication."
stop_rules: ["Stop if permission, coverage, chronology or required inputs cannot be shown. No positive edge or approval is implied."]
revision_id: "sha256:21ac21e9f69a386a0fa68042430ff7ff0b6d70cce2dba08077c21352d2fe1b8f"
---
# Proposed depth imbalance robustness test

Unexecuted research lead from [[Markets/Order book data and event-time reconstruction]]. The concept and written method pins are design dependencies, not empirical evidence. No sample or effect has been observed.
