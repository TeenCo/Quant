---
schema_version: "1"
record_id: "hypothesis-8686dbcf-b5e3-43ae-b168-eebd801bb4d4"
record_type: "hypothesis"
title: "Proposed FX CIP residual exceedance diagnostic"
status: "draft"
created_at: "2026-10-25T00:00:00Z"
updated_at: "2026-10-25T16:33:38Z"
curator: "OmO migration task 13; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original authored synthesis of the existing vault note; external works linked only, with no copied source text or market rows."
scope: "FX carry and covered parity definitions and a proposed matched executable-quote diagnostic; no trading or causal finding."
limitations: ["Textbook parity excludes basis and institutional frictions; no market observations, external-source review, execution, or empirical validation is supplied."]
unknowns: []
relations: ["derived_from|concept-3801e47d-5a04-4bb2-851d-a17b911c0986@sha256:91dc84d0fbe567cad466744e22ccc64aa58c266e745f5ec5acfaecd5adfe0a8f","uses|method-625c8e81-fb60-4505-9e12-d5e4e2028600@sha256:2292352bdcb40e0a06b2182affe70961ce0b7d4247adfc4d07baa6e02841decc"]
research_stage: "proposed"
mechanism: "Matched-value-date parity is an accounting benchmark; remaining descriptive residuals may reflect basis and funding/collateral, credit or balance-sheet restrictions. No causal decomposition is asserted."
prediction: "For a single preselected liquid deliverable pair and tenor, positive cost-adjusted executable-side residual exceedances will recur on more than one nonadjacent out-of-sample trading day under the frozen quote-validity and size rules. This is a diagnostic research lead, not an alpha claim."
universe: "One liquid deliverable currency pair and one tenor selected before outcome inspection; pair, dealer/venue set, historical identifiers and dated sample remain to be frozen. USD/JPY arithmetic is illustrative, not an observed sample. NDFs excluded from this initial test."
decision_rule_time: "At each prespecified sampling cutoff, compare synchronized valid executable quotes and accessible funding inputs already received and feature-ready; freeze matching tolerance and expiry rules before holdout access."
horizon: "Contemporaneous quote/value-date parity comparison over the chosen forward tenor; persistence assessed across nonadjacent trading days, not a forecast or holding-period return."
target_estimand: "Descriptive frequency and signed magnitude of executable forward versus side-specific synthetic bounds after combined spreads and additional costs, plus day-level recurrence in the fixed out-of-sample window."
baseline: "No residual beyond the executable synthetic interval plus incremental costs; no-trade is the decision baseline, not a strategy benchmark return."
falsifier: "Under adequate eligible coverage in the frozen out-of-sample window, absence of a pair of nonadjacent trading days each with a surviving positive adjusted exceedance falsifies the stated recurrence prediction. This includes zero positive-event days, one positive-event day, or exactly two adjacent positive-event days. Apparent exceedances removed by matched dates or full costs do not count as positive events. Inadequate eligible coverage is inconclusive, not refutation."
data_requirements: ["Permissioned point-in-time spot/forward executable bid/ask with sizes, venue/dealer and lifetime; accessible borrowing/lending funding or justified OIS inputs with rate conventions and collateral.","Exact dataset/variable revisions, historical coverage, QC and rights must be established before a frozen experiment; no such data or execution is supplied here.","Vintage calendars, holidays, value dates, swap-point scaling, fees, funding/margin/roll costs and all event/publication/receipt/processing/decision clocks."]
availability_constraints: "Separate reference/value, event, publication, receipt, processing/feature-ready and decision clocks. Preserve timezone/DST and quote validity; admit only inputs known and usable at cutoff. Missing historical availability blocks admission, and revised rates/calendars cannot silently replace then-known vintages."
cost_capacity: "Require actual bid/ask and quote size, lending/borrowing access, fees, latency/slippage, collateral/margin and funding/roll charges, credit/capital and capacity restrictions. An unpriced material cost blocks executable interpretation; no deployable capacity is claimed."
validation_design: "Before execution freeze pair/tenor, dates, sampling schedule, matching tolerance, size/cost rules, recurrence threshold and minimum eligible coverage in an experiment specification. Use chronological development then untouched holdout; preserve all trial/exposure history. Aggregate dependence by day and roll episode with a prespecified uncertainty method, account for tested variants/multiplicity and require independent replication before broader interpretation."
stop_rules: ["Do not execute until rights, acquired coverage, QC, exact revisions and all availability/cost requirements pass review.","Quarantine inconsistent quotes, clocks or dates; missing material costs or insufficient frozen minimum coverage makes the study inconclusive.","Reject apparent violations that disappear with matched value dates or costs; no alpha or causal label follows even if descriptive recurrence survives.","Record every variant and result exposure; changing thresholds after holdout inspection requires a new exposed specification.","Stop if historical dealer and feed eligibility or discontinued coverage cannot be audited; report failed access and missing quotes."]
revision_id: "sha256:772dfd939fd7ed376a1a9af7f8609d980902ad21d9afa7ff1d52abbb0285fe7e"
---
# Proposed FX CIP residual exceedance diagnostic

## Origin and bounded prediction

This proposed lead extracts the falsifiable exercise in [[FX carry and forward parity]]. The pinned concept supplies quote convention and parity; the pinned method supplies the planned executable-side and clock audit. Neither relation is evidence for recurrence. No results have been calculated or inspected in this migration, and no run, evidence assessment or approval is created.

The exercise asks whether CIP residuals exceed combined executable spreads persistently out of sample. Here persistence is prespecified as recurrence on more than one nonadjacent day; positive means strictly outside the side-specific executable interval after additional costs, not a midpoint minus textbook fair value. A frozen specification must still supply dates, quote tolerance, sampling, minimum coverage and uncertainty details before execution. Those missing choices keep the research stage proposed; they are not permission to optimize after observing results.

The baseline is containment within executable bounds and costs. If all exceedances vanish after synchronization, matched value dates or costs, reject the apparent violation. Persistent residuals would only warrant further diagnostic investigation of basis and market constraints. They establish neither causal parity failure nor profitable implementation. Under adequate eligible coverage, absence of a nonadjacent positive-event trading-day pair contradicts this bounded prediction, including zero positive-event days, one positive-event day, or exactly two adjacent positive-event days. Unavailable data, inadequate eligible coverage or unpriced costs leave it inconclusive.

## Settlement and source boundaries

Retain New York-close and historical DST rules, rollover timestamps, broken dates, Wednesday/holiday multi-day rolls, rate-source/tenor/day-count/compounding and calendar vintages. NDFs remain excluded: a later separate design must identify fixing source/date/time and cash settlement date/currency, not relabel them as deliverable forwards. OTC and official reference rates are not executable replacements.

The original overview retains the BIS 2022 market-structure survey, BIS 2016 period/currency-specific CIP analysis and ECB nontransaction reference-rate leads with their URLs and scoped grades. They motivate context, not empirical support for this prediction; no external source was newly reviewed.
