# Round 8 results

On 2026-12-27, all 100,000 rules completed in 331.906 seconds including preflight and family calculations, excluding the separate audit. **Zero passed all nine adjusted checks** before the quality veto. Each block length had 75,015 eligible comparisons. All 23 passive holds were flagged, vetoing all 100,000 trials. This descriptive screen cannot establish or rule out an edge.

## Active trial medians

| Measure | Neural | Fixed |
|---|---:|---:|
| Active trials | 37,156 | 45,072 |
| Trials with flagged trades | 26,616 | 33,122 |
| Cumulative net | −0.0812% | −0.2444% |
| Annualized Sharpe | −0.749 | −1.156 |
| Maximum drawdown | 0.4052% | 0.6834% |
| Trades | 86 | 209 |
| Profit factor | 0.765 | 0.739 |
| Defined profit factors | 35,646 | 43,581 |
| Cash decisions | 1,574 | 2,362 |
| Fees | $11.26 | $28.35 |
| Tick cost | $0.03 | $0.10 |

Including inactive trials, both modes had zero median net. There were 61,222 distinct within-cell schedules including validity masks, 32,202 distinct active neural trade histories, 20,554,839 neural trades and 44,905,100 fixed trades counted across trials. Repeated histories limit independent evidence.

The read-only round08_report.py audit verified every signal against the source features, all 391 replay and 1,173 null batches, 23 passive benchmarks and the pooled result. Daily compounding matched, exit-size failures were zero, and pooled maxima and adjusted values reconciled. The private execution archive under market_data/pre_seed_08 uses the round08.sha256 digest and contains 943,840,977 bytes. See ENGINE.md. Resolve missing marks before using these benchmarks for validation.

## Design and interpretation

The requested 100,000 strategies are 100,000 distinct signed rules, each assigned to one instrument and timeframe. This is a new exploratory family on the same development dates as [[Round 7 results]]. The design reuses the mechanics of [[Round 7 inference registration]]. Its adjusted values cover this family alone. Prior searches, 34 unresolved mark occurrences and the passive benchmark vetoes in [[Round 7 driver verification]] preclude a validation claim. No ranking, tuning or winner selection.

The input grid covers 395 UTC dates from 2020-11-01 through 2021-11-30 inclusive. Use the same AAPL regular sessions, Binance BTCUSDT and ETHUSDT spot and two-sided EURUSD clocks as [[Round 7 interruption audit]]. Timeframes are 15m, 30m, 1h, 4h, daily and weekly except weekly FX. Retain the 101 Apple quarantines. Private data stay outside the vault.

## Signal construction

Round 8 tests whether two features moving in the same direction can guide entries. From the 437 columns in [[Round 7 reduction]], sample 50,000 unordered pairs without replacement in NumPy upper-triangle order using PCG64 seed 808437. Assign contiguous groups in frozen cell order. Each of the first 21 cells receives 2,174 pairs and each of the last two receives 2,173. Run both polarities of each pair. A rule is specific to its assigned cell. Different rules may have identical decisions or fills.

At an eligible open, compare both decision-time feature values with the previous tape row. Require all four values to be finite. Otherwise abstain, including on the first row. For positive polarity request long if both rise and short if both fall. Reverse those requests for negative polarity. Ties and disagreements request cash. Venue restrictions and the existing risk and exit controls still apply.

Each $10,000 account uses the frozen neural forecasts and dynamic sizing or the paired fixed sizing control. Charge one adverse tick per fill (0.01 for AAPL and crypto, 0.00001 for FX) and per-side fees of 1 bp for AAPL, 10 bp for crypto and 0.35 bp for FX. Use actual FX sides. Compare neural returns with cash, passive long and fixed sizing, using 9,999 synchronized draws at each block length of 14, 7 and 28 days. Keep all 300,000 contrast slots per length. See [[Batch replay efficiency]] for the underlying replay and reduction code.
