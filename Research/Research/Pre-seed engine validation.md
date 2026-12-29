# Pre-seed engine validation

V5 extends [[Strategy engine development]] and [[Strategy parameter reference]]. The reproducible workspace instructions are in ENGINE_V5.md. This work used the existing first-round paths, fixed execution checks and synthetic workloads. **Seed Round 2 remains unstarted.** Do not interpret these tests as a new candidate ranking.

## Boundaries and readiness

All development remains between November 1, 2020 and the exclusive December 1, 2021 boundary in UTC. Every entry and exit carries one adverse tick, including stress and benchmark fills. Fee assumptions remain 10 bp per side on BTCUSDT and ETHUSDT, 1 bp on AAPL and 0.35 bp on EURUSD. The tick is 0.01 on crypto and AAPL, 0.00001 on EURUSD. Same-direction passive and SPY comparison rules still apply. The $10,000 account trades 20% initial capital per entry. Separate paths do not constitute a portfolio.

| Area | Implemented | Outstanding evidence |
|---|---|---|
| Runtime | Rust shared library, caching, neural training and inference, bounded worker batches | Full throughput on the eventual mix of simulations, intraday data and candidate families |
| Statistical controls | DSR, CSCV/PBO, Reality Check, SPA, false-discovery adjustment, stationary bootstrap and drawdown resampling | Independent replication and a declared search family before an edge claim |
| Discovery | Crossover, mutation, program evolution, arithmetic expression search, Bayesian proposals, duplicate checks and adaptive budget allocation | Performance beyond a synthetic smoke test and diversity under actual selection |
| Data | Ordered release/option gates, snapshot and delta reconstruction, fill review, quoted FX execution, intraday folds and sensitivity audit | In-window depth, contracts, release vintages, fills, and adequate sparse-session evidence |

## Runtime evidence

Follow [[Performance]] and [[Profiling vectorization and chunking]]. The Rust library shares the existing position executor with the CLI. It performs rolling means, extrema, standard deviations, sums and percentile ranks, EMA, Kalman, median, Haar, Fourier and Savitzky–Golay window endpoints. Python supplies the filter weights and manages the cache, formula evaluation, cross-market joins, PCA, scenario generation, experiment scheduling, inference and SQLite. A native 96–96–96–4 network now trains and predicts on hashed V4 features. The original CLI remains a regression reference.

The final release screened **1,000,000 synthetic configurations** per run using 250 bars per instrument and 200 scored bars, 10 momentum lookbacks, a common lead-lag condition, 20 holding periods, two trailing choices and 50 each of stop and target distances. Work was grouped into chunks of 16,384, with four native workers at most. Distinct configurations can produce identical trades. Runs took 4.572, 4.544 and 4.593 seconds including synthetic preparation and metric aggregation. The four aggregate checksums agreed. The median is about 219,000 evaluations per second. It excludes per-row CSV serialization and adaptive retraining. No speedup claim against the earlier V3 grid follows from these different workloads.

The separate synthetic workflow ran five rolling months, five seeds, two arms and 20 proposals per arm per fold, with 199 resamples. Its 1,000 proposals led to 2,821 evaluations including neighbors summed across seed/fold databases, 77 distinct specifications and ten forward paths. Runtime was 8.45 seconds after changing SQLite commits to arm batches, versus an earlier 51.90 seconds. Load and caching were uncontrolled. Timing is indicative. An incomplete batch can be replayed after interruption. Inputs and evidence stay outside the vault in market_data/pre_seed_02.

## Inference and limits

Use [[Selection-aware inference for strategy search]], [[Overfitting controls]], [[ML validation]] and [[Edge validation]]. Each fold stores daily net returns for evaluated proposals and their neighboring probes, including rejected settings. End-of-day returns use UTC opening dates for grouping. The evidence ledger separates each fold's training family from subsequent forward paths. Selection statistics never update the network. The default reference is zero-return cash. A synchronized per-period benchmark can be supplied separately. The passive performance hurdle is an additional economic check.

- Deflated Sharpe uses per-period excess Sharpe, skewness, non-excess kurtosis and an estimated expected best Sharpe from the dispersion of candidate Sharpes and trial count. The independent-trial approximation is sensitive to correlation. An undefined denominator remains unknown.
- Probability of backtest overfitting uses eight contiguous segments and all 70 complementary half splits. The diagnostic asks how often a training Sharpe winner falls below the held-back median. It averages ties among training winners and assigns half weight at the held-back median. This is diagnostic resampling, separate from chronological validation.
- Stationary bootstrap draws retain whole time rows, including cross-rule dependence, with circular continuation and mean block length five. The White test uses the maximum centered mean differential under the least-favorable null. The Hansen-style SPA uses bootstrap long-run standard errors and consistent recentering for weak models. Constant differential columns are excluded from studentization. Both tests concern a family maximum.
- One-sided individual bootstrap p-values use Benjamini–Yekutieli adjustment by default, with Benjamini–Hochberg available separately. The reported Monte Carlo drawdown percentile, terminal interval and loss frequency use resampled returns of the observed mean winner. These are conditional stress statistics. They do not model future liquidity changes or repeat adaptive search inside every resample.
- Forward paths from overlapping development windows are neither independent trials nor untouched validation. Training probes and independent random arms are logged. A family test over saved paths cannot correct omitted hypotheses across other experiments. Preserve the full selection history. An automated diagnostic cannot establish an edge on its own.

### Archived first round

July through November 2021, 20 paths per instrument (both directions, two arms, five seeds), 1,999 bootstrap draws, mean block length five and seed 42. The table uses net returns against cash and does not change the original passive benchmark audit.

| Market | Reality Check p | SPA p | PBO | Minimum BY q |
|---|---:|---:|---:|---:|
| AAPL | 0.0910 | 0.1395 | 2.14% | 1.00 |
| ETHUSDT | 0.2115 | 0.2140 | 42.86% | 1.00 |
| BTCUSDT | 0.7555 | 0.8010 | 91.50% | 1.00 |
| EURUSD | 0.3575 | 0.5390 | 27.86% | 1.00 |

No global test rejects at 5%. Low PBO for AAPL does not establish profitability against the required benchmarks. Individual DSR, mean excess intervals and drawdown summaries are in round01_inference.json. The earlier strategy note records Sharpe, drawdown, trade count, profit factor and cash decisions.

## Adaptive discovery

Training only. Enable adaptive in the walk_forward plan object. First use random draws. With enough eligible observations, reserve up to four slots per batch for adaptive proposals, fill the remaining guided slots from the four neural objectives and retain random exploration. The independent random arm uses only the original pool. The initial budget must fit that pool.

Genetic proposals mutate lookbacks and holding times and can inherit exit conditions. Program proposals recombine compatible predicates with all or any. Symbolic regression searches arithmetic expressions over momentum, trend, volatility, one-bar log returns and high-low spread, ranked by downstream training performance. Only bounded expression trees with arithmetic operators and numeric constants are accepted. There is no arbitrary code evaluation. Bayesian proposals use ridge posterior mean plus 1.5 posterior standard deviations over a random subset of up to 128 candidates. Operator rewards use bounded training scores and an exploration bonus. This is a lightweight search heuristic.

Adaptive candidates are checked against already proposed rules for normalized equality and near-identical training signals. Jaccard similarity of at least 0.995 on entry sets with the same exit mask and risk settings triggers rejection. This does not guarantee independent trades. Exact proposal IDs remain unique within an arm. The diagnostic counter combines similar and invalid attempts. Failed candidates remain part of the selection history.

## Input and execution evidence

Use [[Point-in-time feature availability contract]], [[Market microstructure]] and [[Execution cost validation protocol]]. UTC publication, receipt and processing time govern when an observation can enter a decision. A date by itself is insufficient. Real-data assessments below are local observations from the current manifests and in-window partitions. They do not imply data rights or full market coverage.

- The local provider audit sampled ten files each for economics, sovereign yields and FX derivatives. The sampled in-window rows had symbol, date and value. No usable historical publication and receipt pair was verified. The reference manifest still showed 13 pending economic-calendar tasks, 5 option-chain tasks, 113 option-flow tasks and 288 minute option-flow tasks. No provider jobs were launched.
- The Bybit depth archive lies outside the permitted window. Replay checks use synthetic normalized absolute-size updates, previous-ID links, snapshot resets, level deletion, noncrossing and depth bounds. Venue-specific sequence adapters, trade classification and actual fills still need evidence. The option adapter checks contract identity, expiry and quote validity. The release adapter separates initial surprises from revisions.
- All 19,903,869 local Dukascopy EURUSD quotes examined in the window passed positive-bid and noncrossed checks. Both bid endpoints matched all 281 prepared daily sessions. The optional quoted mode uses observed ask OHLC for buys and bid OHLC for sales. One tick is still adverse on both fills. There are no independent broker executions here to establish realized fees, latency, market impact or borrow.
- Sample opening and closing timestamps cannot recover every missing minute. Daily incomplete sessions totaled 9/395 for each crypto pair, 268/272 for AAPL and 279/281 for EURUSD. Missing daily opening observations were 0, 0, 35 and 11 respectively. The audit also checked retained hourly, five-minute and minute bars. An omitted whole bucket is absent from counts based on retained bars.
- Fixed hourly checks used a 2/15 moving average, five-bar maximum holding, 1.5 ATR stop and 2.5 ATR target. Compact execution and the full ledger agreed on return, per-bar Sharpe, drawdown, count and profit factor across all four symbols. Intraday rolling evaluation is tested on synthetic hourly sessions. Weekly data cannot meet the existing training requirement.

### Fixed daily sensitivity, no selection

Long 2/15 moving-average rule after 50 warmup bars across the permitted history. All figures include one adverse tick per fill and the inherited fee assumptions. The prior-complete condition skips the next entry when the previous session was incomplete. It never uses the current session's future completeness. Trades are completed round trips. This check compares fixed executions, with no monthly cash selection or winning-rule claim.

| Market | Net | Sharpe | Drawdown | Trades | PF | Trades with complete prior session | Net with complete prior session |
|---|---:|---:|---:|---:|---:|---:|---:|
| BTCUSDT | 9.92% | 0.99 | 8.03% | 199 | 1.17 | 195 | 8.27% |
| ETHUSDT | 35.94% | 2.41 | 3.53% | 231 | 1.50 | 226 | 34.38% |
| AAPL | 2.97% | 1.27 | 2.07% | 108 | 1.35 | 2 | 0.22% |
| EURUSD, bid reference | −0.28% | −0.49 | 0.53% | 81 | 0.87 | 0 | 0% |
| EURUSD, quoted | −0.73% | −1.26 | 0.83% | 81 | 0.69 | — | — |

The AAPL and EURUSD restrictions leave too few trades to support a comparison. The FX difference is material to this rule. Use quoted execution explicitly and report sensitivity. The two retained Apple trades cannot justify an edge.

## Method sources and verification scope

Grades concern method identification, not the implementation's correctness. All are established methods with low novelty. The original statistical papers are older foundational work. Documentation versions indicate implementation context. No claim of independent numerical certification follows from reading them.

- Bailey and López de Prado (2014), [Deflated Sharpe Ratio](https://davidhbailey.com/dhbpapers/deflated-sharpe.pdf), grade 2 for adjustment motivation, abstract and search excerpts reviewed. Trial dependence limits the approximation.
- Bailey et al., [Probability of Backtest Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf), 2015 working-paper version, grade 2 for CSCV design, abstract reviewed. Dependent windows limit interpretation.
- [arch 7.2.0 SPA documentation](https://arch.readthedocs.io/en/stable/multiple-comparison/generated/arch.bootstrap.SPA.html), grade 2 for studentized bootstrap conventions, documentation excerpt reviewed. This implementation uses stationary resampling, not the arch package.
- [SciPy 1.18 false discovery control](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.false_discovery_control.html), grade 2 for BH and BY definitions, documentation reviewed. These procedures require valid input p-values. See [[Selection-aware inference for strategy search]] for White's original reference.
