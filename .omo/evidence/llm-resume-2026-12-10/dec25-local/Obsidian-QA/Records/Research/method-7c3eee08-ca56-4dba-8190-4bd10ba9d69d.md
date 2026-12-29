---
schema_version: "1"
record_id: "method-7c3eee08-ca56-4dba-8190-4bd10ba9d69d"
record_type: "method"
revision_id: "sha256:28e0e8e55ca9d91899210e3832ab9f3d033a1d0e9680da2322d285071a869b2b"
title: "Predeclared alternative-data negative-control and PIT design"
status: "draft"
created_at: "2026-10-27T00:00:00Z"
updated_at: "2026-10-27T00:00:00Z"
curator: "LLM research library migration task 10"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Workspace-authored synthesis of the linked source note; external works are referenced, not reproduced. No provider data rights are granted."
scope: "Unimplemented and unexecuted procedure for diagnosing measurement, confounding and availability problems before interpreting a proxy-outcome association."
limitations: ["No data, market outcome, control, threshold or test dates have been selected; a later frozen specification must supply these before outcome exposure.","No empirical outcome, independent validation, causal identification or trading performance is established."]
unknowns: ["implementation_locator|not_applicable|No implementation is registered; this is an unexecuted procedure requiring a frozen design before testing."]
relations: ["uses|concept-932c7bf2-783b-4ec5-9ef7-25e94acb36cb@sha256:2a338f56d9c0e733e1dc480d15e2f0ec805ba266c8b62e30e7ff0460536254ed"]
objective: "Evaluate whether a proxy-outcome association survives predeclared negative controls, coverage diagnostics, independent measurement and a point-in-time information constraint; distinguish diagnostic failure from an inconclusive null."
inputs: ["A named latent construct, proxy and independently justified reference measurement or independent proxy, with collection dependence disclosed.","Coverage and selection history, identifiers, duplicates, missingness meanings, rights and permitted-use basis for exact source vintages.","Reference/event, publication, receipt, processing/feature-ready and decision clocks with timezone, precision, release vintage and revision history.","A frozen design naming one market outcome, one negative-control outcome, placebo period, publication/receipt lag, baseline, estimand, effect scale, tolerances, chronological holdout, uncertainty and search-family controls."]
outputs: ["A version-pinned diagnostic ledger covering eligibility, exclusions, coverage changes, control validity and independent measurement limitations.","If later executed: target and control effects with uncertainty, placebo and lag comparisons, all trials, nulls, failed runs and falsifier decisions; no results are supplied here."]
assumptions: ["The negative-control outcome shares the suspected bias path but not the proposed mechanism; document why before testing.","Historical vintages and actual availability clocks can be established; unknown availability cannot be assumed favorable.","Chronological splits and dependence-aware uncertainty match the chosen horizon, overlapping labels and sampling units."]
steps: ["Register mechanism, construct, estimand, universe, outcome, negative-control exclusion argument and placebo timestamps before outcome exposure; log prior exposures and every attempted control.","Document rights, coverage changes, platform share, duplicates, missingness and independent-source dependence; halt the affected test if permission or required measurement history is unresolved.","Freeze exact input revisions, lag, decision cutoff, baseline, effect-scale comparability, minimum meaningful target effect, control tolerance, similarity/equivalence margin, coverage-alignment rule, splits and uncertainty before touching the holdout.","Build vintage-aware inputs eligible only when publication, receipt and processing/feature-ready constraints are all satisfied by the decision cutoff; quarantine ambiguous clocks and backfills. Fit transforms on training data only.","Test target, control and placebo in the untouched chronological period using the frozen procedure; compare coverage-stable strata, independent proxy and a predeclared conservative lag without selecting the most favorable variant.","Apply the predeclared falsifier and uncertainty rules; retain every null, failed execution, invalid control, exclusion and specification deviation, not just favorable comparisons."]
applicability: "Alternative-data proxy studies where a credible control exclusion, coverage history, authorized inputs and historical availability can be specified; otherwise report blocked or limited scope rather than substitute assumptions."
failure_modes: ["Post hoc control or placebo choice expands the search family.","A supposedly unrelated control shares the proposed mechanism.","Backfill or missingness is coded as zero activity.","Platform or collection growth tracks the market outcome.","Validation reuses the proxy generating source and is misreported as independent.","Reference-date joins, latest revisions or full-sample preprocessing leak future information.","A nonsignificant control is mistaken for evidence of no confounding despite low power."]
validation_checks: ["Verify predeclaration precedes outcome exposure; preserve all searches and deviations.","Audit exact vintage identities, timezones, availability cutoffs, duplicate and missingness rules, coverage changes and rights.","Check the control exclusion and shared-bias rationale; an invalid control makes that diagnostic inconclusive, not a passed test.","Compare target and control on the frozen comparable scale with dependence-aware uncertainty and the specified margins.","Report target and control estimates, uncertainty and independent-proxy dependence even when null or contradictory; separate execution failure from scientific outcome."]
implementation_locator: "not_applicable"
---
# Predeclared alternative-data negative-control and PIT design

This method is proposed, unimplemented and unexecuted. It uses the exact concept revision pinned in `relations`; [[Research/Alternative-data measurement and negative controls]] remains the lossless overview. No dataset is acquired and no QC, PIT fitness or predictive result is asserted.

## Frozen design and falsifier

Before outcome exposure, lock one market outcome, one negative-control outcome, a placebo period and publication/receipt lag. State the construct, mechanism, control exclusion, baseline, horizon, comparable effect scale, minimum meaningful target effect, control tolerance, target-control similarity margin, coverage-alignment criterion, uncertainty method, chronological holdout and selection controls. Numeric thresholds and dates must be supplied by the later experiment specification; they are not inferred from favorable outcomes.

The predeclared mechanism-specific falsifier is a control or placebo effect comparable to the target within the frozen margin, or a target association explained by coverage changes under the frozen alignment rule. Either outcome downgrades the proposed mechanism under this design; it does not establish a different causal mechanism. Failure on an independent proxy or after enforcing the frozen real-time lag defeats that bounded proxy/PIT interpretation, subject to the registered measurement comparability assumptions. Imprecise effects that cannot resolve the margins are inconclusive, not automatic refutation or a control pass.

## Point-in-time and reporting contract

Keep event/reference, publication, receipt, processing/feature-ready and decision clocks distinct. Admit only the exact vintage usable at the cutoff, with explicit timezone and lag; missing clocks block the affected inference. Backfilled history is not contemporaneous data. Record coverage-stable comparisons, duplicate rules and missingness separately from zero activity. An independent proxy needs a separately documented collection process; validating against the same generating source is not independence.

A future execution must retain target, control, placebo, independent-proxy and lag results with uncertainty and trial history, including nulls and contrary findings. Record failed runs with errors, incomplete artifacts and exclusions separately from scientific nulls. Report rights, unavailable vintages, invalid controls and unresolved ground truth as limitations or blocked gates. A successful diagnostic does not establish absence of all confounding, causal identification or net alpha.

## Source context

The overview retains Lipsitch, Tchetgen Tchetgen and Cohen (2010), Negative Controls: A Tool for Detecting Confounding and Bias; Hernan and Robins, Causal Inference: What If; and [[Alternative-data research design]]. This migration reads the local synthesis only, not those external works, and creates no evidence assessment or inherited empirical grade. Related: [[Feature engineering]], [[Data vintage and real-time testing]].
