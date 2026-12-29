# Seed Round 06

On 2026-12-26 the fixed [[Sequential screening engine]] screen retained **192 distinct passing paths from 97 rule IDs**. Of these paths, 160 contain suspect trades. The remaining 32 require independent testing. The same development history has supported many previous screens. See [[Overfitting controls]] and [[Edge validation]]. No rule was ranked, tuned or selected as a winner.

## Registered design

The earlier billion-evaluation proposal had no registered causal library. This run used a bounded exhaustive set of 125 policies on the existing checked single-market tapes. The policy chooses an action separately for trending, ranging and volatile regimes. Each state permits cash, its primary signal, its inverse, a breakout or an inverse breakout. Primary signals are momentum, reversion and expansion respectively. The three choices test continuation and reversal under different conditions, using the existing thresholds. Candle inputs end at bar i−2. Rule 0 is all cash. No peer, order book or higher-frame feed was added.

The 23 eligible instrument and timeframe combinations covered AAPL, EURUSD, BTCUSDT and ETHUSDT on 15m, 30m, 1h, 4h, daily and weekly bars except weekly EURUSD. No weekly FX origin was eligible. The 1m and 5m frames remain retired. The 1 GiB storage allowance covered approximately 106 MB of private artifacts. Checked histories matched the cached inputs. Neural, frequency, fixed and capped modes used the same decisions. The three control modes did not qualify paths for retention.

The account started at $10,000 per replay. The window was November 2020 through November 2021 inclusive UTC. Every entry and exit incurred one adverse tick, 0.01 for equities and spot crypto or 0.00001 for FX. Per-side fees were 1 bp for AAPL, 10 bp for crypto and 0.35 bp for FX. FX also used bid and ask. No additional spread was modeled for equities or crypto. The neural multiplier, dynamic sizing, venue constraints, drawdown halt, stop, target, trailing and four-bar limit were unchanged. See [[Round 6 readiness]] for source, session, permissions and size limitations.

## Results

There were 11,500 replays across 92 jobs, including 2,875 neural rows. Within cells, 2,459 distinct signed signals produced 1,370 distinct trade histories including 23 cash paths. Trade identity uses entry and exit indices, side, quantity, both prices and exit reason. The screen required 30 trades, positive realized P&L in at least two of three equal UTC intervals by exit and positive net after removing the largest winning trade. Of 196 passing rows, four duplicated earlier paths. Keep the first occurrence by fixed ID. The diversity marker uses at least 12% different signed bars from every previously marked schedule within the cell, capped at 32 in ID order.

| Group | Paths | Net | Annual Sharpe | Max drawdown | Trades | PF | Cash decisions |
|---|---:|---:|---:|---:|---:|---:|---:|
| Distinct active neural | 1,347 | −0.139% | −0.52 | 0.487% | 171 | 0.85 | 1,612 |
| Distinct passes | 192 | +0.438% | 0.87 | 0.494% | 84.5 | 1.26 | 1,254.5 |
| Diversity marker | 56 | +0.373% | 0.80 | 0.451% | 83 | 1.25 | 1,259.5 |
| Passes without audit flags | 32 | +0.162% | 0.92 | 0.117% | 60 | 1.31 | 1,284 |

These are separate medians over paths, excluding undefined values. Returns are cumulative. The positive medians among survivors reflect the screen itself. The 32 unflagged paths comprise 27 AAPL, one BTC and four ETH paths. Eight also meet the diversity marker. No EURUSD path passed.

## Audit and limits

The archive hashes of all 34 full-precision outputs matched the general engine in every job. Traces reconciled for each row. A console JSON error after writing the first ledger was corrected by converting the active count to a Python integer. The original source, registration and reporting_fix.json remain available. The regenerated ledger hash matched exactly.

Among 21,875 retained trade occurrences, 448 involved suspect observations, including 379 crypto trades with uncertain reference checks. Occurrences can overlap across schedules. There were no retained exit-size failures. Weekly crypto had exit-size exceptions outside the passing set. Execution checks do not establish fills or broker permissions. The private market_data/seed_06 folder contains registration.json, ledger.csv, summary.csv, retained.csv, execution.csv and review.csv. The review column flags unresolved cases. See ENGINE.md and [[Batch replay efficiency]] for reproduction.

Next investigate the flagged observations and register tests accounting for repeated trials, shared histories and transaction costs before interpreting any hypothesis. No additional dates have been used.
