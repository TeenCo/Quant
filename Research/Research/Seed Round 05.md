# Seed 5 · neural sizing across eight timeframes

The 2026-12-26 screen counted 100,000,000,000 rule, market, side and timeframe configurations, including 86,462,554,908 distinct signed schedules within groups. It found 13,409,124,823 positive configurations and 6,609,780,553 preliminary passes. Of those passes, 5,700,528,319 schedules were distinct. The review set holds 747 examples. These related paths share price histories and a common signal library. No independent statistical validation occurred.

## All configurations

Each frame combines 12.5 billion configurations across AAPL, EURUSD, BTCUSDT and ETHUSDT in both directions. Mean net is cumulative on a $10,000 account. Profit factor uses pooled net winning dollars over absolute net losing dollars. Realized R:R divides average net win by absolute average net loss and excludes flat trades. These pooled statistics weight repeated schedules and frequently traded paths. Positions close at the end of their entry bar. There is no preset target or stop.

|Frame|Distinct passes|Retained|Mean net|Pooled PF|Realized R:R|
|---|---:|---:|---:|---:|---:|
|1m|0|0|−0.925%|0.062|0.713|
|5m|0|0|−1.212%|0.229|0.846|
|15m|0|0|−1.437%|0.397|0.880|
|30m|4,865|32|−1.556%|0.510|0.913|
|1h|174,768,852|61|−1.638%|0.614|0.930|
|4h|1,400,407,729|203|−1.657%|0.792|0.969|
|1d|4,063,661,611|256|−0.502%|0.912|0.969|
|1w|61,685,262|195|−0.003%|0.996|1.007|

## Retained medians

Each column is a separate median. Sharpe uses zero-yield cash bars, sample standard deviation and nominal bars per year. Drawdown uses bar-close equity. Cash includes unavailable opens. Results reflect the screen's eligibility and diversity filters.

|Frame|Net|Sharpe|Max DD|Trades|Cash bars|PF|Realized R:R|Mean position|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|30m|0.022%|0.24|0.107%|862.5|2647.5|1.02|1.09|$91|
|1h|0.058%|0.27|0.184%|626|1010|1.03|1.05|$199|
|4h|0.229%|0.35|0.579%|697|958|1.04|1.09|$192|
|1d|0.499%|0.54|0.792%|132|180|1.14|1.07|$517|
|1w|0.504%|1.02|0.375%|30|18|1.60|1.15|$293|

## Sizing and chronology

From November 2020 through November 2021 inclusive UTC, each market and frame uses eight warmup bars and features ending two bars before entry. The three-class network in [[Round 03 probability forecasts]] starts fresh for each series with 24 inputs. Updates use only matured available bars. It estimates the probability of a net win by side and of neither direction winning. The sizing rule applies from the initial prior. Scoring begins after 30 matured labels. The pooled binary Brier score was 0.098903 versus 0.098897 for historical frequencies, dominated by minute bars. This does not establish a neural gain.

The notional cap is the least of $2,000, $500,000 divided by nominal annual bars, and $25 divided by the last six bars' mean high-low range relative to open. Multiply by 0.25 plus 0.75 times the side's predicted probability. This limits exposure and budgets entry turnover. The $25 range proxy gives no guarantee on realized losses. The neural model controls size inside fixed limits. It does not learn exit rules. See [[Portfolio construction and estimation risk]].

Costs match [[Seed Round 04]]. Every fill carries one adverse tick, 0.01 for AAPL and Binance spot pairs, 0.00001 for EURUSD. Per-side fees are 1, 10 and 0.35 bp respectively. Fractional orders as small as $0.24 may be infeasible. Dukascopy bid bars omit the ask spread. Borrow, funding, impact and exchange order minima are unmodeled. Shorts are hypothetical. Private inputs stay outside the vault.

## Design and verification

Unlike the prior seven-vote screen, this uses four mutually exclusive states from lagged return sign and range expansion. Each state picks a majority of three signed lagged conditions from a fixed library. Choice counts are 250, 250, 250 and 100. Disjoint states and precomputed sizing allow exact integer addition of trade results rounded to one millionth of a dollar. The engine counts each combination with bitsets. It stores component totals and counts. Only retained paths get individual Sharpe and drawdown replays.

Keep the 30-trade minimum, positive net in two of three chronological blocks and positive net after removing the largest winning trade. Sample one distinct passing completion per first pair in fixed order, then retain up to 32 per group with at least 12% of bars differing from each prior retained schedule. No performance rankings or tuning. The audit directly enumerated 25.6 million checks across the groups, verified retained paths and ran 30 passing tests.

Missing expected minutes affect several frames. All AAPL and EURUSD weekly bars and 254 of 269 AAPL four-hour bars were incomplete. Weekly histories have 56 bars before warmup. The screen uses observed closes even on partial bars. See market_data/seed_05/quality.csv for coverage. The legacy daily loader lacks completeness flags. Before inference, assess missing-bar sensitivity, executable sizes and matched fixed-size controls under [[Edge validation]].
