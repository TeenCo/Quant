# Round 7 parameter catalogue

**2026-12-26 follow-up.** [[Round 7 reduction]] records the completed 437 features and the reduction results. Earlier planning statuses below are historical.

**Implementation update, 2026-12-26.** [[Round 7 feature implementation]] covers all 366 checked-input calculations and prepares the local sources for 71 additional items. The planning inventory below remains the original specification. Strategy reduction has not started.

**Planning only, 2026-12-26.** This inventory contains 714 named items in 58 families. The 366 market feature candidates in the first section can be specified from existing checked prices, clocks and synchronized histories. Some require new calculations. None of the counts measures independent evidence, implemented indicators or trading strategies.

| Use | Items | What to do before reduction |
|---|---:|---|
| Checked prices, calendar, EURUSD quotes and joins | 366 | Define formulas, information clocks, masks and valid markets |
| Local volume, trade and quote files | 71 | Reconcile source rows, units and timestamps with the checked bars |
| Input quality | 22 | Gate access and record exclusions |
| Forecasts and monitoring | 40 | Keep predictions separate from subsequently matured outcomes |
| Rule definitions | 45 | Specify how features become decisions |
| Replay state and policy | 48 | Evaluate in event order |
| Fixed assumptions and stress scenarios | 48 | Freeze baseline, label stresses separately |
| Reporting and duplicate diagnostics | 36 | Use downstream only |
| Partial or unverified context | 38 | Keep outside the primary screen |

See root `round07_catalogue.json` for the same families and item names. The list is deliberately finite. Windows, parameter values and arbitrary formulas can generate indefinitely many variants. No thresholds, strategy quotas or search budget were selected.

## Data boundary

- Use November 2020 through November 2021 inclusive UTC. The active frames are 15m, 30m, 1h, 4h, daily and weekly. Never restore retired 1m or 5m strategies. Weekly EURUSD remains blocked. Weekly AAPL had nine eligible origins and each weekly crypto instrument had three under [[Round 6 readiness]]. Recheck eligibility for every new lookback.
- For an order at open i, use candles through i−2. Match all secondary series to that same cutoff. A known session clock can describe the upcoming decision. Current open availability and price belong to execution. The eventual bar quality, exit and P&L cannot enter an earlier decision.
- For AAPL use checked regular-session bars and the appropriate New York calendar. BTCUSDT and ETHUSDT use Binance spot. Treat these three as long-only. EURUSD uses two-sided Dukascopy quotes and the existing conservative lot grid. Require one adverse instrument tick on both fills, including stress runs, plus the original per-side fees of 1 bp AAPL, 10 bp crypto and 0.35 bp EURUSD. The tick is 0.01 except 0.00001 on EURUSD.
- Keep the [[Seed Round 06]] neural forecast, dynamic sizing, venue constraints, risk controls and exit semantics intact. R-series entries distinguish possible specifications from existing fixed controls. Use the existing [[Strategy parameter reference]] for historical implementations and [[Sequential screening engine]] for current behavior.

## Local evidence and limits

| Source inspected | Scope and implications |
|---|---|
| Checked bars and tape code | Checked CSV headers, screen_context.py, screen_tape.py, screen_risk.py and payoff_network.py. Price, dates, session fields, quality flags, FX ask prices and distribution outputs exist. Volume and depth are absent from current replay bars. Some quality fields remain in the CSV only. |
| AAPL repair Parquet | Thirteen monthly files, 216,702 in-window AAPL rows with positive volume before session and duplicate filtering. Apply the same exclusions as reconcile_screen.py. Upstream venue and adjustment lineage remain unresolved. |
| Binance 15m ZIPs | Thirteen months per symbol. Each raw set had 37,832 rows of 12 fields, including eight rows without positive base volume. Check column semantics, malformed intervals and zero denominators before aggregation. No inferred fill sequence. |
| EURUSD raw Parquet | Thirteen months, 19,903,869 in-window quote records with positive bid and ask sizes and no observed negative spread. Confirm size units and freshness. These are quote observations. |
| SPY | Local July–November 2021 benchmark only. No earlier period substitution. |
| London Strategic Edge | Read-only manifest inspection and one in-window sample page per family confirmed daily stocks, FX, crypto and seven dated series families. Candle samples have timestamp and OHLCV. Series samples have date and value. Historical receipt, initial publication, revisions, field meanings, completeness and rights still require verification. A download timestamp cannot stand in for historical availability. |

All evidence above concerns local field presence. Broader reliability and rights are unresolved. Keep provider rows private. See [[Data dictionary and provenance card]], [[London Strategic Edge]], [[Execution cost validation protocol]] and [[Market microstructure]]. No outside-window observations were used to assess a strategy.

## Checked inputs

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| P01 · Price levels | OHLC | open, high, low, close, high-low midpoint, typical price, OHLC mean, close-weighted price, prior close, log close | Use one price basis per calculation. Preserve raw executable prices separately. |
| P02 · Return legs | OHLC | close-to-close return, log return, open-to-close return, close-to-open gap, open-to-high excursion, open-to-low excursion, high-to-close retracement, low-to-close rebound, tick displacement, absolute return, signed squared return | All legs belong to finished bars. A session gap uses the previous actual close. |
| P03 · Candle geometry | OHLC | signed body, absolute body, full range, body fraction, upper wick length, lower wick length, upper wick share, lower wick share, wick asymmetry, open location, close location, body midpoint displacement | Scale by range or prior volatility. Zero range makes ratios unavailable. |
| P04 · Candle relationships | OHLC | higher high, higher low, lower high, lower low, equal high, equal low, inside bar, outside bar, bullish engulfing, bearish engulfing, body overlap, range overlap, gap up, gap down, gap fill fraction | Compare completed adjacent bars. Equality uses the instrument tick. |
| P05 · Pattern definitions | OHLC | doji, hammer, shooting star, rejection wick, wide-range close, narrowest range, widest range, three-bar reversal, three-bar imbalance zone, consecutive inside bars | Define explicit body and wick cutoffs. A candle pattern cannot identify hidden orders. |
| P06 · Sequence memory | OHLC | return sign word, candle direction word, range expansion word, up-run length, down-run length, flat-run length, alternating direction count, direction persistence, proportion of up bars, up-down transition frequency, sign entropy, run-length percentile | Encode oldest-to-newest order and a tie convention. Measure occupied states before choosing word length. |
| P07 · Momentum | OHLC | cumulative return, lagged return, skipped-recent return, rate of change, absolute momentum, risk-scaled momentum, short-minus-long return, acceleration, momentum decay, directional efficiency, signed path efficiency, return impulse | Declare disjoint versus overlapping lookbacks and decay half-life. |
| P08 · Trend estimation | OHLC | simple moving average, exponential moving average, weighted moving average, double exponential average, triple exponential average, Hull average, adaptive moving average, rolling median, log-price regression slope, regression fit, residual scale, slope change | Specify warmup and initialization. Fit only on past observations. |
| P09 · Trend relationships | OHLC | price-to-average gap, fast-slow spread, crossover direction, bars since crossover, moving average ordering, moving average dispersion, MACD line, MACD signal, MACD histogram, percentage price oscillator, trend age | Share moving averages across transforms. Equivalent expressions need one canonical form. |
| P10 · Directional indicators | OHLC | positive directional movement, negative directional movement, positive directional index, negative directional index, directional index, ADX, ADX change, Aroon up, Aroon down, Aroon oscillator, parabolic stop-and-reverse distance, supertrend distance | Freeze smoothing and initialization. Indicators here use prices and do not change actual exit policy. |
| P11 · Oscillators | OHLC | RSI, stochastic RSI, fast stochastic K, slow stochastic K, stochastic D, Williams percent R, commodity channel index, Chande momentum oscillator, ultimate oscillator, true strength index, detrended price deviation, oscillator divergence | Williams percent R and fast K are offset equivalents on identical inputs. Use only confirmed pivots. |
| P12 · Reversion | OHLC | mean deviation, standardized price displacement, median absolute deviation score, return percentile, distance from rolling median, regression residual, standardized residual, prior extreme reversal, deviation duration, mean crossing count, estimated reversion half-life | Require stable trailing fits and nonzero dispersion. Half-life is undefined outside its model domain. |
| P13 · Channels | OHLC | prior rolling high, prior rolling low, Donchian midpoint, channel position, channel width, Bollinger upper distance, Bollinger lower distance, percent B, Bollinger bandwidth, Keltner channel distance, channel squeeze, channel release | Reference channel for breaks ends before the tested bar. Freeze width and smoothing. |
| P14 · Breaks and retests | OHLC | upside break, downside break, breakout depth, time since breakout, failed breakout, bars beyond level, retest distance, retest hold, retest failure, recovery inside range, close beyond prior extreme | A retest becomes available only after it happens. Never backdate the result to the break. |
| P15 · Price structure | OHLC | confirmed pivot high, confirmed pivot low, pivot age, distance to last pivot, swing magnitude, swing duration, swing retracement, support touch count, resistance touch count, level rejection, distance to round price, confirmed double top, confirmed double bottom | Timestamp pivots after right-hand confirmation. Use tick-aware level tolerances. |
| P16 · Range and volatility | OHLC | true range, average true range, normalized ATR, mean fractional range, log-return deviation, realized variance, realized volatility, absolute variation, Parkinson range variance, Garman-Klass variance, Rogers-Satchell variance, overnight variance, intraday variance | Specify sampling frequency and session breaks. Estimators are conditional proxies. |
| P17 · Volatility dynamics | OHLC | fast-slow volatility ratio, volatility percentile, volatility of volatility, range expansion, range compression, squeeze duration, volatility shock, time since shock, squared return autocorrelation, absolute return autocorrelation, realized vol change, high-low range clustering | Compare with a trailing baseline. Separate bar duration from elapsed time. |
| P18 · Tails and asymmetry | OHLC | upside semivariance, downside semivariance, semivariance ratio, skewness, excess kurtosis, lower quantile, upper quantile, interquantile range, historical loss quantile, expected shortfall proxy, jump count, largest absolute move, bipower variation, jump variation proxy | Require adequate trailing tail observations and contiguous returns. These are past summaries. |
| P19 · Path dependence | OHLC | price drawdown, price run-up, time underwater, time since high, time since low, recovery fraction, path length, directional change count, choppiness, variance ratio, lagged return autocorrelation, rolling sign correlation, permutation entropy, Hurst estimate | Distinguish price paths from account outcomes. Flag unstable short-sample estimates. |
| P20 · Regime state | OHLC | existing volatility flag, existing trend flag, existing range flag, trend direction, trend strength band, volatility band, regime age, regime transition, transition count, time since regime switch, conditional state frequency, online change alarm | Current precedence is volatile then trending then ranging. Any new threshold is a separate hypothesis. |
| P21 · Causal filters | OHLC | exponential smoother level, median filter level, Kalman local level, Kalman innovation, trailing Haar detail, endpoint polynomial slope, trailing Fourier low-pass residual, dominant trailing period, filtered trend agreement | Trailing or endpoint estimates only. No centered filters or whole-sample decomposition. |
| T01 · Clock and calendar | Clock | UTC hour, minute of day, local session hour, weekday, trading day of month, month, quarter, week of month, first trading day, last trading day, month end distance, quarter end distance, weekend flag, hour sine, hour cosine | Use the actual venue calendar known at decision time. Thirteen months cannot establish annual recurrence. |
| T02 · Session geometry | Clock | bars since scheduled open, time to scheduled close, session fraction, initial hour flag, closing hour flag, overnight gap duration, shortened session flag, holiday adjacency, daylight saving offset, Asia window, London window, New York window, London-New York overlap | Windows are timezone definitions. Elapsed time to the next recorded trade would leak. |
| T03 · Completed session context | OHLC | prior session high distance, prior session low distance, prior session close distance, prior session return, prior week range, prior week return, prior month return, opening range break, opening range width, session return to cutoff, session high to cutoff, session low to cutoff, same-clock seasonal deviation | Opening range must have finished by the information cutoff. Never use final session statistics early. |
| T04 · Higher timeframe | Join | higher-frame trend, higher-frame volatility, higher-frame regime, distance to higher-frame high, distance to higher-frame low, higher-frame return, higher-frame breakout, cross-frame agreement, cross-frame conflict, short-long volatility ratio, age of higher close | Use a completed, fresh, clean higher bar. Existing four-bar confirmation changes forecast inputs. |
| T05 · Lower timeframe summaries | Join | intrabar return dispersion, intrabar directional balance, intrabar range concentration, location of sub-bar high, location of sub-bar low, first-to-last sub-bar reversal, sub-bar path efficiency, realized variance within parent | Use closed eligible child bars within a finished parent. Finest permitted strategy frame is 15m. |
| X01 · Relative value | Join | peer return, relative return, price ratio, log-price spread, pair spread change, standardized spread, pair spread percentile, spread slope, peer divergence duration, spread crossing count, spread reversion estimate | BTC and ETH share the cleanest clock. Require exact matched windows and consistent quote conventions. |
| X02 · Co-movement | Join | rolling covariance, rolling correlation, absolute correlation, rank correlation, downside correlation, upside correlation, correlation change, correlation instability, rolling beta, beta residual, residual volatility, hedge ratio, residual displacement | Fit parameters on prior paired observations. Pair relationships do not authorize a second trade leg. |
| X03 · Lead and lag | Join | lagged peer momentum, lagged peer shock, follower response, peer breakout confirmation, directional disagreement, lead-lag correlation, relative acceleration, joint high-volatility flag, conditional co-jump rate, lagged spillover estimate | Require synchronized past intervals. Never select direction or lag using future fit. |
| X04 · Small baskets | Join | equal-weight peer return, relative strength rank, breadth above average, advancing fraction, dispersion of returns, median peer shock, common factor exposure, first-component residual, market-neutral residual proxy | Fix the peer set before observations. Four instruments provide limited breadth. AAPL has different hours. |
| Q01 · FX bid and ask bars | FX | bid close, ask close, midpoint close, closing spread, opening spread of completed bar, spread in ticks, relative spread, spread change, spread percentile, spread expansion, bid-ask return divergence, spread-to-range ratio, spread-to-volatility ratio | Only simultaneous endpoints give point spreads. High ask minus low bid is not a simultaneous spread. |

## Quality checks

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| Q02 · Bar reliability | Quality | prior gap flag, partial bar flag, unavailable open flag, prior missing close, repeated close count, consecutive clean bars, observed fraction, first observation lag, last observation age, longest quote silence, stale peer age, missing feature mask | Preserve existing gates. Some fields require joining checked CSV diagnostics. Current entry availability is an execution gate. |
| Q03 · Clock and lineage checks | Quality | source identifier, input checksum, session anchor, expected bucket count, observed bucket count, calendar mismatch flag, duplicate conflict flag, timestamp ordering flag, warmup completeness, effective sample count | Audit only. Never condition a rule on future data defects or retrospectively known source changes. |

## Local rebuild

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| V01 · Activity and turnover | Volume | base volume, share volume, quote turnover, estimated dollar turnover, volume change, relative volume, same-clock relative volume, rolling volume rank, volume surprise, volume trend, volume burst duration, cumulative session volume to cutoff | Aggregate source rows to checked sessions. AAPL price times shares is a turnover proxy. |
| V02 · Volume-weighted levels | Volume | rolling VWAP, session VWAP, anchored VWAP, distance to VWAP, VWAP slope, VWAP deviation bands, volume-weighted moving average, volume-weighted return, volume by price bin, high-volume zone distance | Binance quote sum divided by base sum where valid. AAPL OHLCV permits approximations only. Anchor must be known. |
| V03 · Price and activity interaction | Volume | on-balance volume, money flow index, accumulation distribution line, Chaikin money flow, Chaikin oscillator, volume-price trend, force index, ease of movement, return-volume correlation, breakout volume confirmation, price-volume divergence, absolute return per dollar traded | Declare zero-volume policy. Bar direction estimates cannot identify actual aggressor flow. |
| V04 · Binance trade fields | Crypto | trade count, trades per second, average base trade, average quote trade, taker buy base share, taker buy quote share, inferred taker sell volume, signed taker flow, cumulative flow delta, flow persistence, flow-price divergence, price change per unit flow | Confirm headerless column mapping and malformed buckets first. No individual trade sequence or book depth. |
| V05 · FX quote activity | Ticks | update count, updates per second, interquote duration, duration dispersion, longest silence, midquote change count, bid change rate, ask change rate, time-weighted spread, median spread, tail spread, locked quote fraction, spread recovery time, midquote reversal rate | Rebuild from timestamp-ordered quotes. Respect equal-time order and cap stale durations. Quote count is not trade count. |
| V06 · FX displayed size | Ticks | bid size, ask size, top size sum, size imbalance, size ratio, size change, size-weighted midpoint, midpoint deviation, imbalance persistence, time-weighted imbalance, price-level size depletion proxy | Confirm units and venue semantics. No attribution to executions, cancellations or deeper liquidity. |

## Forecast and monitoring

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| N01 · Cached payoff outputs | Forecast | history count, win probability, loss probability, flat probability, conditional gain bps, conditional loss bps, expected reward-risk ratio, expected net bps, uncertainty bps, adverse probability, fifth percentile, median payoff, ninety-fifth percentile, bucket mass vector, bucket conditional payoff vector | Read both sides and both neural and frequency forecasts. Each vector has 15 buckets. Preserve model and learning order. |
| N02 · Derived probability summaries | Forecast | win-loss probability gap, predictive entropy, largest bucket mass, downside tail mass, upside tail mass, expected negative contribution, expected positive contribution, interval width, quantile asymmetry, expected value to uncertainty, direction disagreement, neural-frequency probability gap, neural-frequency expectation gap, forecast drift | Respect bucket boundaries and undefined ratios. Forecasts remain sizing and diagnostic inputs under current policy. |
| N03 · Matured forecast monitoring | Matured | rolling Brier score, adverse Brier score, rolling log loss, absolute payoff error, realized interval coverage, forecast bias, calibration bin error, matured sample count, time since update, forecast error drift, neural versus frequency loss difference | Only after label maturity and quality checks. Diagnostics on actual fills are path-dependent and cannot enter a shared tape. |

## Rule definition

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| R01 · Signal grammar | Policy | family, side mapping, state priority, neutral action, continuation mapping, reversal mapping, conjunction, disjunction, quorum, signed margin, veto, tie policy, missing-input policy, state word length, interaction order | Keep fixed definitions separately from features. Missing inputs default to abstention. Preserve all aliases. |
| R02 · Transform arguments | Policy | lookback bars, lookback duration, minimum history, fast window, slow window, smoothing method, half-life, lag bars, lag seconds, maximum age, input price, normalization, clipping limit, comparison operator, threshold, band width, quantile cutoff, denominator floor | Use units and precise endpoint inclusions. No numeric grid has been authorized by this inventory. |
| R03 · Entry timing and memory | Policy | confirmation length, persistence rule, signal transition, hysteresis, cooldown, re-entry delay, minimum spacing, expiry bars, maximum entries per session, scheduled blackout, same-bar re-entry policy, direction lock | Pure signal memory can be precomputed. Memory triggered by a fill or a loss belongs in replay. |

## Replay state and policy

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| R04 · Position and account state | Path | held side, units, position age, entry price, current mark, current stop, current target, remaining holding time, open P&L, realized balance, marked equity, equity peak, drawdown, drawdown duration, remaining risk capacity, halt flag, prior rejection reason | Read only state already established in event order. Never share across different histories. |
| R05 · Exit policy | Path | stop distance, target distance, trailing distance, holding limit, distance unit, risk lookback, trailing activation, break-even trigger, profit lock, signal reversal exit, regime change exit, session close exit, timed exit, forced risk exit, terminal liquidation | The final three include existing mandatory behavior. New exits need new labels and forecast tapes. No change to adverse intrabar priority. |
| R06 · Sizing and portfolio limits | Path | starting equity, capital fraction, per-entry risk, single-symbol cap, gross cap, cluster cap, portfolio stop-risk cap, annual notional budget, drawdown halt threshold, correlation window, correlation threshold, exposure grouping, simultaneous order priority, probability multiplier, adverse probability discount, lot rounding | Freeze production assumptions. Alternative sizing is a matched control. Correlation inputs may be cached but actual holdings cannot. |

## Fixed assumptions

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| R07 · Execution constraints | Fixed | adverse ticks per side, fee per side, observed quote side, extra spread assumption, minimum units, maximum units, quantity increment, step effective time, minimum notional, short permission, available open, adverse barrier tie, gap handling, exit size check | Mandatory constraints. Neither one adverse tick per fill nor fees can be optimized away. Reject unsupported shortcuts. |
| R09 · Model configuration | Fixed | forecast input set, feature ordering, encoder seed, hidden width, payoff bucket edges, adverse label definition, model update order, label maturity clock, score eligibility, frequency prior, training history cutoff | Version metadata for reproducibility. Changing a model dependency invalidates caches. No hyperparameter search. |

## Stress only

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| R08 · Stress and capacity assumptions | Stress | extra slippage ticks, fee surcharge, extra spread, signal delay, delayed execution, reduced participation, wider order minimum, coarser lot step, quote staleness stress, missed fill scenario, order size to volume ratio | Keep baseline costs in every stress. Participation needs verified volume. Scenarios cannot establish historical fill probabilities. |
| R10 · Synthetic scenarios | Stress | historical bootstrap, moving-block bootstrap, Gaussian path, volatility recursion, sign transition model, drift uncertainty, jumps, paired return copula, burst process, path count, horizon, random seed | Research scenarios only. Fit to prior clean data within the window. Never count simulated outcomes as new observed evidence. |

## Audit only

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| D01 · Post-replay metrics | Audit | net return, annualized Sharpe, maximum drawdown, trades, wins, losses, gross wins, gross losses, profit factor, realized reward-risk, fees paid, tick cost, cash decisions, occupied bars, peak entry exposure, peak entry risk, suspect trades, rejected exits, block profit, profit excluding largest win | Reporting and later predeclared tests only. Never feed performance or final trade outcomes into feature construction. |
| D02 · Reduction diagnostics | Audit | reachable states, valid origin count, unique feature values, missing-mask fingerprint, predicate fingerprint, signed schedule fingerprint, executed path fingerprint, signal disagreement, entry overlap, holding overlap, exposure overlap, return correlation, downside dependence, effective rank, cluster membership, alias multiplicity | Only exact equality permits lossless collapse. Keep denominators, masks, canonical IDs and all attempted hypotheses. No independence claim. |

## Restricted context

| ID and family | Inputs | Named items | Use and limits |
|---|---|---|---|
| E01 · SPY context | Partial | prior SPY return, AAPL excess return, prior rolling beta, AAPL market residual, benchmark drawdown, market direction agreement | Only July through November 2021 locally matched for the earlier benchmark. Check adjustment and close availability before use. No full-window backfill. |
| E02 · LSE daily peers | External | FX basket strength, crypto basket breadth, stock breadth, peer dispersion, daily relative strength, cross-sectional return rank, equal-weight market factor, daily volatility factor, lagged market shock | Daily FX, crypto and stock samples only. Validate point-in-time membership, corporate actions, source calendars, USD versus USDT and publication clocks. |
| E03 · Rates and credit | External | rate level, basis-point change, curve slope, curve curvature, tenor spread, cross-country differential, real-rate proxy, credit spread, credit spread change, corporate versus sovereign spread, bond future return, carry proxy | Sampled series have date and value. Verify yield versus price, scale, tenor, comparable issuers, futures roll and release availability. |
| E04 · Economics and FX derivatives | External | first-release level, release change, growth rate, days since release, release age, revision size, event proximity, forward points, forward premium, implied carry differential, tenor slope | Only where semantics and as-of vintages are established. Revision size needs at least two vintages. Surprise needs an independent pre-release consensus. |

## What remains excluded

No verified in-window full order book, queue positions, cancellations, hidden liquidity, options chains or Greeks, perpetual funding, open interest, liquidation feed, pre-release economic consensus, reliable earnings timestamps, borrow availability, broker fill history or point-in-time news and sentiment were established. Preserve these as missing. Existing loaders and a later Bybit archive cannot fill those gaps.

## How to avoid multiplying the workload

1. Give each definition a source, symbol, frame, price side, formula version, unit, lag, minimum history, window, adjustment convention, availability clock, invalid-value mask and cache dependency. For example, a 12-bar return at open i uses C[i−2] / C[i−14] − 1. Its context must pass the existing clean-history check.
2. Compute shared primitives once. For example, close location is (C−L)/(H−L) when H exceeds L. The same value expressed as a percentage requires a corresponding threshold conversion. A confirmed pivot needs a later availability timestamp than the historical extreme.
3. Reject impossible combinations first. A 15m parent has no active lower frame. An AAPL peer window cannot be assumed to line up with a continuous crypto interval. A 200-bar weekly input cannot warm up inside this window. A missing quote is never zero spread.
4. Collapse exact aliases only after checking identical applicability, masks, timing, decision semantics and execution dependencies. Keep a mapping of every attempted rule to its representative. A hash can locate candidates for equality checks. Differences in cash or rejection records may survive identical trades.
5. Keep correlation and clustering separate from exact duplicates. Similar paths can diverge under stress. Use [[Overfitting controls]] and [[ML validation]] before making any independence claim. Changing forecast features, training eligibility, label policy or exit rules invalidates shared forecasts as described in [[Batch replay efficiency]].

The 37-state example and its 3³⁷ assignments are hypothetical. This catalogue does not choose those states or justify enumerating them. No reduction, screening, calibration or ranking was run.
