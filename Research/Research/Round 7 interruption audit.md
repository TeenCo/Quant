# Round 7 interruption audit

This follow-up to [[Round 7 gap reconciliation]] separates an exchange interruption, a feed problem and the absence of a quote. Use these labels only after replay. They depend on observations and announcements that might arrive after a decision. See [[Strategy engine development]] and [[Round 6 readiness]] for the fixed costs and sources.

## Apple price basis

The primary unadjusted AAPL prices and the Pitrading comparison series have different levels. The daily median ratio changes at the five ex-dividend dates inside November 2020 through November 2021 UTC. To quantify this, initialize a scale from the first regular session's median primary-to-comparison close ratio. On each ex-date multiply the previous scale by one minus the declared cash dividend divided by the previous primary close. Keep it unchanged between ex-dates. The initial scale absorbs any pre-existing difference in normalization. No later prices or dividend events outside the window enter the calculation.

| Ex-date | Cash per share |
|---|---:|
| 2020-11-06 | $0.205 |
| 2021-02-05 | $0.205 |
| 2021-05-07 | $0.22 |
| 2021-08-06 | $0.22 |
| 2021-11-05 | $0.22 |

Across 272 sessions the median absolute daily gap fell from 42.57 to 0.49 bp. The largest remaining absolute daily median was 1.32 bp. Across 102,175 common minutes after initialization the median absolute residual was 0.57 bp and the 95th percentile was 1.52 bp. The dividend adjustment accounts for the systematic shifts. The residuals and unknown original adjustment vintage preclude treating the scaled reference as an exact execution feed. This is a retrospective check on previously examined data.

Keep the primary price basis. A separate feed shows activity at all 79 missing primary minutes and 21 of the 22 conflicting timestamps. The remaining conflict, 2020-12-30 19:48 UTC, lacks an independent observation. The primary supplied two conflicting rows there. No exchange halt was inferred from a missing minute. Keep all 101 timestamps quarantined. No adjusted values were pasted into the trading tape.

Source checks on 2026-12-26 used [Apple dividend history](https://investor.apple.com/dividend-history/) for cash amounts and [DividendMax](https://www.dividendmax.com/united-states/nasdaq/technology-hardware-and-equipment/apple-inc/dividends) for ex-dates. Grades 1 and 3 respectively for those claims. Reviewed the historical table entries. These are new checks for this audit. Neither proves the adjustment methodology of a particular archived price series.

## Binance spot breaks

The following links are the venue's notices. At each event the last BTCUSDT and ETHUSDT spot prints were within three seconds of one another and the first subsequent prints were within three seconds after the listed UTC minute. The November notice gives a scheduled start and estimated duration. The other eight completion notices specify resumption times. Confirmed intervals use actual transaction boundaries in interruptions.csv. The reported endpoints are the last and first observations around a break, not exact exchange control timestamps.

| Notice date | Venue event | Reopening minute UTC |
|---|---|---|
| [2020-11-30](https://www.binance.com/en/support/announcement/detail/f5e4c4bca0e440e8b832494faf74016e) | Scheduled upgrade | 07:00 |
| [2020-12-21](https://www.binance.com/en-ZA/support/announcement/detail/b026ae47a3ab4335990d1c2f92aaeb29) | Temporary maintenance | 18:00 |
| [2020-12-25](https://www.binance.com/es-LA/support/announcement/detail/38b072b7f1004812a16f9bbd53206ca7) | Scheduled upgrade | 03:00 |
| [2021-02-11](https://www.binance.com/en/support/announcement/detail/aad7639a0ed9424bad585b508a61a433) | Temporary maintenance | 05:00 |
| [2021-03-06](https://www.binance.com/en/support/announcement/detail/089d56ca6d0c4d66b6e2d4ee065e2b19) | Scheduled upgrade | 03:30 |
| [2021-04-20](https://www.binance.com/en/support/announcement/detail/1ff4855808344ad49265ea14a03b32bb) | Scheduled upgrade | 04:30 |
| [2021-04-25](https://www.binance.com/fr-AF/support/announcement/detail/8acdc6f4ce0e43c6a402475d35ce41ac) | Scheduled upgrade | 08:45 |
| [2021-08-13](https://www.binance.com/en/support/announcement/detail/3ef1861772a44c67acc2c9f5ec9f87e4) | Scheduled upgrade | 06:30 |
| [2021-09-29](https://www.binance.com/en/support/announcement/detail/f72eb94584fa47a586127ff5149ef83c) | Scheduled upgrade | 09:00 |

Grade 2 for the cause of the synchronized breaks. Reviewed the venue's historical announcement text alongside the transaction records. These notices are new to this audit. Confirmation does not assure execution at the reopening price. Retain the conservative one-tick assumption and gap handling. Distinguish an entry after a break from an existing position carried over one and from exposure to a shortened aggregate. A single trade can have multiple labels.

The earlier check treated an ordinary final second without a trade as a shortened candle. The 2020-12-21 13:30 UTC ETHUSDT 15m interval ended with a trade 1.539 seconds before the boundary. The following interval traded before maintenance began. The corrected test uses the disputed source end field and the last-trade bucket preceding the verified break. The separate ETHUSDT_15m_v2 tape preserves the original for comparison. No future interruption notice or post-trade review mask enters order selection.

## EURUSD

A decentralized market can have different quote streams. Direct Dukascopy observations corroborate the archived silence as described in [[Round 7 gap reconciliation]]. Keep long silence, unobserved quote endpoints and session gaps separate from missing equity data and confirmed exchange interruptions. Calendar timing alone cannot establish a market-wide halt. EURUSD weekly stays blocked.

## Evidence

Private files under market_data/pre_seed_07/reconcile include basis.csv, basis_meta.json, aapl_disputes.csv, interruptions.csv, bar_causes.csv, path_causes.csv and attribution.json. Prior outputs are archived under before_attribution. See ENGINE.md for the commands. No ranking or broad Round 7 launch.


## Verified ledger

All 10,098 active histories matched the prior ledger. Of the 9,229 flagged paths, 7,100 had exchange interruptions, 2,065 Apple feed issues and 64 quiet EURUSD quotes. Another 869 had no warnings. Trade occurrences split into 22,608 shortened bars only, 7,512 held across a break only, 3,700 with both and 3,934 reopening entries. Apple accounted for 2,240 missing and 2,208 conflicting occurrences. All 107 FX warnings involved quote silence. A bar-level overlap does not establish an exact intrabar fill time.
