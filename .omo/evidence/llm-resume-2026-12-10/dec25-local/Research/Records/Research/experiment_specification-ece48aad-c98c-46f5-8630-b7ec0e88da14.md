---
schema_version: "1"
record_id: "experiment_specification-ece48aad-c98c-46f5-8630-b7ec0e88da14"
record_type: "experiment_specification"
title: "Simulation protocol for the correlation-search winner's curse"
status: "draft"
created_at: "2026-10-28T00:00:00Z"
updated_at: "2026-10-28T00:00:00Z"
curator: "project author via OmO"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Project-authored proposed simulation protocol based on the preserved Exercise 1; contains no external observations or results."
scope: "Draft, unexecuted synthetic experiment testing maximum-correlation selection under a zero-correlation null; not a market backtest."
limitations: ["Feature-count grid, sample sizes, replicate count, generator parameters, seed policy, software versions, code digest, and uncertainty implementation are not frozen.","Synthetic Gaussian results do not establish real-market bias magnitude; dependence extensions require separately registered generators and adequacy checks."]
unknowns: []
relations: ["tests|hypothesis-7bdc39c0-7c1d-45f5-9e82-b86ab0b5e906@sha256:3a40c957b43416d9305bf789732768a30a8cc8925465e9084f3b64b3178a4605"]
specification_state: "draft"
estimand_universe: "Across independent simulation replicates, estimate mean absolute selected training correlation by feature count, its difference between largest and smallest registered counts, independent test correlation for the selected feature, and empirical coverage of prespecified naive versus selection-aware intervals under each registered data-generating scenario."
baseline: "Population correlation zero and one candidate feature, using the same sample sizes, generator, replicate policy, and metrics. Compare against the unselected feature distribution and report the selected-feature test result separately."
chronological_splits: "For each replicate generate mutually independent training and test samples from the same frozen zero-correlation generator; select using training only and evaluate the selected feature once on test. No row, random stream state, or outcome-derived parameter may cross from training selection into test generation or evaluation."
dependence_controls: "Primary scenario uses independent observations and independent features with independent target. Predeclare separate autocorrelated-observation and correlated-feature scenarios, including exact covariance/generator parameters. Estimate effective search behavior only within each scenario; do not pool unlike generators."
selection_controls: "Freeze the full feature-count grid, distributions, replicate count, selection criterion, tie handling, all metrics and interval procedures before execution. Preserve every feature count, replicate, failed run and null. No unregistered grid expansion, seed replacement, generator tuning, or selective reporting after results are seen."
exposure_history: ["The source Exercise 1 describes the educational design but records no outcomes. Prior external exposure to related simulations is unknown and must be disclosed before freezing the protocol.","No simulation, model selection, result inspection, or holdout access occurred for this migration."]
holdout_policy: "Treat the independent test sample as a one-use evaluation within each replicate. Do not use test correlations to change the generator, feature-count grid, selection rule, or interval procedure. Any inspected result-driven redesign requires a new protocol revision and fresh independently generated samples."
parameters: "Candidate metrics are absolute selected training correlation, signed and absolute test correlation of the selected feature, their replicate-level distributions by feature count, and empirical coverage of conventional single-test and selection-aware intervals. Exact grid, n_train, n_test, replicate count, generator parameters, RNG/software versions, seed policy, tie rule, interval algorithms, and code/environment digests must be specified in an immutable run manifest before execution; all are currently unresolved."
costs: "No financial trading costs apply to synthetic data. Record compute use, runtime, and resource limits. If external market data is introduced in a new revision, assess licensing and storage/analysis/output rights and include realistic fees, bid/ask, slippage, latency, and capacity before making any performance claim."
uncertainty_method: "Pre-register replicate-level uncertainty intervals for metric means and their feature-count contrast; report Monte Carlo standard errors and coverage estimates with uncertainty. Select replicate count and interval construction before running based on a documented precision target. In dependent scenarios, use an interval procedure matched to the registered generator and report calibration; underpowered or miscalibrated results are inconclusive."
falsifier_equivalence: "For the primary registered independent Gaussian scenario, a replicate-level upper confidence bound at or below zero for the largest-minus-smallest feature-count contrast in mean absolute selected training correlation falsifies the predicted increase for that grid. A bound crossing zero is inconclusive. Independent test signed correlation should remain compatible with zero; a material displacement requires code/RNG/leakage audit. No equivalence-to-zero claim is made without a separately justified margin and adequate precision."
decision_gates: ["Design gate: freeze generator, parameters, sample sizes, feature counts, replicate count, metrics, uncertainty procedures, seed/RNG policy, code/environment digests and precision target.","Rights gate: synthetic generation is the planned input; resolve rights for any later external inputs and for storing or sharing generated outputs before substituting them.","Integrity gate: verify train/test independence, reproducible RNG policy, deterministic selection/ties, complete replicate ledger and null/failed-run retention.","Interpretation gate: report results only for registered generators; distinguish expected selection optimism from any claim about markets or trading performance."]
stopping_monitoring: "Do not execute until the design and rights gates pass and the run manifest pins all generator, code, environment, RNG, metric and uncertainty revisions. Stop for leakage, generator mismatch, seed reuse, missing replicate records or post-result redesign; preserve the failed/null run and restart only under a new pinned revision with fresh samples. No execution, empirical result, strategy approval or validated-edge status is asserted."
revision_id: "sha256:f9c4fd1168b3a24a792191143d22ec49ba96d15544fcfb4866cd742c0c61d10c"
---
# Simulation protocol for the correlation-search winner's curse

This draft `tests` the exact hypothesis revision pinned above. It proposes independent synthetic training and test samples, training-only selection of the largest absolute correlation, and a one-use independent test evaluation. The numerical grid, generator parameters, replicate count, interval code, RNG policy, and implementation digest are not yet frozen, so this is not an executable or executed specification.

The primary independent Gaussian null and any autocorrelation or feature-dependence extensions must remain separately identified. Report every registered feature count and replicate, including failures and null outcomes. A selected in-sample correlation is not a market signal, and synthetic experiment results cannot be promoted into evidence of tradable returns without a separate rights-reviewed, point-in-time market study.

Allocating overview: [[Research/Research exercises]].
