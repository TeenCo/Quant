---
schema_version: "1"
record_id: "method-d64beaec-5878-442e-bfd1-0e74d3a0022e"
record_type: "method"
title: "Point-in-time shortfall and capacity audit"
status: "draft"
created_at: "2026-12-10T00:00:00Z"
updated_at: "2026-12-10T00:00:00Z"
curator: "Markets migration; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original vault synthesis only; no permission for underlying records, retention or redistribution is implied."
scope: "Shared market reference; no market data acquired or empirical test performed."
limitations: ["Source links are research leads, not newly reviewed evidence."]
unknowns: ["implementation_locator|not_applicable|Written procedure only; no versioned implementation."]
relations: ["uses|concept-3247a960-19a3-47b3-abe5-34c2fdf3e512@sha256:64fe6f280e085ebea200f1704a21363d70028364cab55099a778954ae91790d0"]
objective: "Document a reproducible diagnostic with a frozen sample and explicit exclusions."
inputs: ["Benchmark and terminal mark; order side, type, size, urgency, send and arrival, fills and remaining quantity; executable quotes/depth, fees/rebates, financing, borrow, margin and roll.","Confirm separate acquisition, retention, analysis and redistribution rights; preserve vintages and historical exits or gaps."]
outputs: ["Versioned diagnostic and exclusions, with nulls and unresolved coverage retained."]
assumptions: ["Select a decision benchmark and terminal mark before execution; benchmarks, sides, fees and horizons matter. Spread, latency, market movement, impact, queue losses and financing differ across auctions, OTC, fragmented and crypto markets."]
steps: ["Freeze order universe, benchmark, horizon, state buckets and feasible timing. Measure filled and unfilled costs separately; do not double count spread; stress costs and size, participation, volatility, depth and horizon.","Decision reference before order send; only received and feature-ready quotes are eligible. Align arrival, fills and terminal marks; outcome marks cannot set the benchmark.","Treat linear, square-root and transient impact as competing models; stress extrapolation for crowding and changes in market response."]
applicability: "One preselected venue, instrument class and order policy; keep partial, unfilled and rejected orders, unavailable periods and historical exits in coverage."
failure_modes: ["Informed flow selects timing; liquidity reacts to orders, and small-size fits may not transfer. Obizhaeva–Wang is an older theoretical source lead, not a venue calibration."]
validation_checks: ["Check dataset permissions, historical scope, clocks, version and comparators before admitting inputs."]
implementation_locator: "not_applicable"
revision_id: "sha256:90d6ef577067789a3a20d1aab1c31a5c2864f84d4506e8371756c3a47f39550d"
---
# Point-in-time shortfall and capacity audit

Written method from [[Markets/Execution costs and market impact]]; no run or market result.

Related: [[Research/Research workflow]] and [[Markets/Market microstructure]].
