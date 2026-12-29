# Round 10 results

On 2026-12-27 the fresh run completed all **10,000,000 strategies** in 15,255.844 seconds (4 hours 14 minutes 16 seconds). Preflight and replay took 9,452.188 seconds. Reconciliation and inference took 5,803.656 seconds. The separate audit is excluded. No strategy passed all nine adjusted checks before the quality veto. Each block length had 4,709,019 eligible comparisons. The passive benchmark flags vetoed all trials.

## Results

Medians cover strategies that traded in the indicated mode. The active groups differ. Including inactive strategies, median net return was zero in both modes.

| Measure | Neural | Fixed |
|---|---:|---:|
| Active strategies | 2,756,534 | 3,513,917 |
| Strategies with flagged trades | 1,487,352 | 1,896,926 |
| Cumulative net | −0.0512% | −0.1164% |
| Annualized Sharpe | −0.786 | −1.048 |
| Maximum drawdown | 0.2108% | 0.3359% |
| Trades | 46 | 85 |
| Profit factor | 0.736 | 0.701 |
| Defined profit factors | 2,637,311 | 3,387,577 |
| Cash decisions | 2,275 | 3,514 |
| Fees | $5.21 | $11.22 |
| Tick cost | $0.0183 | $0.0400 |

The rules produced 4,729,557 distinct within-cell schedules including validity masks and 2,309,513 distinct active neural histories. Counting repeated histories across trial IDs, the engine recorded 854,227,651 neural trades and 1,853,291,313 fixed trades.

The read-only round10_report.py audit verified every signal, all 39,077 replay batches, 23 passive references and 2,443 groups of bootstrap and adjusted values. Daily compounding, pooled maxima and adjusted values reconciled with zero exit-size failures. The execution archive occupies 10,100,682,836 bytes. Preserve round10.sha256 and market_data/pre_seed_10 including audit_01.log. Resolve missing marks before using these benchmarks for validation.

## Frozen design

Round 10 extends [[Round 9 results]] with five million new unordered feature triples and both polarities of each. The driver excludes every Round 9 triple by rank before sampling without replacement from the remaining ranks with PCG64 seed 1010437. Of the 23 cells in the frozen grid, the first seven receive 217,392 triples each and the others 217,391 each. Each of the 10,000,000 signed rules has one assigned cell. Rule counts do not measure independent trade histories.

Use the 437 columns in [[Round 7 reduction]]. Compare three decision-time values at an eligible open with their values on the previous tape row. Require all six values finite. Abstain on the first row, missing comparisons or ineligible opens. Request long for three rises and short for three falls in the positive rule. Reverse these for the negative rule. Ties and disagreements request cash. Apply the existing venue, risk and exit restrictions.

The [[Round 7 interruption audit]] grid covers AAPL regular sessions, Binance BTCUSDT and ETHUSDT spot and two-sided EURUSD across 15m, 30m, 1h, 4h, daily and weekly except weekly FX. Retain the 101 Apple quarantines. All 395 UTC dates from 2020-11-01 through 2021-11-30 are reused development data. Each $10,000 account uses the frozen neural forecasts and dynamic sizing or the paired fixed sizing control. Charge one adverse tick per fill (0.01 for AAPL and crypto, 0.00001 for FX) and fees per side of 1 bp AAPL, 10 bp crypto and 0.35 bp FX. FX uses actual quote sides.

## Execution and limitations

The new family uses the calculations in [[Round 7 inference registration]]. For each of 14, 7 and 28 days, apply 9,999 shared draws to eligible contrasts among 30 million slots against cash, passive long and fixed sizing. Reduce maxima in groups of up to 16 replay batches, then pool all groups before assigning adjusted values. Retain individual observed statistics, statuses and adjusted results. A synthetic check compared the pooled maxima with the original dense computation. See [[Batch replay efficiency]] for the underlying replay and reducer.

The output limit for this version increased to 16 GiB to accommodate the larger private archive. The 3 GiB process limit, 10 GiB free disk reserve and 24-hour active execution limit remain. Keep earlier archives and receipts unchanged. See ENGINE.md for the recovery and audit commands.

This exploratory family cannot account for earlier searches. All 23 passive holds carry review flags and the 34 unresolved mark occurrences in [[Round 7 driver verification]] can affect pooled maxima. Interpret descriptively without ranking, tuning or winner selection.
