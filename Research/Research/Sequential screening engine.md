# Sequential screening engine

The 2026-12-26 update implements [[Pre Round 6 review]] with a fixed chronological portfolio replay. It leaves [[Seed Round 05]] intact. No Round 6 launch, parameter search, reward adjustment, ranking or performance-based retention occurred. One replay evaluates one declared rule per traded symbol. See ENGINE.md for the plan format.

## What changed

|Area|Behavior|
|---|---|
|Data quality|Check ordering, UTC bounds, OHLC, missing opens, partial bars, absent final minutes, recorded gaps and repeated closes. Report suspicious outcomes and exclude them from neural updates and scoring.|
|Payoff distribution|Estimate net payoff probabilities and conditional moments in 15 buckets, including flat and two open tails.|
|Expected value|Combine conditional gain and loss with their probabilities. Net labels include fees, spread assumptions and adverse ticks.|
|Exits|Initial stop, profit target, trailing stop based on previous closes, holding limit, drawdown halt liquidation and terminal close.|
|Regimes|Flag volatile conditions using recent range expansion. Otherwise distinguish trending from ranging using signed movement relative to total movement.|
|Multiple timeframes|Optionally require directional agreement from four completed higher-frame bars. Reject stale or incomplete context.|
|Portfolio risk|Check order increments, order minima, gross and correlated exposure, aggregate stop risk and drawdown. Record cash and rejection reasons.|
|Signal families|Momentum, mean reversion, breakout, volatility expansion, relative momentum, log-ratio reversion and order-book imbalance with flow confirmation.|

Relative and spread signals use synchronized peer data to trade one instrument. A peer hedge is not executed. The spread rule is a statistical-arbitrage hypothesis without a stationarity claim. Microstructure requires externally supplied, timestamped imbalance and signed flow. That path has synthetic test coverage only.

## What the neural outputs mean

Each symbol and side has a separate fixed nonlinear encoder with 24 seeded tanh units. Positive activation weights accumulate counts, net return moments and adverse events from completed hypothetical trades at eligible origins. The model uses a symmetric prior of one observation across the bins. A frequency-only readout uses identical labels and prior. No optimizer or tuning loop runs. Similar histories get greater weight. Probabilities remain experimental.

|Output|Definition|
|---|---|
|Win probability|Probability of positive net return, with separate loss and flat probabilities|
|Expected winning magnitude|Conditional average positive net basis points|
|Expected losing magnitude|Absolute conditional average negative net basis points|
|Forecast R:R|Conditional gain divided by conditional loss magnitude|
|Uncertainty|Predictive standard deviation in basis points and approximate 5th, 50th and 95th percentiles from bucket means|
|Adverse probability|Probability the adverse bar extreme reaches half the initial stop distance during the modeled holding period|
|Net expected value|Win probability times gain less loss probability times loss magnitude|

The adverse event uses bar extremes including the exit bar, with the opening price used for gap exits. Intrabar event order can be ambiguous. Uncertainty describes payoff dispersion, not parameter confidence. A forecast is scored after 30 completed observations when the actual exit follows the modeled policy. Terminal and risk-halt exits are excluded from scoring. Overlapping hypothetical trades are dependent. See [[Forecast evaluation]], [[Supervised loss and calibration]] and [[Portfolio construction and estimation risk]].

## Timing and limitations

The active universe is AAPL, EURUSD and Binance BTCUSDT and ETHUSDT spot in 15m, 30m, 1h, 4h, 1d and 1w. Observations must lie between 2020-11-01 and the exclusive 2021-12-01 UTC boundary. Candles end at least one full bar before entry. Features require 13 clean observations. Higher and peer series must be available at the same information cutoff. Book inputs use a separate pre-open clock. Data quality learned at the end of a trade cannot cancel its entry. Suspect fills remain in account diagnostics. No missing prices are invented to create a signal.

All 24 series loaded. Under these checks, AAPL 1h, 4h, 1d and 1w and EURUSD 4h, 1d and 1w had no eligible origins. Each crypto weekly series had three. Missing minute observations require source and calendar reconciliation. Daily AAPL had 268 partial bars and 11 missing final minutes out of 272. EURUSD daily had two missing final minutes. Do not equate every absent minute with a corrupted price. An observed market may have had no trade during a minute.

Every entry and exit pays one adverse tick. Fees per side are 1 bp for AAPL, 0.35 bp for EURUSD and 10 bp for crypto. Ticks are 0.01 except EURUSD at 0.00001. EURUSD daily uses the existing ask snapshot. Other spread assumptions and order constraints are supplied by the plan. Unverified fractional sizes, short availability, funding, borrow, impact, price granularity and venue-specific capacity limit interpretation. Keep observations and ledgers private.

## Bounded verification

The fixed two-week BTC and ETH hourly fixture ran from 2021-08-01 to the exclusive 2021-08-15 UTC boundary. It used BTC momentum with 4h confirmation and ETH spread reversion against BTC. Fractional sizing and zero additional spread were simulation assumptions. The replay produced 101 trades, 358 flat symbol decisions, 85 scored outcomes and one suspect trade. Net return was −0.0910%, annualized daily Sharpe −10.72, maximum marked drawdown 0.1058%, profit factor 0.534 and realized R:R 0.815. Fees were $5.20 and tick cost $0.0133. The short sample makes the annualized statistic unstable.

Neural win Brier was 0.24237 against 0.24208 for frequency. Net expectation mean absolute error was 110.11 versus 110.25 bp. These checks verify plumbing only. All 50 targeted tests passed. Before screening, check the coverage exceptions and define a chronological comparison with controls following [[Edge validation]]. The sequential path has no demonstrated billion-rule throughput.
