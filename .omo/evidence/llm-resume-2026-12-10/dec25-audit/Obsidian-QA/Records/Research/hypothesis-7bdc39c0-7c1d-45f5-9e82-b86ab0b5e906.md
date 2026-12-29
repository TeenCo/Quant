---
schema_version: "1"
record_id: "hypothesis-7bdc39c0-7c1d-45f5-9e82-b86ab0b5e906"
record_type: "hypothesis"
title: "Selected maximum correlation under independent noise"
status: "draft"
created_at: "2026-10-28T00:00:00Z"
updated_at: "2026-10-28T00:00:00Z"
curator: "project author via OmO"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original project-authored educational research design synthesized from the preserved Exercise 1; no external text or observations reproduced."
scope: "Unexecuted simulation proposal for independent noise features and an independent return target, with deliberate search over a frozen feature family; no market claim or deployable strategy."
limitations: ["A simulation establishes properties only under its specified data-generating process, not the prevalence or size of bias in market research.","No simulation, empirical study, data acquisition, or result has occurred; dependence extensions are separate predeclared scenarios."]
unknowns: []
relations: []
research_stage: "proposed"
mechanism: "Selecting the largest in-sample absolute correlation from many independent noise features conditions on an extreme statistic, making the selected in-sample association positive in magnitude even though every population correlation is zero. Reusing the selection sample for evaluation therefore creates winner's-curse optimism."
prediction: "For a predeclared grid of feature counts and independent standard-normal feature columns and target, the mean absolute selected training correlation will increase as the number of searched features increases, while the selected feature's independently measured test correlation remains centered near zero. Naive uncertainty that ignores selection will under-cover or overstate evidence under the prespecified dependent-feature scenarios."
universe: "Synthetic observations with zero population feature-target correlations; fixed observation counts, feature distributions, random seeds policy, feature-count grid, and replicate count must be registered before any results are inspected. The independent Gaussian case is primary; autocorrelation and feature dependence are separate labeled extensions."
decision_rule_time: "At each synthetic replicate, compute all candidate correlations on the training sample only, select the feature with largest absolute training correlation using a deterministic tie rule, then evaluate that selected feature once on an independently generated test sample."
horizon: "Not applicable to synthetic independent observations; any autocorrelation scenario must define its generating process and observation ordering before simulation."
target_estimand: "Across replicates, the expected absolute selected training correlation and the expected signed and absolute independent test correlation, by predeclared feature count; separately, empirical coverage of the stated naive and selection-aware uncertainty procedures."
baseline: "Zero population correlation and the unselected single-feature case, with identical sample sizes and generating distributions. Report the full distribution across all features as context; do not treat the maximum as an independent prespecified test."
falsifier: "Under the correctly implemented independent Gaussian primary simulation, if the replicate-level confidence interval for the difference in mean absolute selected training correlation between the largest and smallest predeclared feature counts has upper bound at or below zero, the increasing-optimism prediction is falsified for that registered grid. If the interval crosses zero, the result is inconclusive. A test-correlation mean materially displaced from zero under independent samples triggers an implementation or RNG audit rather than support for an edge."
data_requirements: ["Synthetic data only for the primary exercise; record generator, exact parameters, software/RNG versions, seed-generation policy, and code digest before execution. No market observations are required or authorized by this proposal.","If any external observations are later substituted, document their exact revisions, provenance, rights for storage/analysis/output, coverage, QC, and point-in-time limitations before use; this is a new proposal revision."]
availability_constraints: "No provider clock applies to synthetic data. Generate training and test samples independently after locking the generator and split; do not reuse observations, seeds, or result-dependent generator changes across the evaluation boundary. Preserve generation and evaluation order."
cost_capacity: "No trading-cost claim is made. Report computational cost as replicate count times feature count and observation count; freeze resource limits before execution. Market implementation costs are not applicable and must not be inferred from correlation results."
validation_design: "Register feature-count grid, sample sizes, replicate count, distributions, dependence scenarios, RNG/version policy, selection rule, metrics, intervals, and analysis code before execution. Compare selected training correlation to independent test correlation. In extensions, define feature and target autocorrelation and cross-feature dependence generators in advance; measure their actual effective tests against the prespecified null. Keep all replicates and null/failed results; no tuning to inspected outcomes."
stop_rules: ["Do not execute until generator, parameters, replicate count, code digest, RNG/seed policy, metrics and uncertainty method are fixed and rights for any non-synthetic input/output are resolved.","Stop and audit on train/test leakage, RNG reuse, generator mismatch, or post-result changes; preserve failed runs.","A null or inconclusive result remains a valid educational outcome; this record asserts no empirical result, alpha, or validated edge."]
revision_id: "sha256:3a40c957b43416d9305bf789732768a30a8cc8925465e9084f3b64b3178a4605"
---
# Selected maximum correlation under independent noise

## Origin and status

This draft formalizes Exercise 1 from [[Research exercises]]. It is a proposed simulation about selection and the winner's curse, not evidence about market predictability. It has not been executed.

## Interpretation

The primary null has independent noise features and an independent return target, so every population correlation is zero. The search intentionally selects the largest absolute training correlation; independent test observations expose selection-sample optimism. Autocorrelation and dependent features change the null distribution and effective search size, so each extension needs its own registered generator and uncertainty analysis. A positive in-sample maximum is expected under selection and is not evidence of an edge.

Unknown rights for any future non-synthetic input, unpinned code and runtime, and unexecuted simulation keep this proposal at draft status.
