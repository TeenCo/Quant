---
schema_version: "1"
record_id: "concept-ed37dd8e-f8aa-40bf-bf87-95b897d7bd47"
record_type: "concept"
revision_id: "sha256:a26bde46ee45ff5ee2aaca6a2911191cbd7b9fc256871c03fbb1f3b1a3827d1e"
title: "Statistical edge and its evidence ladder"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "LLM research library migration task 10"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original workspace-authored definition and policy synthesized from Research/Edge validation.md; no third-party paper text or market observations reproduced."
scope: "Reusable definition and evidence requirements for a conditional market advantage; no particular instrument, sample, venue or strategy is evaluated."
limitations: ["This policy is not an empirical edge claim, measured result or human approval.","Each application requires named instruments, venue, decision clocks, sample, rights, costs and capacity; none is established by this definition.","The evidence ladder is not a universal numerical significance threshold."]
unknowns: []
relations: []
definition: "An edge is a conditional advantage observable using information available at a decision time that remains economically useful after uncertainty, risk and implementation costs; statistical significance alone is insufficient."
assumptions: ["Information used at a decision is actually available then, with data lineage and revisions preserved.","Predictive evidence is assessed with uncertainty appropriate to dependence, selection and the search history.","Economic usefulness is conditional on realistic execution, scale, robustness and persistence rather than an in-sample statistic."]
exclusions: ["A selected high t-statistic, interesting correlation or economic story alone is not an edge.","Catalog metadata, data access, successful software execution and source grades do not establish strategy performance.","This definition supplies no implemented experiment, observed run or validated_edge status."]
---
# Statistical edge and its evidence ladder

## Definition and provenance

Synthesized from [[Edge validation]], especially Evidence ladder and Evidence versus interesting leads. The original remains the lossless overview. This record defines requirements; it does not report that a candidate has met them.

## Evidence ladder

1. **Data validity:** point-in-time availability, clean timestamps, correct universe, source lineage, and no accidental future information.
2. **Predictive evidence:** a pre-specified relationship survives dependence-aware uncertainty estimation and correction for the number of attempted ideas.
3. **Robustness:** the result is not driven by a few dates, instruments, parameter values, or a single convenient dataset definition.
4. **Economic plausibility:** a mechanism explains why the pattern may exist and why it may persist, while explicit alternative explanations are considered.
5. **Tradability:** realistic execution and costs leave a useful expected value at the required horizon and capacity.
6. **Persistence:** walk-forward or prospective performance shows manageable regime sensitivity and edge decay.

An obscure or surprising correlation may direct valuable research. It remains a lead until independently validated, especially after a search across many unrelated variables. Preserve its originating story/source grade, pre-specified test and explicit invalidation conditions in an experiment ledger.

## Significance is conditional on the search

A single-test threshold assumes the hypothesis was specified independently of the same data. Searching assets, features, labels, lags, parameters and model classes selects the best of many noisy estimates. Trials are correlated and their effective count may be hard to reconstruct. A search ledger and selection/dependence-aware methods are required; `t > 2` is not a universal pass rule.

## Source context and boundaries

[[Sources/Harvey Liu Zhu 2016]] locates the 2016 *Review of Financial Studies* 29(1), pp. 5-68, DOI `10.1093/rfs/hhv059`, and NBER Working Paper 20592 (October 2014). Its existing Grade 2 is scoped to factor-mining/multiple-testing methodology, with publication age, trial-count assumptions and factor-literature applicability caveats.

[[Sources/Novy-Marx 2015]] locates NBER Working Paper 21329 (July 2015), DOI `10.3386/w21329`. Its existing Grade 2 concerns signal-selection/combination bias in a particular methodological setting, not a universal correction or evidence of current net returns. Both grades are inherited source-note assessments (1 strongest, 10 weakest), not new typed evidence assessments or a grade for this concept. Only local summaries were inspected here; no fresh paper review, replication or independent empirical verification is asserted.

## Applicable method and navigation

Use [[method-563a3a89-630c-4849-afdd-c6789379b2d2|Statistical edge validation procedure]] to operationalize these requirements. This is navigation, not a reverse typed dependency or an approval. See [[Statistical inference for trading]], [[Statistical testing pitfalls]], [[Economics-to-market hypotheses]], [[Overfitting controls]], [[Research workflow]], [[ML validation]], [[Market microstructure]], [[Forecast value and decision mapping]], [[Execution cost validation protocol]], and [[Edge decay and prospective monitoring]].
