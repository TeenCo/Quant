# Round 9 results

On 2026-12-27 the fresh run completed all **1,000,000 strategies** in 1,996.906 seconds (33 minutes 17 seconds). Preflight and replay took 894.672 seconds and family calculations took 1,102.234 seconds. The separate read-only audit is excluded. No strategy passed all nine adjusted checks before the quality veto. Each block length had 469,848 eligible comparisons. The passive benchmark flags vetoed all trials.

## Results

Medians below include strategies that traded in the indicated mode. The two active groups differ. Across all one million strategies the median cumulative return was zero in both modes.

| Measure | Neural | Fixed |
|---|---:|---:|
| Active strategies | 275,466 | 351,084 |
| Strategies with flagged trades | 148,429 | 189,090 |
| Cumulative net | −0.0517% | −0.1167% |
| Annualized Sharpe | −0.789 | −1.048 |
| Maximum drawdown | 0.2121% | 0.3376% |
| Trades | 46 | 84 |
| Profit factor | 0.736 | 0.701 |
| Defined profit factors | 263,485 | 338,397 |
| Cash decisions | 2,273 | 3,514 |
| Fees | $5.20 | $11.20 |
| Tick cost | $0.0183 | $0.0400 |

The million signed rules yielded 490,360 distinct within-cell schedules including validity masks and 245,933 distinct active neural histories. Across trial IDs, the engine recorded 85,191,336 neural trades and 184,100,332 fixed trades. Duplicate histories count repeatedly in those totals.

The independent signal calculation in round09_report.py matched every saved schedule. The audit verified 3,910 replay batches, 11,730 bootstrap batches, 23 passive references and the pooled result. Daily compounding, pooled maxima and adjusted values reconciled with zero exit-size failures. The execution archive occupies 1,926,357,848 bytes. Preserve round09.sha256 and market_data/pre_seed_09. Resolve mark provenance before relying on these benchmarks for validation.

## Design

Round 9 extends the agreement test in [[Round 8 results]] to three features. A rule requires all three features to rise or all three to fall from the previous tape row to the current eligible open. Positive polarity requests long on rises and short on falls. Negative polarity reverses both. Ties and disagreements request cash. The first row, unavailable opens and comparisons with any missing or nonfinite input abstain. Venue, risk and exit restrictions remain in force.

The frozen generator samples 500,000 distinct unordered triples from 437 columns without replacement using PCG64 seed 909437. For column indices a < b < c, the rank is a + choose(b,2) + choose(c,3). Each triple supplies two adjacent trials, positive then negative. The first three cells receive 21,740 triples each and the other 20 receive 21,739 each in the frozen order. Each rule runs in one cell. Different rules may produce identical schedules and histories.

The grid in [[Round 7 interruption audit]] covers AAPL regular sessions, Binance BTCUSDT and ETHUSDT spot and two-sided EURUSD across 15m, 30m, 1h, 4h, daily and weekly except weekly FX. All 395 UTC dates from 2020-11-01 through 2021-11-30 are reused development data. The 101 uncertain Apple timestamps remain quarantined. Each $10,000 account uses the frozen neural forecasts and dynamic sizing or the paired fixed sizing control. Charge one adverse tick per fill (0.01 for AAPL and crypto, 0.00001 for FX) and fees per side of 1 bp AAPL, 10 bp crypto and 0.35 bp FX. FX uses the actual quote sides.

## Scope and limitations

Apply the calculations in [[Round 7 inference registration]] to the new exploratory family. Each block length (14, 7 and 28 days) uses 9,999 shared draws and three million contrast slots against cash, passive long and fixed sizing. Adjustments cover this family alone. All 23 passive holds carry review flags. The 34 unresolved mark occurrences in [[Round 7 driver verification]] can affect the pooled maxima. Keep conclusions descriptive. No tuning, ranking or selection.

The driver uses the optimized replay in [[Batch replay efficiency]] and stores losslessly compressed replay and family arrays. Private inputs, checkpoints and receipts remain separate from earlier rounds. See ENGINE.md for verification.
