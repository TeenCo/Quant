# Round 7 gap reconciliation

**Follow-up.** [[Round 7 interruption audit]] explains the price-level differences and attributes review warnings. The revised ETHUSDT 15m input brings the grid to 190,360 eligible openings. This page records the earlier baseline.

This review supersedes the zero-print assumption in [[Round 7 reduction]] and preserves that replay as a baseline. No broader strategy screen was run. See [[Round 6 readiness]] for the original sources and [[Strategy engine development]] for the project constraints.

## Reconciliation results

**BTCUSDT and ETHUSDT spot.** We checked each of the nine disputed dates per instrument against the exchange's daily aggregate transactions. Across 18 files, the underlying transaction IDs covered 23,882,744 trades without a break within any file. Eight separate daily trade files covered the four dates with malformed or disputed candles, matching aggregate OHLC, quantity and counts for 11,521,151 individual trades. Each file matched its published checksum. These are separate records from the same exchange. They cannot establish completeness independently of Binance.

The 15-minute archive required five corrections per instrument. On December 21, 2020, the transaction records contradicted three candle rows per symbol, including two marked as empty. The transaction files included 23,323 additional trades across both assets on that date. On April 25 and August 13, 2021, four shortened candles omitted from the original build contained another 35,202 trades. The corrected rows contain 68,502 trades in total, of which **58,525 were missing**. The four zero-trade intervals per instrument on February 11 remain excluded. All 94 inactive quarter-hours per instrument on the disputed dates remain without fills. There is no assumption about the cause of the interruptions.

The new build rolls the repaired price and volume observations into six timeframes. It rechecks unaffected OHLC values, preserves gap flags and marks early endings on disputed bars. The first observed price after a gap remains the available execution reference. Four traded bars can span a longer elapsed interval during interruptions. Rebuilt the 12 crypto neural tapes chronologically with unchanged model logic, risk limits and fixed compatible entry lots. Recomputed the feature matrix including crypto peer effects on other assets. Original sources, clocks and trained tapes are separate.

**AAPL.** In 12 regular sessions the original feed had 79 missing minutes and 22 timestamp collisions involving 46 observations. The separate Pitrading history contained 100 of the 101 affected minutes. Median close differences on common minutes ranged from 27.3 to 74.5 bp by affected session. The underlying price conventions have not been reconciled. All 101 minutes remain quarantined. No level transformation or merging of conflicting rows was used.

**EURUSD.** Compared the archived EURUSD stream to Dukascopy's direct historical files across 139 affected hours, including the full Christmas early finish and the New Year interval spanning the weekend. Exact ordered time, ask and bid matched in 46 hours. Seven further hours agreed on positive-volume minute bid and ask OHLC. In the remaining 86 hours both sides lacked positive-volume minute candles and the local stream was empty. These comparisons corroborate recorded coverage. They cannot establish a continuously tradable quote or infer tick timing from candles. Keep the 300-second threshold and the weekly block.

## Diagnostic replay

The revised grid has 190,359 eligible openings across 23 cells. The replay covered 22,905 supported signed probes with all 437 columns represented in the feature matrix. There were 10,098 distinct active histories and 11,167,232 trade occurrences. No exit failed the size check. The original 35 binary witnesses were re-established on the new grid. Old schedule IDs and similarity representatives must not be used on changed clocks. Dependence groups would need to be rebuilt before using them again.

| Exposure to warnings | Paths | Trade occurrences with warnings |
|---|---:|---:|
| Crypto intervals on dates reconciled to transactions | 7,100 | 37,754 |
| AAPL unresolved source coverage | 2,065 | 4,448 |
| EURUSD quote availability | 64 | 107 |
| Total | 9,229 | 42,309 |

The count increased by 16 flagged paths relative to the prior guarded replay. Restoring trades and rebuilding forecasts changed histories and exposure to shortened bars. Flags remain retrospective. Retain the full ledger including the 869 paths with no such warning. Do not equate agreement on an interruption with evidence of a fill during it.

Across active histories the separate medians were −0.257% cumulative net, −0.663 Sharpe, 0.917% drawdown, 370 trades, 0.872 profit factor and 957 cash decisions. Apply one adverse tick per fill and per-side fees of 1 bp AAPL, 10 bp crypto and 0.35 bp FX over November 2020 through November 2021 inclusive UTC. These are screening diagnostics only. No ranking, tuning or winner selection.

## Evidence and limits

The private directory market_data/pre_seed_07/reconcile contains sources.csv, raw_sources.csv, fx_alt.csv, fx_minutes.csv and file hashes. Inspect spot_days.csv, spot_15m.csv, verified_patch.csv, equity.csv, fx_hours.csv, features.csv, replay.json, replayed.csv, aliases.csv and witness.csv. See ENGINE.md for local reproduction.

- [Binance public data](https://github.com/binance/binance-public-data) and [spot archive](https://data.binance.vision/?prefix=data/spot/daily/). Grade 2 for recorded transactions. Reviewed the repository and downloaded historical records, new to this audit. Candle, aggregate and raw source errors can share an origin.
- [Dukascopy history](https://www.dukascopy.com/swiss/english/marketwatch/historical/). Grade 3 for same-provider quote coverage. Reviewed the direct historical tick and candle files listed in the manifests, new to this audit. Some tick requests failed, and minute coverage cannot substitute for the missing event sequence.
- Pitrading minute observations in the existing local AAPL archive, grade 5 for timestamp coverage only. Historical data reused for a new comparison. See [[Round 6 readiness]] for the primary dataset version. Upstream venue, adjustment and receipt-time histories are unresolved.

Recorded exchange and quote timestamps are observation times. Historical publication, receipt and correction times remain unknown. The reviewed archives do not establish point-in-time availability or redistribution rights. Keep raw observations private.
