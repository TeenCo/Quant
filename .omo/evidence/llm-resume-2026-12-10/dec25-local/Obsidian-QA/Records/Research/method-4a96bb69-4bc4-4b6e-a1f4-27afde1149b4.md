---
schema_version: "1"
record_id: "method-4a96bb69-4bc4-4b6e-a1f4-27afde1149b4"
record_type: "method"
revision_id: "sha256:0f979d6f2a833f6e1dd4ab4c75d8459ca647aa36a5d0845aaf34fae1b884d981"
title: "Search-aware research controls and trial-accounting procedure"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "LLM research library migration task 10"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original workspace-authored procedure synthesized from Research/Research/Overfitting controls.md; cited readings remain attributed and no third-party text is reproduced."
scope: "Prospective design and review controls for exploratory quantitative searches and confirmatory strategy evaluation; reusable protocol, not an executed experiment."
limitations: ["Effective trial count may be unknown; corrections rely on assumptions and cannot repair incomplete search history.","A procedure cannot establish that a hypothesis has alpha, that data are fit, or that costs and execution assumptions are realistic without evidence.","No selection-aware inference procedure was executed for this migration."]
unknowns: ["implementation_locator|not_applicable|This is a research-design procedure, not an implemented validator or executed analysis."]
relations: ["uses|concept-dcfd23b5-8166-49b6-b274-0786fbb0358e@sha256:7827bb8fad134a7c27626a3c8626af5e28b7ea971471f8ac76153846358fc689"]
objective: "Reduce hidden researcher degrees of freedom, preserve search and holdout exposure history, and evaluate a pre-specified strategy without presenting exploratory selection as confirmatory evidence."
inputs: ["A bounded research question, hypotheses, target definitions, universe, and candidate chronological validation design.","A timestamped ledger covering every trial, including null, negative, failed, and abandoned variants, what was inspected, and whether results informed a later choice.","Data snapshots/vintages, feature and transformation lineage, split definitions, model/rule parameters, and realistic execution assumptions.","Where formal corrections are considered, the declared comparison family and explicit assumptions about dependence and the search process."]
outputs: ["A complete trial and result-exposure history with exploratory versus confirmatory status.","A pre-specified chronological, point-in-time validation plan with holdout access policy and dependence/overlap controls.","A scoped account of which multiplicity or selection procedure applies, its assumptions, and what sources of bias remain unaddressed.","An explicit disposition that does not call a repeatedly inspected holdout untouched and does not infer alpha from procedure completion."]
assumptions: ["The researcher can record variants, observations inspected, and decisions influenced by results as they occur.","Data timing, point-in-time availability, and execution assumptions can be specified and audited for the intended use.","Formal inference is interpreted only within its represented comparison family and assumptions."]
steps: ["Before extensive search, timestamp the hypotheses, target definitions, universe, validation splits, holdout access policy, and planned selection procedure.","For every attempt, record timestamp, hypothesis version, data snapshot/vintage, universe, target/holding period, features, transformations, model/rule, hyperparameters, validation split, execution assumptions, metrics, plots/reports viewed, and whether results informed the next trial; retain null, negative, failed, and abandoned attempts.","Separate exploratory searches from pre-specified confirmatory falsification/robustness checks. An exploratory finding may generate a new hypothesis, but register a fresh test before treating its evaluation as confirmatory.","Use rolling/expanding chronological validation; purge overlapping labels and consider an embargo around split boundaries. Fit transforms only on training data and enforce point-in-time features and versioned macro/fundamental vintages.","Minimize final-holdout reuse. If its results guide threshold, cost, universe, or other design changes, record that exposure and treat it as part of adaptive search; obtain a genuinely independent prospective/unseen evaluation or use a transparent nested/walk-forward design reproducing the complete selection procedure.","Choose uncertainty and multiplicity controls appropriate to dependence and the declared search: examples include HAC errors, time-series-appropriate block bootstrap, appropriate clustering, family-wise error or false-discovery procedures for many pre-specified comparisons, and nested chronological validation for adaptive tuning.","Run sensitivity analyses and seek independent replication on related instruments/data. Include realistic costs and execution constraints before deciding whether an edge survives; monitor decay and drift without retroactively redefining success.","Report assumptions and residual scope limits: dependence controls do not solve researcher selection or structural instability; declared-family multiplicity procedures do not cover unknown/adaptive searches outside that family; nested validation does not fix invalid timestamps, bad fills, or post-result changes to outer data definitions."]
applicability: "Research planning and audit of quantitative model/strategy searches where multiple variants, repeated validation, data dependence, or adaptive holdout exposure can affect reported conclusions."
failure_modes: ["Incomplete trial history makes effective selection and multiplicity unidentifiable.","Treating correlated trials as independent or applying declared-family corrections to unrecorded adaptive search.","Repeatedly inspecting a nominal test period while continuing to call it untouched.","Random folds that mix adjacent or overlapping windows, or transforms using information outside training folds.","Leakage through revised fundamentals, delayed reporting, corporate actions, index membership, timestamp mismatch, or retrospective sample/benchmark choice.","Using dependence-aware errors as if they resolved selection, leakage, nonstationarity, or structural instability.","Treating exploratory significance as confirmatory, or a citation, successful ingestion, robustness check, or procedure as evidence of alpha.","Ignoring realistic fills, costs, liquidity, execution timing, or future market changes."]
validation_checks: ["Confirm the ledger retains all attempted and abandoned variants, observed reports/plots, and result-informed decisions.","Check that hypotheses, targets, splits, selection rules, and holdout policy were recorded before extensive search.","Verify chronological splits, overlap purging/embargo where appropriate, training-only transforms, and point-in-time feature/vintage handling.","For each correction, identify the comparison family and assumptions; explicitly list selection, leakage, instability, or economic risks it does not address.","Check holdout exposure history; any outcome-guided design change disqualifies that period as untouched for the final selected strategy.","Confirm exploratory findings are registered as fresh hypotheses before confirmatory testing, and include independent replication, sensitivity, realistic execution costs, and prospective monitoring where required.","Do not infer an empirical result or automatic alpha from this protocol; record unexecuted steps as plans, not outcomes."]
implementation_locator: "not_applicable"
---
# Search-aware research controls and trial-accounting procedure

## Provenance and status

Migrated from [[Overfitting controls]] sections Controls, Trial accounting protocol, Corrections and their scope, and the reused-holdout example. The revision-pinned `uses` relation identifies [[concept-dcfd23b5-8166-49b6-b274-0786fbb0358e|Research overfitting and selection bias]] as the concept scope.

This record specifies a reusable research procedure. It is **not executed**: no trial ledger was reviewed or created here, no selection-aware inference or nested/walk-forward test was run, no holdout was evaluated, and no strategy result or alpha is established.

## Interpretation

Multiple-testing corrections for many pre-specified comparisons address only the declared family; they do not account for an unknown or adaptive search that the family omits. Nested chronological validation is a possible control for adaptive model tuning, not a fix for invalid timestamps, unrealistic fills, or changing outer definitions after results are seen. Dependence-aware uncertainty estimates, search controls, data integrity, and economic modeling are complementary, not substitutes.

## Reading links

- [[Sources/Harvey Liu Zhu 2016]]
- [[Sources/Novy-Marx 2015]]
- [[Sources/Financial ML field notes]]
- [[Selection-aware inference for strategy search]]
- [[Sources/Carr Lopez de Prado 2014]]
- [[Statistical testing pitfalls]] · [[Edge validation]] · [[Research workflow]] · [[ML validation]]
