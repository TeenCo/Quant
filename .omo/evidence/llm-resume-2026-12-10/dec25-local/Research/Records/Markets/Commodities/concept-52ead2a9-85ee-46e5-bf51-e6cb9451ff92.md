---
schema_version: "1"
status: "draft"
created_at: "2026-10-29T00:00:00Z"
updated_at: "2026-10-29T00:00:00Z"
curator: "OmO wave3 task 13; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original authored synthesis of the existing vault overview; external sources linked only, with no copied source text or market rows. This does not grant rights to future inventory, consensus or exchange data."
scope: "Storable commodity inventory-to-delivery mapping and a proposed calendar-spread event study; no acquired data or empirical result."
limitations: ["Storage, grade, geography and contract delivery constraints prevent universal carry or inventory inference.","No external source review, data acquisition, executable implementation, test execution or alpha evidence is supplied."]
unknowns: []
relations: []
record_id: "concept-52ead2a9-85ee-46e5-bf51-e6cb9451ff92"
record_type: "concept"
title: "Commodity storage, deliverability and calendar-spread mapping"
definition: "For a storable commodity, F(t,T) = S(t) exp[(r+u-y)(T-t)] is a stylized carry benchmark with financing r, storage/insurance u and convenience yield y. Inventory must be mapped by grade, location and delivery month before interpreting a contract curve."
assumptions: ["Spot and forward refer to comparable grade, location, currency and delivery exposure over the same horizon.","Financing, storage access, insurance and physical transport/capacity conditions must be explicit; the benchmark is not a universal law."]
exclusions: ["National inventory is not automatically local deliverable stocks; working and total stocks are not interchangeable.","A curve residual alone does not identify convenience yield, arbitrage, causality or alpha."]
revision_id: "sha256:1c455fa5b9f3bf38382a0ea61080c594e43fa9d05ad2f1d41209a3591ffe1cec"
---
# Commodity storage, deliverability and calendar-spread mapping

## Carry and spread convention

Define the calendar spread as deferred minus nearby in the same currency and contract units; a positive value is contango under that convention. With spot 80, annual financing .04, storage/insurance .02, convenience yield .01 and maturity .5 years, the stylized benchmark is \(80e^{(.04+.02-.01)(.5)}=82.02\). A futures quote of 85 is not certain 2.98 overpricing: quality, location, transport, capacity, delivery options and risk premia can differ. This is illustrative arithmetic, not an observation.

## Physical-to-contract boundary

Identify commodity and grade, facility/geography, inventory definition, unit and delivery region/month. Map the physical series explicitly to the contract's delivery specification with effective dates. Preserve capacity/utilization, flows, imports/exports and pipeline/port constraints; storage may be unavailable even when aggregate stocks look ample. Paper contracts do not establish equivalent physical delivery exposure. Seasonality and weather forecast vintage matter; realized weather is not a then-known forecast.

## Origin and source scope

Synthesis of [[Storage location inventory and curve mapping]], retaining its [[Commodities]], [[Futures]] and [[Alternative data case study - physical supply chain]] context. The overview retains EIA weekly-report and API leads and the CME WTI contract-specification locator with their original claim-scoped grades. Those are leads, not newly reviewed source revisions or support for a local-deliverability or predictive claim. No current schedule, license, specification or data coverage is verified here.
