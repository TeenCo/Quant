---
schema_version: "1"
record_id: "concept-a97eb6b3-fba7-4244-9e34-ff267ca00dd8"
record_type: "concept"
title: "Price formation and executable liquidity"
status: "draft"
created_at: "2026-12-10T00:00:00Z"
updated_at: "2026-12-10T00:00:00Z"
curator: "Markets migration; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original vault synthesis only; no permission for underlying records, retention or redistribution is implied."
scope: "Shared market reference; no market data acquired or empirical test performed."
limitations: ["Source links are research leads, not newly reviewed evidence."]
unknowns: []
relations: []
definition: "Microstructure links prices and fills to market design and order flow. The inside spread is ask minus bid; the midpoint is a reference. A market order may walk depth and a passive order may not fill or may fill selectively."
assumptions: ["Verify dated matching/priority, tick, sessions, halts, auctions, fragmentation, dark/hidden interest, short-sale, margin and funding rules. Temporary versus persistent impact depends on horizon and benchmark."]
exclusions: ["A touch is not a fill; displayed depth is not hidden or cross-venue liquidity. Rebates conditional on fill do not offset adverse selection automatically."]
revision_id: "sha256:426f9653adc9bfa203f6963bd50ef0df5dffdcc5b341d9a30f0f0670b9eae03b"
---
# Price formation and executable liquidity

Source and full context: [[Markets/Market microstructure]].

A touch is not a fill; displayed depth is not hidden or cross-venue liquidity. Rebates conditional on fill do not offset adverse selection automatically.
