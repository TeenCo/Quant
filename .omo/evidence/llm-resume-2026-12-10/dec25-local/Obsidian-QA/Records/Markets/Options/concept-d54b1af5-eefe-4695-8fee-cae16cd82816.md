---
schema_version: "1"
record_id: "concept-d54b1af5-eefe-4695-8fee-cae16cd82816"
record_type: "concept"
title: "Implied volatility, variance risk premium and VIX"
status: "draft"
created_at: "2026-12-04T00:00:00Z"
updated_at: "2026-12-04T00:00:00Z"
curator: "Task 13 remediation; human review pending"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis of the linked vault note; no restricted source text or market data redistributed."
limitations: ["No historical coverage, permissions, experiment, outcome or trading edge has been established by this record."]
unknowns: []
relations: []
scope: "European option marks and SPX-derived VIX; keep historical eligible strike/expiry coverage, including expired series, distinct from surviving listings."
definition: "IV inverts a model price. VRP is risk-neutral minus physical expected variance at the same horizon. Subsequent realized variance is a noisy ex-post proxy, not the physical expectation at the forecast origin. VIX is a constant 30-day SPX option index, not a tradable spot price."
assumptions: ["Match units, expiry calendar, moneyness, annualization, exercise/settlement, rates, dividends and borrow; synchronize quote and forward timestamps."]
exclusions: ["Do not substitute VIX, VIX futures/options, SPX options or volatility ETPs for each other. The 20% versus 16% illustration is 4 volatility points or .0144 annualized variance, not P&L.", "Daily VIX OHLC is not a historical chain or executable price; confirm vendor retention and redistribution terms.","VIX is not an S&P 500 directional forecast."]
revision_id: "sha256:c8cb59e9964e3d83dbc21adf937e68302d151854bcf1d5ca0229c5cab41a1916"
---
# Implied volatility, variance risk premium and VIX

Original note (worked example, caveats and source leads): [[Markets/Options/Implied volatility, variance risk premium and VIX]]. Market workspace: [[Markets/Options/Options]]. Shared guides: [[Markets/Market microstructure]], [[Research/Research workflow]].
