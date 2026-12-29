# Neural supervisor diagnosis after Seed Round 02

The original guided search trailed random on median net and Sharpe in three of four groups. The evidence points to weak transfer of training scores, limited learning opportunities and different exposure by month. It does not establish a persistent disadvantage. Keep random search as the control. No strategy is promoted and Seed Round 3 remains on hold.

## What went wrong

1. **The competition mixed several methods.** Of 100 guided winners, 34 came from the network, 42 from random exploration and 24 from other operators. The first ten draws differed between arms. The shared-start test below removes mutation and other operators. With legacy scoring, the network still trails on median net in three groups, though ETH long has a positive mean paired gap. Operator mix and starting draws can change the size of the gap.
2. **The network gets very few chances to learn.** The 19,012-parameter model makes two informed batches per search. A final fit cannot change a choice already made. The million training specifications never become a million network labels. The original targets are profit, negative drawdown, consistency and entry-day accuracy. Final selection instead combines training Sharpe, win share of P&L, trade count, drawdown, concentration and neighbor stability. A neural proposal was more likely than a random control proposal to pass training gates in batches two and three, yet its average subsequent monthly return was slightly worse. The weak score correlation below supports a generalization problem. It cannot isolate model capacity as a cause.
3. **Costs do not explain the shortfall.** The original guided arm paid less on average in every group. BTC long's mean gap of −2.27 percentage points coincided with −2.87 points of monthly exposure difference valued at passive returns. BTC short and ETH long trailed despite a favorable exposure proxy. Trade timing, barriers, turnover and unmatched intraday exposure all enter the residual. ETH short lost less in both comparisons with the old objective.
4. **Duplication is concentrated before shortlisting.** Nearly half of the grid adds no new fill path. Only 290 repeated slots remain within the 20 shortlists. Exact duplicates alone look unlikely to account for the difference between arms. Similar but nonidentical trades can still be highly correlated.

## Behavior audit

Replayed all 5,120,000 training paths and checked trade counts and dollar P&L against the registered cubes to 0.0000001 dollars. Count each configuration once by joining its five fold signatures within symbol and side. Schedules use packed daily entry and exit flags. Fill signatures use 128-bit BLAKE2b on the full sequence of double-precision entry and exit prices including zeros. Collision risk is negligible but nonzero. Identical prices and dates count together even if exit reasons differ. Counts describe realized training histories, not independent trials. No joint signature is used to make a training decision.

## Paired experiment

Reused [[Seed Round 02]] registrations, frozen shortlists and seeds 52–56. Each training period spans eight months with 50 warmup bars, followed by one flat-start month from July through November 2021. Binance spot BTCUSDT and ETHUSDT daily candles only, November 2020 through November 2021 UTC. Simulated shorts omit borrow and funding. Receipt times, gaps, rights for redistribution, survivorship, spread, capacity and market impact remain unverified. Keep observations private. See [[Strategy engine development]] and [[Execution costs and market impact]].

Every path uses 10,000 capital, 2,000 entry notional, 10 bp fees per fill and one adverse 0.01 tick at entry and exit. Guided and random denote the historical arms. The legacy_net and adjusted_net controls use ten identical opening draws to the random arm, then up to eight network and two exploration slots per batch of ten. Both random controls reuse all 30 original random draws. Reproduced all 100 original random winners and reconciled metrics on all 40 historical paths. The controlled comparison removes adaptive operators. Forward returns for unselected proposals are diagnostic only.

The new TrainingPool defaults to an adjusted reward. Calculate the same-direction passive net from first usable training open to final training close with identical costs. Subtract the positive part of that return times the fraction of bars touched from the strategy's net account return. Any day with an open position or fill counts once, including opening exits and same-day trades. This overstates duration for some fills. Retain all original eligibility and safety gates, reject nonpositive excess and rank survivors by excess. The network replaces its profit target with excess. The other three targets remain. This combines a label and selector change. The full passive and SPY promotion hurdle stays unchanged. No adjusted group reached three passing seeds. Both adjusted ETH long arms sat out July for every seed.

BTC long was the clearest improvement against the adjusted random control. Its median net only matched the original random baseline to two decimals. Adjusted neural mean net fell versus the legacy neural control in both ETH groups. All four adjusted neural versus adjusted random intervals contain zero. Treat this as a diagnostic feature pending fresh validation.

## Reading the evidence

Each performance column is a separate median over five seeds. Net covers 153 days. Sharpe uses daily marked equity, zero cash yield and square root of 365. Max DD uses daily closing equity. PF divides net winning dollars by absolute net losing dollars. Touched is bar occupancy. Cash counts abstentions out of 25 monthly choices and pass counts seeds beating the original hurdle. Source rows exclude batch one. Control means the random arm and random means guided exploration. Proposal averages include repetitions and correlated observations.

Pair gaps are first minus second in percentage points, averaged over matched seeds. Wins count positive seed differences. Cost gap measures fees plus ticks over initial capital, already charged in net. The descriptive exposure proxy sums signed monthly passive returns times occupancy. Residual subtracts the proxy gap from the net gap. The training reward separately floors passive at zero. Intervals use 4,999 circular block draws of synchronized daily dollar changes divided by initial capital, averaging seeds before resampling. These exploratory 95% ranges omit retraining and multiple-testing adjustment. The same months have been inspected repeatedly. Follow [[ML validation]] and [[Selection-aware inference for strategy search]] before making any promotion claim.

| Market | Schedules | Fills |
|---|---|---|
| BTCUSDT-long | 115600 | 146272 |
| BTCUSDT-short | 115317 | 150287 |
| ETHUSDT-long | 88438 | 117344 |
| ETHUSDT-short | 81169 | 112486 |
| Total | 400524 | 526389 |

Within the 20 shortlists, 4830 of 5,120 slots had distinct fill paths, ranging from 234 to 248 per 256.

Median Pearson correlation of admitted scores and next-month returns across 200 batches of 30 proposals was 0.073.

| Market | Arm | Net | Sharpe | Max DD | Trades | PF | Touched | Cash | Pass |
|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT-long | guided | 2.15% | 0.67 | 3.76% | 31 | 1.18 | 54.25% | 0 | 0 |
| BTCUSDT-long | random | 6.80% | 1.84 | 2.92% | 41 | 1.48 | 56.86% | 0 | 0 |
| BTCUSDT-long | legacy_net | 4.87% | 1.38 | 2.98% | 33 | 1.33 | 54.25% | 0 | 0 |
| BTCUSDT-long | adjusted_net | 6.80% | 1.77 | 3.03% | 33 | 1.61 | 56.21% | 0 | 0 |
| BTCUSDT-long | adjusted_random | 4.62% | 1.23 | 3.25% | 30 | 1.37 | 50.98% | 0 | 0 |
| BTCUSDT-short | guided | -1.28% | -0.32 | 5.58% | 31 | 0.9 | 50.98% | 0 | 0 |
| BTCUSDT-short | random | 1.67% | 0.47 | 5.80% | 39 | 1.13 | 66.67% | 0 | 2 |
| BTCUSDT-short | legacy_net | -1.78% | -0.39 | 7.26% | 45 | 0.91 | 68.63% | 0 | 1 |
| BTCUSDT-short | adjusted_net | -1.04% | -0.22 | 7.08% | 32 | 0.92 | 65.36% | 0 | 1 |
| BTCUSDT-short | adjusted_random | 0.45% | 0.17 | 7.26% | 30 | 1.04 | 59.48% | 0 | 1 |
| ETHUSDT-long | guided | 2.71% | 0.6 | 4.56% | 55 | 1.11 | 58.17% | 0 | 0 |
| ETHUSDT-long | random | 4.67% | 1.06 | 6.49% | 56 | 1.23 | 58.82% | 0 | 0 |
| ETHUSDT-long | legacy_net | 3.15% | 0.81 | 4.68% | 38 | 1.21 | 50.33% | 0 | 0 |
| ETHUSDT-long | adjusted_net | 2.11% | 0.54 | 5.09% | 38 | 1.16 | 50.33% | 5 | 0 |
| ETHUSDT-long | adjusted_random | 2.89% | 0.67 | 6.66% | 39 | 1.14 | 49.02% | 5 | 0 |
| ETHUSDT-short | guided | -2.22% | -0.72 | 4.92% | 43 | 0.82 | 33.33% | 0 | 0 |
| ETHUSDT-short | random | -5.52% | -1.69 | 7.76% | 46 | 0.62 | 44.44% | 0 | 0 |
| ETHUSDT-short | legacy_net | -2.26% | -0.54 | 6.66% | 38 | 0.84 | 37.91% | 0 | 0 |
| ETHUSDT-short | adjusted_net | -4.51% | -1.11 | 7.35% | 29 | 0.68 | 28.76% | 0 | 0 |
| ETHUSDT-short | adjusted_random | -4.62% | -1.36 | 8.01% | 29 | 0.63 | 28.76% | 0 | 0 |

| Source | Later picks | Admitted | Selected | Mean next month |
|---|---|---|---|---|
| bayesian | 206 | 57.28% | 7 | -0.12% |
| control | 2000 | 61.95% | 75 | -0.03% |
| genetic | 242 | 71.49% | 6 | 0.28% |
| neural | 801 | 65.17% | 34 | -0.10% |
| program | 195 | 48.72% | 6 | -0.05% |
| random | 400 | 59.25% | 17 | -0.02% |
| symbolic | 156 | 37.18% | 5 | -0.19% |

guided median eligible samples at each decision 10.0, 20.0.
random median eligible samples at each decision 10.0, 20.0.

| Market | Pair | Net gap | Wins | Cost gap | Exposure proxy gap | Residual | 5d interval | 10d interval |
|---|---|---|---|---|---|---|---|---|
| BTCUSDT-long | guided vs random | -2.27% | 2 | -0.42% | -2.87% | 0.60% | -6.32% to 1.80% | -5.53% to 1.36% |
| BTCUSDT-short | guided vs random | -1.97% | 1 | -0.19% | 2.59% | -4.56% | -5.87% to 1.76% | -5.95% to 1.87% |
| ETHUSDT-long | guided vs random | -0.96% | 2 | -0.01% | 1.35% | -2.30% | -7.47% to 5.90% | -8.21% to 6.05% |
| ETHUSDT-short | guided vs random | 3.20% | 4 | -0.32% | 1.58% | 1.62% | 0.34% to 6.18% | 0.35% to 6.41% |
| BTCUSDT-long | legacy_net vs random | -1.44% | 1 | -0.25% | 0.07% | -1.51% | -4.40% to 1.72% | -4.30% to 1.74% |
| BTCUSDT-short | legacy_net vs random | -1.55% | 2 | 0.28% | 0.32% | -1.87% | -5.49% to 2.11% | -4.72% to 1.61% |
| ETHUSDT-long | legacy_net vs random | 0.57% | 3 | -0.34% | -2.73% | 3.29% | -3.35% to 4.37% | -3.29% to 4.64% |
| ETHUSDT-short | legacy_net vs random | 3.44% | 5 | -0.18% | 0.66% | 2.79% | 0.47% to 6.40% | 0.70% to 6.46% |
| BTCUSDT-long | adjusted_net vs adjusted_random | 3.68% | 3 | 0.10% | 1.32% | 2.36% | -0.70% to 8.16% | -0.65% to 8.14% |
| BTCUSDT-short | adjusted_net vs adjusted_random | 0.48% | 3 | 0.18% | -1.45% | 1.93% | -1.98% to 2.90% | -1.86% to 2.84% |
| ETHUSDT-long | adjusted_net vs adjusted_random | -0.72% | 2 | -0.00% | 0.47% | -1.19% | -4.57% to 2.85% | -4.24% to 2.65% |
| ETHUSDT-short | adjusted_net vs adjusted_random | -0.14% | 1 | 0.10% | 0.17% | -0.30% | -2.88% to 2.42% | -2.57% to 2.15% |
| BTCUSDT-long | adjusted_net vs legacy_net | 3.80% | 3 | 0.03% | 0.23% | 3.57% | -0.05% to 7.77% | -0.24% to 7.94% |
| BTCUSDT-short | adjusted_net vs legacy_net | 0.69% | 3 | -0.24% | 1.18% | -0.48% | -2.16% to 3.61% | -2.24% to 3.65% |
| ETHUSDT-long | adjusted_net vs legacy_net | -2.90% | 1 | -0.20% | 2.12% | -5.01% | -12.88% to 4.73% | -14.39% to 5.21% |
| ETHUSDT-short | adjusted_net vs legacy_net | -2.48% | 1 | -0.42% | 0.99% | -3.47% | -5.87% to 0.83% | -5.49% to 0.47% |
| BTCUSDT-long | adjusted_random vs random | -1.32% | 0 | -0.32% | -1.02% | -0.30% | -3.97% to 1.28% | -3.97% to 1.30% |
| BTCUSDT-short | adjusted_random vs random | -1.34% | 0 | -0.14% | 2.94% | -4.28% | -4.98% to 2.33% | -4.22% to 1.82% |
| ETHUSDT-long | adjusted_random vs random | -1.60% | 1 | -0.55% | -1.08% | -0.52% | -12.48% to 7.18% | -14.11% to 8.07% |
| ETHUSDT-short | adjusted_random vs random | 1.10% | 1 | -0.70% | 1.48% | -0.38% | -2.47% to 4.88% | -2.44% to 4.55% |


## Evidence and next decision

Local registration, training cubes, proposal databases and forward ledgers reviewed programmatically in full. Support grade 1 for replay counts and grade 7 for a persistent causal explanation. Historical development period, new retrospective comparison. Reproduction commands and private artifact paths are in ENGINE.md. Keep the original random baseline alongside both adjusted arms. Freeze any future primary comparison before running it and require independent chronological evidence before promotion.
