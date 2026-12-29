---
schema_version: "1"
record_id: "concept-10fde8e6-4d23-4781-b25e-0b32cefc1c7d"
record_type: "concept"
title: "Daily leveraged ETF reset and path dependence"
status: "draft"
created_at: "2026-10-30T00:00:00Z"
updated_at: "2026-10-30T00:00:00Z"
curator: "OmO wave3 task 13; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original authored synthesis of the existing vault note; external works linked only, with no copied source text or market rows."
scope: "Daily leveraged ETF target reset, holding-period path dependence and implementation caveats; no observed return, alpha or fund-specific tracking finding."
limitations: ["Idealized leverage arithmetic excludes fund-specific fees, financing, derivatives roll, tracking, distributions and execution effects until they are modeled separately."]
unknowns: []
relations: []
definition: "For daily target leverage L and benchmark daily total returns r_t, idealized pre-friction NAV wealth is the product of (1 + L r_t). Because exposure resets to each next day's NAV, this generally differs from applying L once to the benchmark's compounded holding-period return."
assumptions: ["Benchmark and fund returns use matched closes, sessions, calendars, distributions and total-return conventions.","The stated daily leverage objective and rebalance or valuation timing are known; the idealized product is a mechanism benchmark rather than realized fund performance."]
exclusions: ["No promise of L times an arbitrary multi-day benchmark return.","Path dependence is not itself a forecast, observed fund return, volatility edge or tradable alpha.","Market-price returns include premium or discount and bid/ask effects that are distinct from NAV implementation mechanics."]
revision_id: "sha256:6f40d20272f7f6382fbae4af8c204bf23a7ccc430e3721070df91205a9d96564"
---
# Daily leveraged ETF reset and path dependence

## Mechanism and bounded example

Daily target exposure is reset against changing NAV. If an index rises 10% and then falls 9.0909%, index wealth returns to 1, while an idealized frictionless 2x daily fund becomes 1.20 times 0.818182, or about 0.981818. The approximately 1.82% decline illustrates sequence dependence; it is not an observation or a forecast of actual fund tracking.

## Provenance and limits

Extracted from [[Daily leveraged ETF reset and path dependence]], which retains [[ETFs]], [[Time series]], [[Execution costs and market impact]] and the SEC and FINRA source leads. Their scoped grades are not new evidence assessments. No external page, prospectus, holdings file or return series was reviewed in this migration.
