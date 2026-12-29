---
schema_version: "1"
record_id: "concept-79958b7f-0710-4d78-ad9f-ecb8b797b8ba"
record_type: "concept"
title: "Corporate-action return arithmetic and distinct equity event clocks"
status: "draft"
created_at: "2026-10-29T00:00:00Z"
updated_at: "2026-10-29T00:00:00Z"
curator: "OmO wave3 task 13; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original authored synthesis of the existing vault note; no copied external source text or market rows. Underlying data rights are not granted by this record."
scope: "Equity corporate-action arithmetic and point-in-time filing-event research; no observed alpha."
limitations: ["No data acquired, external source newly reviewed, experiment executed or empirical support established."]
unknowns: []
relations: []
definition: "Corporate-action economics and information availability are distinct: announcement, ex/effective, record and payable dates describe different events; filing acceptance, public dissemination, vendor ingestion, local receipt, feature-ready and strategy decision times describe different availability stages. Cash-dividend simple total return is (P1-P0+D)/P0; a k-for-one split gives q_new=k*q and P_new=P/k, preserving value absent market movement."
assumptions: ["Match stable issuer and security identifiers, currency, share units and point-in-time universe membership; retain delisted securities and merger consideration.","State distribution entitlement and reinvestment convention; spin-offs, rights, mergers and special distributions require event-specific terms.","Declare timezone, UTC conversion, DST, exchange calendar, halt and auction/session state. EDGAR acceptance is only a public-availability proxy, not guaranteed dissemination or execution."]
exclusions: ["Fiscal period end is not filing release time; a vendor action date is not necessarily announcement time.","No causal identification, predictive effect, executable return or permission to reuse provider data is established."]
revision_id: "sha256:9139e4affaee95893a14284b25cdfcd6604c4b6a2416413c4cf2a791cf7fd49f"
---
# Corporate-action return arithmetic and distinct equity event clocks

## Arithmetic and timing example

In the source note's hypothetical example, P0=$50, D=$1 and ex-date P1=$49.20 give price return -1.6% and simple total return (49.20-50+1)/50=0.4%. This is illustrative arithmetic, not an observation. An announcement after close cannot explain that earlier close. Split adjustment must keep share, price and EPS units consistent; future-known adjustments must not enter earlier decisions.

## Identity, provenance and rights

Extracted from [[Corporate actions and filing event clocks]], retaining its [[Equities]], [[ETFs]] and [[Financial data source directory]] context. That overview retains SEC EDGAR, SEC XBRL and Nasdaq corporate-action source leads and their scoped assessments; none has been newly reviewed here. Official metadata is not a complete survivor-free history or an execution guarantee. Linkage must preserve issuer/security mapping history, delistings, successor identity and merger consideration rather than silently following surviving tickers. Public access does not establish retention, redistribution or external-model rights for filing, XBRL, action or quote products.
