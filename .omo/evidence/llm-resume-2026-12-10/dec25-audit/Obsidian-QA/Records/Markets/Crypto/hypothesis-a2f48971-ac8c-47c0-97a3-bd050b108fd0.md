---
schema_version: "1"
record_id: "hypothesis-a2f48971-ac8c-47c0-97a3-bd050b108fd0"
record_type: "hypothesis"
title: "Proposed venue-specific funding accounting and implementation test"
status: "draft"
created_at: "2026-10-29T00:00:00Z"
updated_at: "2026-10-29T00:00:00Z"
curator: "OmO wave3 task 13; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original authored synthesis of the existing vault note; no copied external source text, restricted account records or market rows."
scope: "Venue-specific perpetual funding cash-flow accounting, clock reconstruction and a proposed reconciliation exercise; no observed alpha."
limitations: ["No data acquired, external documentation newly reviewed, reconciliation executed or trading capacity established.","Venue rules, permissions, historical coverage and availability require verification before testing."]
unknowns: []
relations: ["derived_from|concept-37ae7044-052b-4c22-826e-aa9ef9549bd5@sha256:c856e6ac59d149cf84cc7cebb759e8adab06876ae705a55035e9e168761239ff","uses|method-f744a84c-587b-44bc-84b1-ac41ee13ca63@sha256:45a4c45f31f7627fc8812326d37c203f8cf66e1c5345d7992ff995d4522d7ebe"]
research_stage: "proposed"
mechanism: "Venue funding transfers follow contract-specific position eligibility, marks, sign, formula and settlement clocks; respecting historical versions should explain recorded cash transfers while avoiding false yield interpretations."
prediction: "For one prospectively specified venue/contract and eligible sample, reconstructed signed transfers should reconcile with independent or account-level cash flows within a frozen currency/rounding tolerance; funding-attributed net basis P&L should equal the matched no-funding accounting control difference after all other components are held fixed."
universe: "One venue/product/version and historical position/settlement sample chosen before outcomes; freeze dates, instrument mappings and membership including delistings, suspensions and outages, not only surviving products or successful transfers."
decision_rule_time: "Freeze holding-window entry/exit and settlement-boundary eligibility in venue time and UTC before testing; only published, received and feature-ready input versions at each decision may drive holdings. Final funding is an outcome unless demonstrably available at the decision."
horizon: "Pre-registered holding windows spanning specified settlement events; interval length and schedule changes follow the historical product rules, not an assumed universal eight-hour cycle."
target_estimand: "Settlement-level signed cash-flow residual and its predeclared aggregate/tolerance coverage; separately attribute net basis P&L difference versus an otherwise identical no-funding accounting control. This is an accounting/implementation estimand, not alpha."
baseline: "Independent/account-level settlement cash flows where permissioned and available; matched positions and costs with only the funding component removed as an attribution control, plus no-trade for any total net P&L report."
falsifier: "With adequate frozen coverage and independent cash-flow comparators, residuals outside the predeclared rounding/currency tolerance or inconsistent funding attribution contradict the reconciliation prediction. Insufficient clocks, coverage, permissions or comparators make the study inconclusive; positive accounting reconciliation cannot establish profitable trading."
data_requirements: ["Permissioned historical positions, independent/account cash flows, predicted and final funding vintages, marks/index rules and venue documentation versions; no such data were acquired in this migration.","Exact dataset/variable revisions with keys, currencies, event/reference, publication, receipt, processing and decision clocks, historical status/identifier mapping, missingness and QC.","Freeze venue/contract, sample dates, holding windows, inclusion rules, residual tolerance, minimum coverage and dependence/uncertainty rule before an experiment specification; permission must cover intended storage, analysis and output destination."]
availability_constraints: "Distinguish reference/accrual, event/settlement, publication, receipt, processing/feature-ready and decision clocks, including precision/timezone and rule-version effective dates. Predicted rates cannot be replaced by later final rates; unknown historical availability blocks decision use."
cost_capacity: "Use executable sides/sizes and feasible non-simultaneous fills; include fees by tier, spread, slippage/impact, latency, funding, basis, financing/borrow, collateral yield and margin, liquidation/ADL, outages and venue credit/withdrawal constraints. Unknown material costs/access block tradability; no positive net return or capacity is presumed."
validation_design: "Before execution freeze a specification with chronological development and untouched later-sample confirmation, holding-window and overlap/dependence controls by settlement/session, residual/coverage thresholds, rounding rules, comparator independence, search/variant ledger and multiplicity controls. Preserve every exposed trial and null/failure; later-sample reconciliation is not independent alpha evidence."
stop_rules: ["Stop before execution if rights, historical rules, usable clocks, status coverage, QC or material costs remain unresolved.","Without permissioned independent/account cash flows, label formula reconstruction only and do not claim successful reconciliation.","Investigate sign, currency, mark, boundary, revision and missingness exceptions under frozen rules; do not tune tolerances or select venues/windows on confirmatory outcomes.","Retain failed fills, outages, delisted products and null/contrary findings; specification changes create an exposed trial.","A successful accounting test permits no validated-edge label, human approval or return claim."]
revision_id: "sha256:915617e8bf8fc647d9eeadcada35b1827971b2f42a04cf2a976b8ad4e766539b"
---
# Proposed venue-specific funding accounting and implementation test

## Proposed exercise and limits

This lead is synthesized from the falsifiable exercise in [[Perpetual funding and venue clocks]]. Its concept and written-method pins are design dependencies, not independent empirical evidence. No venue, contract, sample, tolerance, coverage threshold or confirmatory specification has been frozen, and no reconciliation or performance test has run.

The proposed no-funding control isolates cash-flow attribution; it is not an available instrument or guaranteed economic counterfactual. Reconciliation may pass while net P&L is negative after executable spreads, fees, collateral and financing costs, failed fills and venue constraints. Preserving historical failures and settlement exceptions is necessary to avoid survivorship bias.
