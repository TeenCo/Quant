---
schema_version: "1"
record_id: "concept-f50c53b7-bf6c-44b7-bd91-394d29ed555c"
record_type: "concept"
title: "Forecast evaluation and comparative accuracy"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T00:00:00Z"
curator: "Research vault curator"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis from the linked vault note; no third-party text reproduced."
scope: "Forecast experiments evaluated on later realizations at declared origins, information cutoffs, horizons, benchmarks, and loss functions."
limitations: ["Definitions and design principles only; no forecast data, empirical comparison, or performance result is supplied."]
unknowns: []
relations: []
definition: "Forecast evaluation is the pre-specified comparison of forecasts generated using only information available at each chronological origin, scored against later realizations under a declared loss and benchmark. Comparative accuracy is sample- and design-specific; it is not by itself evidence of decision value or trading edge."
assumptions: ["Forecasts and features respect the origin-time information cutoff.","Target, horizon, units, evaluation window, missing-data handling, and refit schedule are declared.","Loss differentials have dependence properties compatible with the stated uncertainty procedure."]
exclusions: ["No universal model-superiority claim from one p-value or evaluation sample.","Predictive score improvement does not imply improved net portfolio utility or executable alpha.","A citation or methodological description is not empirical evidence for any candidate forecast."]
revision_id: "sha256:b0fbbe2258f17beabe55e7f046009d2243a480d77763a5ef48526d3516f75803"
---
# Forecast evaluation and comparative accuracy

For origin t, let forecasts be made from information available at that origin and let y_t be the later target. A declared loss L(y_t,f_t) yields a paired loss differential d_t = L_A,t - L_B,t; its sample mean describes relative loss only for the specified target, sample, and protocol.

Origin-time availability is part of the concept: fitting, selection, scaling, and tuning at each origin may use only information then available. Reference date alone does not establish publication, receipt, processing, or decision-time availability.

For positive variance targets, QLIKE conventions such as log(f)+y/f require strictly positive forecasts; exact normalization and implementation must be stated. Forecast score and decision value remain distinct: action utility depends on whether forecasts alter a decision and on turnover, spread, fees, impact, financing, and constraints.

No observed result or effect is asserted.

Original overview: [[Econometrics/Forecast evaluation]]
