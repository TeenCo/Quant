# Round 7 feature implementation

**2026-12-26 follow-up.** [[Round 7 reduction]] documents the additional 71 formulas, eligibility masks and completed reduction. This page describes the original base.

The 2026-12-26 build covers the 366 market features in [[Round 7 parameter catalogue]] and prepares inputs for the next 71. It runs separately from the [[Sequential screening engine]]. It does not choose rules, reduce the catalogue, train models, change forecasts, size orders or produce performance results. Existing [[Seed Round 06]] archives remain separate.

## What was built

| Artifact under the private market_data/pre_seed_07 directory | Contents |
|---|---|
| features/coverage.csv | One row per stable family and ordinal, with counts of finite values at eligible opens for every market and frame |
| features/SYMBOL_FRAME | Memory-mappable float64 matrix, packed validity bits, UTC decision and cutoff clocks, separate eligibility vector and hashed dependency manifest |
| raw/SYMBOL | Checked bar-aligned aggregates, source hashes and output manifest. EURUSD also has monthly structured arrays of ordered quotes |
| raw_audit.json | Bar, usable observation and underlying event counts by frame |

At build time 190,370 opens met the original context and availability rules across the 23 eligible series. The 24th series, EURUSD weekly, has an entirely empty availability mask. The 366 columns have 65,362,769 finite values at eligible opens. Every column has some coverage. A finite value can still be constant, noisy, economically redundant or sample-limited. The two private folders take approximately 1.10 GB combined.

The catalogue determines column order within each family. P01–P21 contribute 250 price columns, T01–T05 contribute 60 calendar and timeframe columns, X01–X04 contribute 43 comparison columns and Q01 contributes 13 FX columns. The implementation uses named outputs, with family arity checks and unique names. See ENGINE.md for loading and rebuilding.

## Information clocks and applicability

At open i the last permissible candle is i−2. The 13 observations from i−14 through i−2 must be clean. The earliest two rows have a cutoff sentinel of −1. Other cutoff values are exclusive bar ends in UTC seconds. Calendar values use the known decision clock. Availability of the execution open is checked separately. Do not treat a realized bar-quality flag as a prediction at that bar's open.

All operands use observations from November 2020 through November 2021 inclusive UTC. Bars flagged by screen_context.Series are masked before the price calculations. Rolling windows have their own warmup and missingness. Undefined ratios are missing. A gap can reset a recursive indicator. No out-of-window warmup or forward filling of prices is used. Conditional correlations require at least three observations of the relevant sign. Larger lookbacks and slow filters require their own support checks.

The original rules continue to govern any later replay. AAPL and Binance spot are long-only. EURUSD retains two-sided pricing. Charge one adverse tick per fill and the existing per-side fees, including stress runs. AAPL and crypto ticks are 0.01 and EURUSD uses 0.00001. Fees are 1 bp AAPL, 10 bp crypto and 0.35 bp FX. Keep forecast history, dynamic sizing, drawdown and venue controls intact. Changing model inputs or labels requires a new forecast tape under [[Batch replay efficiency]].

## Definition choices

These are fixed engineering defaults for the first cache. They have not been compared by return. The definitions and dependency hashes travel together. The authoritative expressions are in features07_price.py and features07_context.py.

| Families | Conventions |
|---|---|
| P01–P06 | Use checked OHLC, with FX bids for common candle features. Most changes are fractions or log differences. Wick and body lengths use price units. Doji body share is at most 10%. A rejection wick exceeds 60% of the range. Sign words use four base-three digits ordered oldest first, with down, tie and up encoded 0, 1 and 2. |
| P07–P10 | Fast and slow horizons are 4 and 12 bars with 8 for intermediate smoothing. Averages are trailing. Adaptive smoothing uses the efficiency ratio. Log-price regression uses a trailing linear fit. Directional movement uses rolling arithmetic means. Parabolic acceleration starts at 0.02 and is capped at 0.20. Supertrend uses three ATRs. |
| P11–P15 | Oscillators use the 12-bar reference and three-bar stochastic smoothing. Bollinger bands use two population deviations, Keltner distances 1.5 ATR. Breakouts exclude the tested bar from reference extrema. Five-bar pivots appear after two bars of confirmation. Touch tolerance is the larger of one tick and 0.1 ATR. The round-price grid is 100 ticks. |
| P16–P19 | Variances are unannualized. Overnight and intraday leg variances come from completed daily bars and are omitted on weekly targets. A continuous-market session boundary is a calendar convention. Shocks exceed twice lagged return dispersion. Tails use 10% and 90% quantiles and the worst two returns for short-window shortfall. Permutation entropy uses triples. The single-window rescaled-range estimate is a descriptive proxy only. |
| P20–P21 | Match the existing six-return directional efficiency and three versus ten range definition with volatility priority. The change alarm compares the latest absolute return to three lagged standard deviations. The filter set includes a local-level estimate, final-pair Haar detail, endpoint quadratic slope and trailing Fourier summaries. |
| T01–T03 | UTC clock and venue session labels use the local historical schedule. AAPL regular sessions use New York time, FX rolls at 17:00 New York and crypto rolls at UTC midnight. Session times are in minutes. Tokyo 09–18, London 08–17 and New York 08–17 are local-hour windows. Opening range means the first completed 15m interval. Same-clock comparison uses four earlier observations at the same offset. |
| T04–T05 | Use the next permitted higher frame through weekly, with age at most one nominal higher period. Weekly EURUSD cannot supply higher confirmation. Children are completed 15m intervals with full expected coverage. Sub-bar dispersion and realized variance use within-child open-to-close log moves. No 1m or 5m strategy frames. |
| X01–X04 | BTC and ETH use each other first and EURUSD second. AAPL and EURUSD use BTC then ETH. Same-frame starts and ends must match exactly. The first peer defines pair features. The two-peer basket is fixed. Betas and principal axes use lagged observations. Sparse common clocks leave some features empty. Ratios spanning different quote units are descriptive and cannot stand in for executable hedges. |
| Q01 | Only EURUSD supplies both observed quote sides. Spread uses simultaneous open or close endpoints. Independent bid and ask extrema cannot identify instantaneous spreads. |

## Prepared source fields for the other 71

| Families | Usable inputs and limits |
|---|---|
| V01–V03 | AAPL provides shares and the sum of shares times minute typical price. The latter is a turnover proxy. Apply the same regular-session and timestamp conflict exclusions as [[Round 6 readiness]]. Binance provides base and quote totals. Price-volume features need their own denominator and lookback masks. |
| V04 | Binance BTCUSDT and ETHUSDT supply trade count, base, quote, taker-buy base and taker-buy quote. Verify checksums and exclusive interval alignment, remove malformed end times, check nonnegative values and buy totals bounded by total volume. Flag buckets containing nonpositive base volume. The 15m layer contains 37,828 aligned rows per instrument. |
| V05–V06 | The ordered arrays hold 19,899,783 in-session EURUSD events. Fields are epoch milliseconds, integer bid and ask scaled by 100,000, and bid and ask quote sizes in original feed units. Monthly blocks preserve source ordering at equal timestamps. Each checked bar has half-open event offsets, first and last times, update count and closing sizes. A quote size is neither a fill nor a full depth observation. Validate units before economic interpretation. |

AAPL contributes 105,439 included source observations across 7,036 aligned 15m bars. At 15m the raw quality mask admits 7,007 AAPL, 26,508 EURUSD and 37,813 bars per crypto symbol. These are counts of source bars before entry lag and forecast warmup. Raw observed tables must not be joined to the current opening by row number. Use the delayed reader. For event calculations, cap any final duration at the information cutoff and never inspect a subsequent update beyond it.

[Binance public data](https://github.com/binance/binance-public-data), spot kline schema, vendor README reviewed 2026-12-26. Support grade 1 for published field order. The mapping was checked against the local 12-column archives. This is existing historical coverage with newly used fields. It does not establish historical feed latency or actual fills. See [[Data dictionary and provenance card]] for timing requirements. Source corrections, FX size semantics and redistribution permissions remain unresolved. Keep all source and derived rows private.

## Checks before any later reduction

The builder cross-checks every timestamp, eligible open and regime against the prior immutable tapes. The input auditor reconstructs checked OHLC and observation counts and validates both boundaries of every quote slice. Tests cover masks, future price perturbations including peer and adjacent frames, the embargo bar, selected independent formulas and month-boundary reads. No claim is made that every formula has been independently validated. Review the chosen horizons, market applicability, missing inputs and unstable estimators before any downstream selection. See [[Overfitting controls]].
