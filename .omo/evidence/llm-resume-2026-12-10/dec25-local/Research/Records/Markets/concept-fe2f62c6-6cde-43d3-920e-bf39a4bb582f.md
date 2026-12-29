---
schema_version: "1"
record_id: "concept-fe2f62c6-6cde-43d3-920e-bf39a4bb582f"
record_type: "concept"
title: "Order-book feeds and observable state"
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
definition: "Top-of-book captures only inside quotes. Aggregated depth lacks individual queue positions; order-level messages can reconstruct displayed queues subject to historical feed semantics. Snapshots omit intervening events; incremental feeds need a valid seed and sequence."
assumptions: ["Verify venue, feed version, message semantics, resets and corrections. Hidden/auction interest may be absent; no global queue or consolidated NBBO follows from one venue. Coarse clocks or ties do not establish sequence."]
exclusions: ["Vendor compression/filtering changes intensities; stale, locked, crossed or fragmented quotes corrupt signing. Inspect transitions rather than silently deleting them. Retain deterministic logs and original messages only where rights permit."]
revision_id: "sha256:d4f8d33012438ab03b9310a82b56dfb27f05c040d45bd422d63ed961808a359d"
---
# Order-book feeds and observable state

Source and full context: [[Markets/Order book data and event-time reconstruction]].

Vendor compression/filtering changes intensities; stale, locked, crossed or fragmented quotes corrupt signing. Inspect transitions rather than silently deleting them. Retain deterministic logs and original messages only where rights permit.
