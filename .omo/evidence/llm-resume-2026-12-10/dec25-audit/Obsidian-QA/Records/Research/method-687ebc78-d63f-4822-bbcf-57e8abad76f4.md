---
schema_version: "1"
record_id: "method-687ebc78-d63f-4822-bbcf-57e8abad76f4"
record_type: "method"
revision_id: "sha256:55fa75ff2dfe49d0490a65832fc5ce8371d2d0a2b6a3641b69ca64f9ba7054a0"
title: "Vintage-aware feature availability and leakage test"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "LLM research library migration task 10"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Workspace-authored procedure synthesized from the linked research note; cited sources are referenced, not reproduced."
scope: "Proposed procedure for evaluating feature eligibility and comparing vintage-aware features with latest-snapshot features under chronological testing; no data source or market is specified."
limitations: ["This method is unexecuted; no dataset, fitness finding, predictive result, or trading conclusion is asserted.","The procedure requires archived vintages and observable publication, receipt, processing, and decision clocks; their availability is not established here."]
relations: ["uses|concept-dc034249-f662-48e8-93ec-12bad9834db1@sha256:d7cf340d4a763a6128afdaaa4d3ae0eb0eae4e3400a289491210d37da939579a"]
objective: "Determine whether each exact feature version was usable by each decision cutoff and test whether an apparent predictive result depends on revised or latest-snapshot information."
inputs: ["Archived release vintages with reference/event time, publication time, receipt time, and revision identifier where available.","Processing latency or feature-ready time, timezone and timestamp precision, transformation/version, fit window, missingness meaning, and decision cutoff.","A frozen model, chronological test design, and next-session-lag comparison."]
outputs: ["Per-decision eligibility disposition for each exact feature version, with the clocks and rule recorded.","A proposed comparison of vintage-aware and latest-snapshot features, repeated with next-session lag; results remain unobserved until executed."]
assumptions: ["Availability clocks describe actual release and local receipt/processing rather than inferred dates.","The feature transformation and model are frozen for the comparison; rolling transforms use only prior observations and fit scaling/imputation within training folds.","Chronological splits preserve time ordering and use only information eligible at each decision."]
steps: ["Preserve reference/event, publication, receipt, feature-ready, and decision times separately, together with timezone, revision ID, transformation/version, fit window, missingness meaning, and eligibility rule.","For each exact vintage, compute earliest availability a = max(p, r) + l and admit it only when a <= decision time t; retain an ambiguous or missing clock as unresolved and do not assume favorable availability.","Construct a vintage-aware series without replacing first releases by later revisions; keep latest-snapshot values as a distinct comparator.","Fit rolling transformations, scaling, and imputation using prior observations and training folds only.","Compare vintage-aware and latest-snapshot features using the frozen model and chronological test; repeat with a next-session lag.","Record the result, uncertainty, limitations, and unresolved clock or archive gaps only after an actual execution."]
applicability: "Use when evaluating historical features whose releases may be revised, arrive after reference time, or incur processing latency, provided required archived vintages and clocks can be established."
failure_modes: ["Date-only joins can move after-close releases into earlier decisions.","Latest revised values can replace first releases and create look-ahead bias.","Full-sample normalization or imputation leaks future distributional information.","Vendor backfill can be mistaken for contemporaneous history.","Ambiguous timestamps can be assigned favorable availability without evidence.","Missing or null values can be mistaken for zero or silently treated as available."]
validation_checks: ["Check clock order, timezone, precision, revision identity, and transformation/version for each tested feature version.","Verify the eligibility cutoff against the exact decision time; reject or quarantine ambiguous availability rather than inferring it.","Audit joins for date-only matching and audit transformations for future observations or full-sample fitting.","Keep vintage-aware and latest-snapshot inputs distinct and preserve chronological split boundaries.","If predictive value appears only in revised/latest data, record that the real-time feature claim fails under this test; do not claim this outcome before execution."]
implementation_locator: "not_applicable"
unknowns: ["implementation_locator|not_applicable|No implementation is registered; this record specifies an unexecuted procedure only."]
---
# Vintage-aware feature availability and leakage test

This is a proposed procedure, not an executed experiment. It does not identify a provider/product, assert that archived vintages or receipt clocks exist, certify data fitness, or report a model result.

## Clock and eligibility contract

Keep reference/event time, publication time, receipt time, processing latency and feature-ready time, and decision time distinct. Record timezone, precision, revision ID, transformation/version, fit window, missingness meaning, and the eligibility rule. For publication time `p`, receipt time `r`, and processing latency `l`, calculate `a = max(p, r) + l`; use the exact feature version only if `a <= t`. Missing or ambiguous timestamps remain unresolved, not favorable defaults.

## Proposed comparison

With archived releases, compare a vintage-aware series with latest-snapshot features under a frozen model and chronological test, then repeat with a next-session lag. Fit rolling transforms from prior observations and fit scaling/imputation within training folds. Audit date-only joins, revisions, backfills, and full-sample fitting.

If predictive value appears only in revised/latest data, the real-time feature claim fails under this design. This is a falsifiable decision rule, not a result: no data have been supplied or tested here.

## Preserved links and source context

Allocating overview: [[Research/Point-in-time feature availability contract]].

The source note retains its three graded source references: FRED observations API documentation (vintage dates), SEC EDGAR API documentation (filing metadata do not establish local receipt latency), and Kaufman et al. (2020), “Leakage in Data Mining” (general leakage guidance, not market-specific evidence). Citation is not evidence that any particular data history is complete or point-in-time usable.
