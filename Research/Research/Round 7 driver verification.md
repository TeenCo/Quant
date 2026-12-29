# Round 7 driver verification

## Closing observation reconciliation

All 34 missing mark occurrences map to 13 distinct instrument minutes across 11 UTC dates. No unambiguous primary closing price was recovered. The flag counts below stand. This audit used the original observations, separate reference evidence and clock metadata only. It made no price substitutions and registered no amendments.

| Evidence at the required final minute | Distinct minutes | Cell occurrences |
|---|---:|---:|
| AAPL absent from primary, present in Pitrading | 6 | 18 |
| AAPL conflicting primary records | 1 | 3 |
| EURUSD no final-minute tick in a directly matched hour | 4 | 11 |
| EURUSD no local ticks or active bid/ask minute candles throughout the hour | 2 | 2 |

### AAPL

The conflicting minute was 2020-12-30 20:59 UTC. The six absent minutes were 19:59 UTC on June 2, June 7, July 27, August 3, August 19 and August 23 of 2021. All seven affect the 15m, 30m and daily clocks. For the December conflict, one candidate matched the archived Yahoo daily close to the cent. The separate Pitrading minute scaled by the prior [[Round 7 interruption audit]] factor was 0.33 bp from that daily reference. Absolute differences across all seven dates ranged from 0.32 to 2.68 bp. A daily close can reflect different trade conventions and the adjusted reference does not identify a unique primary minute. Keep all 101 quarantines, including these seven. No reference value becomes a fill, mark or predictor.

### EURUSD

| Required UTC minute | Affected frames | Direct evidence | Last quote age at boundary |
|---|---|---|---:|
| 2020-12-25 09:59 | 4h | Both candle sides inactive in hour | 7,246.249 s |
| 2020-12-25 21:59 | Daily | Both candle sides inactive in hour | 50,446.249 s |
| 2021-04-01 23:59 | 15m, 30m, 1h | 347 ticks matched | 107.383 s |
| 2021-08-19 23:59 | 15m, 30m, 1h | 294 ticks matched | 74.752 s |
| 2021-09-06 20:59 | 4h, daily | 3,814 ticks matched | 87.080 s |
| 2021-09-16 23:59 | 15m, 30m, 1h | 354 ticks matched | 64.731 s |

The four active hours matched the archived stream in timestamp, bid, ask and sequence for every tick. The two Christmas hours were empty locally and had no positive-volume Dukascopy minute candles on either side. Direct candles are weaker evidence than raw ticks. These same-provider checks support quote silence in this feed. They cannot establish a market-wide closure or an executable price. The next quote after a boundary was used only to bound the gap. A previously observed quote remains stale even when its age is below the separate 300-second threshold.

### Evidence and decision

See [[Round 7 gap reconciliation]] and [[Round 6 readiness]] for source context. Direct [Dukascopy tick archives](https://www.dukascopy.com/datafeed/EURUSD/2021/03/01/23h_ticks.bi5) were reviewed at full-hour scope, grade 1 for matching this feed. The [bid](https://www.dukascopy.com/datafeed/EURUSD/2020/11/25/BID_candles_min_1.bi5) and [ask](https://www.dukascopy.com/datafeed/EURUSD/2020/11/25/ASK_candles_min_1.bi5) candle files were checked for activity, grade 3 for silence. The [daily comparison](https://query1.finance.yahoo.com/v8/finance/chart/AAPL?period1=1604188800&period2=1638316800&interval=1d) is grade 3 for daily price corroboration only. These are historical observations from the development window. Three additional direct tick hours were acquired for this audit. Other sources were rechecked locally. Private paths, hashes and direct retrieval records are under reconcile/veto_review. See ENGINE.md for reproduction.

All 34 occurrences remain unavailable as unique primary endpoints. Do not equate evidence of silence or agreement with another price basis with recovery. Before any revised registration, distinguish absent quotes, conflicting source rows and missing observations from documented interruptions with intact endpoints. No change to v1 or its family calculations has been made.

## Benchmark veto review

The v1 driver implements the registered veto. A second issue concerns the validity of the daily inputs used before that veto. No policy, threshold, checkpoint, receipt or trading input was changed. The recommendation is to keep Round 7 paused pending a versioned decision on missing marks.

The metadata audit in review_veto07.py checked the frozen inputs, aligned each corrected tape with the underlying bar clock and prices, and matched every review flag to its cause. The private report is in market_data/pre_seed_07/reconcile/veto_review. An independent check passed synthetic ascending bar IDs through the existing daily return function and recovered all 23 daily mark counts. No actual benchmark returns or strategy outcomes were calculated.

Of 992 flagged bar occurrences during the proposed holds, zero touched either planned fill bar. The final bar ending on each UTC date supplies that date's mark under the tape convention. Of 145 flagged mark bars, 34 lacked the expected close on 11 distinct UTC dates. Counts repeat events across frames. No flag on a fill bar does not establish liquidity or prove execution.

| Exposure to flags | Cells | Interpretation |
|---|---:|---|
| Between daily marks only | 8 | BTCUSDT and ETHUSDT on 15m, 30m, 1h and 4h. Confirmed interruptions during the hold. |
| Flagged mark bars with recorded endpoints | 7 | AAPL 1h, 4h and weekly, both crypto instruments daily and weekly. Check the actual endpoint separately from earlier events inside the bar. |
| At least one missing expected close | 8 | AAPL 15m, 30m and daily account for 21 occurrences. All five EURUSD frames account for 13. |

The marks are the last completed tape bars on a date. AAPL hourly and 4h bars can end before the exchange close. Weekly frames carry earlier marks across days. The counts measure exposure under the registered clock, not the availability of official session closes.

### Why the distinction matters

In round07_account.py, passive records every flagged bar during the hold. It uses the recorded sell-side close less one adverse tick for marked liquidation. A bar can have a finite last observation even when missing_close is true. The current finite-value and compounding checks cannot establish that the expected endpoint was observed. In round07_family.py, panel applies the veto for any passive flag, any strategy or fixed-control suspect trade or EURUSD permissions. The veto affects the final favorable label. It does not exclude computable flagged contrasts from replicate maxima.

[[Round 7 inference registration]] prohibits imputing missing expected marks. A stale endpoint can change daily excess returns and their scale, including the following day's return, even if terminal net reconciles. It can therefore affect adjusted results in other cells. The prior suggestion of a descriptive run must be qualified. Treat affected inputs as unresolved before relying on any familywide inference.

### Recommendation for a prospective amendment

1. Keep v1 intact. First reconcile the 34 endpoint occurrences against admissible evidence. Preserve the 101 Apple quarantines. Require endpoint provenance for passive marks and any open neural or fixed position at a daily mark. Distinguish a scheduled closure from a missing expected observation. Do not remove individual dates or substitute another timeframe.
2. Where an expected mark is unresolved, fail closed before computing the affected contrast. Specify unavailable status, adjusted p of one and retained trial ID before running. A missing strategy mark affects all three comparisons. A missing control mark affects its paired comparison and prevents a favorable joint label. Keep invalid exits and accounting failures as audit stops.
3. If a separate version is authorized, retain review labels for all interruptions. Allow a documented venue interruption to be informational for a passive hold only after verifying fills, required marks and their timing. An observed aggregate endpoint alone is insufficient proof. Keep strategy and fixed execution checks, FX permission restrictions and the complete multiplicity family. Apply the same evidence standard across instruments.
4. Test missing endpoints, valid closed days, flagged interiors, marked positions and unavailable controls using synthetic fixtures. Bind the new rules to new receipts before any launch. No amendment was applied in this review.

The driver for [[Round 7 execution plan]] is implemented. Round 7 remains paused. The production namespace was absent after verification. No planned trial was replayed, ranked or selected. All strategy calculations in the tests used invented bars or synthetic arrays.

## Interpretation before launch

A read-only check on each corrected tape counted review flags from the first eligible opening through the final close, inclusive. These are bar counts within each cell. The same interruption can affect multiple cells. The check used no fills or returns.

| Instrument | 15m | 30m | 1h | 4h | Daily | Weekly |
|---|---:|---:|---:|---:|---:|---:|
| AAPL | 29 | 27 | 16 | 6 | 12 | 6 |
| EURUSD | 410 | 174 | 82 | 53 | 51 | Blocked |
| BTCUSDT | 12 | 12 | 13 | 15 | 9 | 2 |
| ETHUSDT | 12 | 12 | 13 | 15 | 9 | 2 |

Every available passive hold spans a flagged bar. Under [[Round 7 inference registration]] any flagged noncash benchmark vetoes a favorable interpretation. Missing comparisons also cannot pass. All 154,514 planned trials therefore have a structural barrier to a favorable diagnostic. Computable flagged contrasts still contribute to synchronized family maxima. A descriptive screen can measure distributions and adjusted results. Do not remove flags or change the v1 criteria in place. See [[Round 7 interruption audit]] for the different causes.

## Verification evidence

The local build digest is ab1bbe995e2a77760ee876e09a3b50a279cd977380dbb8dcc6bc313ee5b88e49. Verification reproduced the methods and run receipts and validated the 621-shard plan. Fifteen tests passed with resource warnings promoted to errors. See ENGINE.md for commands.

- Invented daily candles exercise native neural and fixed sizing, passive entry sizing, one adverse tick per fill, fees, daily equity reconciliation and invalid exit rejection. The driver checks decision counts, prices, realized P&L, review attribution and trade identities. The frozen clock, sizing and risk gates are unchanged.
- Replay and null calculation were interrupted separately. Resume skipped committed work, reconstructed an incomplete payload, reproduced the same family archive and rejected a corrupted shard. Tests also cover gaps, out-of-order shards, empty families, tied statistics and 129 eligible contrasts spanning three batches.
- Two synthetic cells with different histories were checked against direct circular sums and pooled maxima across all 9,999 draws for each of the three lengths. Ineligible contrasts retain adjusted p of one. No adjusted result is published until all registered blocks have been reconciled.
- A Windows job limits committed memory and prohibits child workers. The driver uses one native worker and single-threaded BLAS. A separate low-limit process rejected an oversized allocation. A short watchdog test exhausted its reservation. Tests also exercised exclusive locking, crash charges, changed identity, output limits and a simulated free-space shortage. The monitor polls every 0.2 seconds. Disk free space can change between checks. Reservations of up to 60 seconds are charged on abrupt interruption.
- The full workload has not been timed or run. The tests establish small-fixture behavior and input integrity. They cannot establish 24-hour completion, independent confirmation or performance. The 101 uncertain Apple timestamps remain quarantined. No dates outside November 2020 through November 2021 inclusive UTC entered the development panel.
