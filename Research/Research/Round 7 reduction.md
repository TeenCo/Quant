# Round 7 reduction

## Cross-cell dependence on corrected inputs

This follow-up addresses the open cross-cell question below. The private audit used all 9,010 supported exact histories on the same 395 UTC days from November 2020 through November 2021 inclusive. Daily marked returns retain cash days and costs. Of 23 cells, 11 qualified, five had only sparse histories and seven had no active histories. The 1,088 sparse paths include all active FX and weekly histories. No broader screen ran.

Across 55 cell pairs and 36,792,116 cross-cell history pairs, none reached absolute Pearson correlation 0.90. Keep the 6,866 within-cell anchors. Many moderate correlations still matter. For each cell pair take the median absolute correlation, then the median across cell pairs in each row. The matched column uses the same diagnostic rule ID on both sides via the corrected alias ledger. Multiple IDs can refer to one history.

| Comparison | All supported pairs | Matched rules |
|---|---:|---:|
| Same instrument across frames | 0.427 | 0.472 |
| BTC and ETH, same frame | 0.410 | 0.575 |
| BTC and ETH, different frames | 0.338 | 0.384 |
| AAPL and crypto, same frame | 0.079 | 0.089 |
| AAPL and crypto, different frames | 0.064 | 0.077 |

For the full path correlation matrix R, participation ratio equals the squared trace divided by the sum of all squared entries. Setting cross-cell blocks to zero gives 33.27. Including them gives 8.03. Cross-cell entries account for 75.85% of the squared sum including the diagonal. Pair counts and cell sizes affect that share. This measures concentration of linear co-movement. It cannot determine the independent trial count or replace a multiplicity correction.

### Sensitivity checks

- Require 30 nonzero days in each half while retaining the full-window trade requirement. The same 8,934 histories gave ratios of 9.01 over the first 198 days and 6.56 over the last 197 days. One and five pairs respectively crossed 0.90. These are descriptive splits of the development window.
- Mask the 21 UTC dates containing a flagged bar close in any supported cell for all paths. The ratio was 7.97 over 374 dates. This check leaves trades, subsequent holdings and forecast history intact. It cannot isolate causal effects of interruptions.
- Restrict to 373 clear histories in ten cells and the ratio becomes 17.96. This changes composition substantially, including loss of BTC daily and retention of only one ETH daily path. Keep all review flags and the 101 Apple timestamps quarantined per [[Round 7 interruption audit]].

For future inference, pre-register benchmarks and resample contiguous UTC date blocks jointly across cells, preserving the trial ledger and common shocks. Specify block lengths, sparse-path treatment and multiplicity controls before evaluation. No lagged or tail dependence test was performed. See [[Statistical inference for trading]] and [[Overfitting controls]].

## Corrected state map and dependence groups, 2026-12-26

Use the [[Round 7 interruption audit]] grid including ETHUSDT_15m_v2. The original counts below describe older inputs. The corrected results cover November 2020 through November 2021 inclusive UTC under the same screening costs and risk settings. All 101 AAPL timestamps remain quarantined.

At all 190,360 eligible opens across 23 cells, a separate calculation from the 13 bars ending at i−2 reproduced the regime and state. Volatility takes precedence when the last three mean normalized ranges exceed 1.5 times the earlier ten's mean. Otherwise absolute net log movement divided by total absolute log movement over six changes determines trend at 0.60 or above. The other cases are ranging. State 0 pools 670 unchanged closes across regimes. Earlier ties count as nonpositive. This map loses information about magnitude, sequence and ties. Keep it fixed for comparison.

States 25 and 36 require a ranging regime with six moves in a single direction (ties allowed among the first five for 25). Such movement normally has efficiency one. Neither state occurred. The numerical denominator floor limits generalization to arbitrary inputs. The 35 corrected witnesses and 4,096 daily FX long subsets with no short branching (144 FX fill histories) retain the matching bounds of 2³⁵ combined histories under the assumptions below. No independence follows.

The original grouping procedure below was applied afresh in catalogue order. All 10,098 active fill hashes and categories matched. Of 9,010 supported histories, 6,843 had interruption flags, 1,794 had source flags and 373 were clear. The 1,088 sparse histories include all 64 quote warnings. Retain all flags and paths.

| Within-cell measure | Corrected total |
|---|---:|
| Signed entry and occupation anchors | 9,574 |
| Absolute daily correlation anchors across supported paths | 6,866 |
| Behaviour then correlation representatives | 7,946 |

Across 11 supported cells the participation ratio ranged from 2.60 to 3.58. These groups measure similarity to a first anchor. Members need not meet the threshold with each other. Cross-cell dependence remains unmeasured. Use the full trial ledger for [[Overfitting controls]]. No ranking, tuning or winner selection. See ENGINE.md for reproduction. Round 7 stays paused.

**Follow-up.** [[Round 7 gap reconciliation]] supersedes the zero-print assumptions below. Use its rebuilt clocks, features and replay ledger for new work.

## Execution review, 2026-12-26

The original results below remain the baseline. The follow-up replay in quality07.py reconciled every original path by its fill hash. Of 11,177,136 trade occurrences across paths, 40,921 involved suspect observations on 9,231 paths. Another check identified 313 incompatible exits on 313 paths, 310 of which already had data flags. This explains the union of 9,234. A single event can recur across many rules.

All incompatible exits crossed the August 26, 2021 lot change under the bar-end convention. They included 308 ETH 4h cases, two BTC weekly and three ETH weekly. All met the 10 USDT floor. Intrabar timing is uncertain, particularly for the 4h stop exits. The new screening convention rounds entries down to a fixed 0.00001 BTC or 0.0001 ETH throughout. This conservative precision fits both historical grids without consulting future exit times. Historical exit checks remain active.

Each spot archive also contained six well-formed 15m candles with zero prints. Fully inactive aggregates previously permitted artificial orders. Skip six 15m, three 30m and one 1h interval per asset on the execution clock. Pending positions carry to the next traded bar, which gets a gap flag. Mark affected aggregates and exclude them from the 13-bar history ending at i−2. Never use eventual partial volume as a signal or to reject a valid current open. Keep the original features, neural forecasts and action clock frozen for comparison. Their historical fitting and longer lookbacks can still reflect those source observations. The new clock uses traded bars for the four-bar limit.

| Asset | Guarded trade occurrences | Suspect occurrences | Paths requiring review |
|---|---:|---:|---:|
| AAPL | 288,422 | 4,448 | 2,065 |
| BTCUSDT | 5,417,308 | 18,413 | 3,552 |
| ETHUSDT | 5,461,531 | 17,394 | 3,532 |
| EURUSD | 330 | 107 | 64 |

Across 10,100 distinct active paths, 887 had neither flag and 9,213 require review. The 40,362 suspect occurrences are 0.36% of 11,167,591. No revised exit failed. Median cumulative net −0.257%, Sharpe −0.669, drawdown 0.917%, 369 trades, PF 0.872 and 957 cash decisions, with unchanged costs below. The 35 binary witnesses still separate the policies. Use the revised path mapping for this replay.

The remaining issues include partial candles, uncovered intervals and quote silence. A gap before entry can be a warning even without holding through the gap. AAPL conflicts remain quarantined. EURUSD silence alone cannot establish a feed outage. Keep the complete ledger and separate flagged paths for review. Avoid dropping suspect trades retrospectively or interpreting the 887 as validated. Independent source reconciliation remains open. See [[Round 6 readiness]] for provenance and ENGINE.md for the guarded entry point and private evidence.

**2026-12-26.** The 437-column feature cache is complete. A fixed 37-state example reduces from 450,283,905,890,997,363 signed action tables to **34,359,738,368 different combined trade histories**. A separate diagnostic set produced **10,104 distinct active paths** and **7,951 similarity representatives** across cells. Neither count is a count of statistically independent strategies. The trillion-replay screen has not started.

## What was counted

The earlier 37-state proposal did not specify the states. This analysis chose one explicit definition, recorded before replay in market_data/pre_seed_07/reduction/plan.json. The same action table is applied to each instrument and timeframe separately. A combined history is the tuple of these single-instrument executions. A portfolio with shared capital, changing features, different fees or another historical window would need its own analysis.

The window remains November 2020 through November 2021 inclusive UTC. Use checked AAPL regular sessions, Binance BTCUSDT and ETHUSDT spot and two-sided EURUSD quotes on 15m, 30m, 1h, 4h, daily and weekly. EURUSD weekly is blocked. The 1m and 5m frames remain retired. The setup follows [[Round 6 readiness]] and [[Seed Round 06]] with $10,000 per replay, neural probability sizing, dynamic risk limits, unchanged stops, targets and trailing policy, and a four-bar holding limit. Each fill costs one adverse tick (0.01 except 0.00001 on EURUSD) and per-side fees of 1 bp AAPL, 10 bp crypto and 0.35 bp FX. No uncovered spot or equity short is allowed. No trading performance was used to set a rule, rank it or choose a representative.

## Exact count for one family

At each eligible opening use the existing regime and close information ending at i−2. State 0 means the latest close was unchanged. Otherwise the state ID is 1 + 12 × regime index + 6 × up indicator + number of strictly positive moves in the preceding five close changes. Regime indices 0, 1 and 2 mean volatile, trending and ranging. The five moves exclude the latest change. Each state independently requests short, cash or long. The 437 features are separate inputs to the diagnostic probes below. They do not form 437 axes of this ternary example.

| Stage | Remaining possibilities | Reason |
|---|---:|---|
| Action tables | 450,283,905,890,997,363 | 3³⁷ |
| Observable signed schedules across the grid | 50,031,545,098,999,707 | States 25 and 36 were absent, leaving 3³⁵ |
| Bound after all-cash cells and venue restrictions | 4,458,050,224,128 | 12 reachable FX states with three actions and 23 other observed states with two |
| Combined trade histories | 34,359,738,368 | All 35 remaining choices are binary for fills, and each can be distinguished |

**Why the upper bound holds.** With fixed forecasts independent of actual fills, the first trade must be affordable at initial equity. In seven cells neither constant direction ever enters. There is no possible first trade in those cells. Only daily EURUSD could take either side elsewhere. The 12 observed daily FX states have 531,441 signed assignments. In each of 4,096 long-state subsets, requesting short in every remaining state never opened a short. Replacing any subset of these rejected orders with cash cannot change the path to a first different fill. A separate exhaustive check replayed all 531,441 FX assignments and matched their long-or-cash equivalents on trade and performance outputs. The FX-only histories numbered 144. Rejection reasons can differ, and are outside the trade-equivalence definition.

**Why the lower bound holds.** For every one of the 35 reachable states, witness07.py found an opening on BTC or ETH 30m that separates taking that state long from abstaining. For a flat account, size is monotone in equity under these limits. Standalone replay with equity at $9,000 and $11,000 gave the same quantity and fill path for each possible opening through the witness. The sum of absolute marked-equity variation across all those potential trades, including mutually exclusive trades, stays below $999 with a rounding allowance. Starting at $10,000, no such prefix can escape that equity interval or trigger the 10% halt. Thus the size and exit assumptions used in the bound hold by induction.

At the witness bar no preceding possible position can still occupy the slot except one entered under that same state. If two policies disagree about going long in this state and their earlier fills were identical, neither can hold such a position in common. One must enter at the witness and the other cannot. This separates every pair of different binary policies. The count includes the all-cash policy. The proof uses fixed reviewed data to count histories after the fact. Witness bars must never become predictors.

The reduction is lossless for **trade histories and economic outputs** under this definition. It does not preserve the number of rejected short instructions, independent evidence or behavior on new data. The 34 billion histories were counted symbolically, not simulated one by one. The local generator in symbolic07.py can reconstruct a representative by ID from the projection and FX class files.

## Empirical reduction on the 437 features

The engine probed each feature using the sign of its change since the preceding decision row and its inverse. A missing operand or tie yields cash. It also checked a cash control and 256 fixed ternary policies from NumPy seed 707. These are engineering probes. They do not enumerate arbitrary feature combinations or estimate a population-wide duplicate rate. The reduction is measured within each of 23 eligible cells. IDs are local to the cell.

| Stage | Count across cells |
|---|---:|
| Declared rows, 1,131 per cell | 26,013 |
| Rows with at least one valid origin | 22,905 |
| Distinct observed action and validity-mask pairs | 19,093 |
| Distinct signed schedules | 19,015 |
| Distinct permitted entry requests | 18,490 |
| Intent replays after all-cash proof, before audit | 11,885 |
| Exact trade histories including one cash path per cell | 10,127 |
| Active trade histories | 10,104 |
| Behaviour representatives | 9,575 |
| Behaviour then correlation representatives | 7,951 |

**Exact stages.** IDs retain the source family and probe direction. Observed equality is tested on full bytes, including eligibility masks at the predicate stage. Histories use entry and exit indices, side, quantity, entry and exit price and exit reason under identical tape and model settings. Two rules with identical trades can have different risk, size or short rejections. An initial audit exposed this distinction. The final audit replayed all 22,905 supported signed probes, retained those counters in each rejections.csv and verified path-invariant results. It checked 735 detailed trace hashes separately.

**Approximate stages.** In fixed catalogue order assign to the first anchor with at least 90% signed Jaccard overlap for both entries and held bars. Separately compare daily marked returns on the common 395-day UTC calendar. Require at least 30 trades and 30 nonzero days, with positive variance. The 9,015 supported active paths produced 6,870 first-anchor groups using absolute Pearson correlation of at least 0.90. The 1,089 sparse paths received no correlation label. Applying the correlation step to behavioural anchors gives the combined count above. No approximate merge deletes an original path. These groupings can change with thresholds, order and data. A group can include opposite exposures.

For each eligible correlation matrix R, the participation ratio is trace(R)² divided by the sum of squared entries. Values were approximately 2.60–3.58 among the 11 cells with supported paths. This describes concentration of linear variation in these samples. It cannot certify independence across time, cells, strategies or market regimes. Do not project the sampled grouping proportions onto 34 billion policies. Retain the full trial ledger for [[Overfitting controls]] and [[Edge validation]].

### Descriptive diagnostics only

| Population | Median net | Sharpe | Drawdown | Trades | PF | Cash | Paths with suspect data or exit flags |
|---|---:|---:|---:|---:|---:|---:|---:|
| Active paths | −0.259% | −0.67 | 0.920% | 369.5 | 0.871 | 957 | 9,234 |
| Combined anchors | −0.233% | −0.68 | 0.843% | 335 | 0.863 | 1,067 | 7,127 |

Medians are separate, using finite values. Returns are cumulative. The high flag prevalence limits interpretation. These probes are neither validated edges nor recommended trades. No promotion or tuning occurred.

## Additional 71 feature definitions

See [[Round 7 feature implementation]] for preparation and [[Round 7 parameter catalogue]] for names. The verified 366-column base remains unchanged. features07_flow.py adds 7,558,598 finite values at eligible opens, giving 72,921,367 across 437 columns. All 437 had at least one supported directional probe. Values are embargoed through i−2 and aligned to the original clocks. Missing or invalid inputs stay unavailable.

- **V01–V03.** Use 12-bar trailing windows, a four-observation same-clock baseline and bursts above twice the prior volume mean. The volume-weighted reference is turnover divided by volume. AAPL uses a typical-price turnover proxy. Binance uses quote units, with USDT as a dollar proxy. No currency conversion is implied. Session levels are absent on weekly rows. Anchors are calendar week or month for weekly bars. Band width is twice the volume-weighted root mean square distance of closes from VWAP. Price bins assign each bar's volume to one of eight equal-width trailing close bins. This approximates a profile without observing every execution price.
- **V04.** Use Binance trade counts and taker-buy totals. Signed flow is twice buy volume minus total volume. Cumulative flows restart after unavailable observations. Quote turnover, flow and trade counts are distinct measures.
- **V05–V06.** Use the ordered EURUSD events within each bar. No initial quote is invented. Weight each observation until the next event or bar end with a 300-second cap. Skip transitions over longer gaps for changes, reversals and depletion. Tail spread is the 95th percentile. Recovery measures the first widening until a return to the preceding spread within that bar. Unrecovered events are missing. Same-price size decreases are a displayed-size proxy. Quote sizes cannot identify executions, deeper liquidity or cancellations.

## Evidence and next decision

The private directory market_data/pre_seed_07 contains flow/coverage.csv and reduction/plan.json, counts.csv, totals.json, projection.json, fx_classes.csv, witness.csv, audit.json, active_paths.csv, summary.csv and per-cell files. ENGINE.md gives reproduction commands. Keep originals and rejection counts. The next decision is whether to use the binary family or design a different state map. A new map, changed costs or different eligibility requires a new audit. No broad Round 7 search is running.
