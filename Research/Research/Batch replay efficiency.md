# Batch replay efficiency

## Round 7 one-second feasibility check

The fastest fresh run took **541.234 seconds** on the two-logical-CPU host. A one-second full run remains out of reach with these implementations. The 2.13% difference from 553 seconds is small enough that host load could explain some or all of it. These are individual timings. They include checkpoint writes and comparisons with the original receipts. Compilation and the final direct file comparisons are separate.

| Implementation | Preflight | Replay | Family calculations | Driver total | Separate verification |
|---|---:|---:|---:|---:|---:|
| Previous combined | 12.64 s | 304.83 s | 235.52 s | 553.00 s | 15.55 s |
| Single cell, two bootstrap workers | 18.80 s | 279.86 s | 280.13 s | 578.797 s | 18.22 s |
| Single cell, one bootstrap worker | 15.42 s | 287.73 s | 238.06 s | 541.234 s | 18.14 s |

The single-cell implementation precomputes entry terms independent of earlier fills and uses the existing Rust position, forecast scoring and final accounting routines. With only one instrument, every admission starts from a flat book. If both constant directions produce no first trade in both modes, the rejection table determines the complete decisions while equity stays at initial capital. The implementation retains signed actions, dynamic sizing, fees, one adverse tick per fill, risk limits and all review flags. It uses a bounded cache of eligible return contrasts from the current run. The single-worker version also compares null checkpoint readbacks with the bytes held in memory. Both variants recomputed all trials and draws. Neither used the old results as inputs.

All 2,508 payloads in each build matched [[Round 7 results]] byte for byte, covering 1,458,815,776 bytes per build. The original timing journals remain unchanged. The 31 tests include rejection accounting, a deliberately invalid event clock, split bounds, cache equivalence, corrupted checkpoints and snapshot array parity. The registered BLAS thread count must be established before importing NumPy. A synthetic test with late initialization produced differences at floating-point rounding scale. The full benchmarks used the registered settings.

### Reading the completed family

Ten new Python processes loaded the pinned family using round07_cached.py with site initialization disabled. The median was 0.253 seconds and the range was 0.244–0.342 seconds on this host. Timing includes interpreter startup, reading and checking the run manifest and family payload, extracting 14 arrays and printing a summary. OS file caches were not flushed. This reads historical results only. It does not recompute the 309,028 replay slots, process changed inputs, repeat the bootstrap or reverify every individual shard. See ENGINE.md for the commands. The [[Round 7 driver verification]] limitations remain in force.

## Combined Round 7 benchmark

The fresh combined run finished in **553.00 seconds (9m 13s)** versus 1,590.969 seconds originally and 772.14 seconds with accelerated replay and split draws. This measured 2.88× original throughput and saved 65.24% of the original time. The 28.38% reduction relative to the split-draw run includes differences in system load and caching. These are single full runs on the same host.

Preflight took 12.640 seconds, replay and accounting 304.829 seconds, and family calculations 235.515 seconds. The driver timed checkpoint writes and comparisons with the original receipts. A separate direct comparison took 15.547 seconds. It matched every byte of 1,458,815,776 payload bytes across 23 passive references, 621 replay shards, 1,863 bootstrap shards and the final family. Timing journals and build identities differ by design.

round07_combined.py started with an empty directory and used the newly generated replay panels for bootstrap inference. The 217,152 ambiguous draws received the full comparison. No complete shard required fallback. See [[Round 7 results]] for the unchanged performance and [[Round 7 driver verification]] for the endpoint and veto limitations. The original archive remains intact.

## Round 7 bootstrap acceleration

The isolated engineering run reused the completed panels in [[Round 7 results]]. It recalculated all 1,863 null shards and the complete family under [[Round 7 inference registration]]. Every payload matched both the original and the earlier two-worker experiment byte for byte. This includes observed statistics, per-draw maxima, all adjusted p-values, statuses, review vetoes and final diagnostics. The family SHA-256 remains e824158c083ab6a4ad12311181ff38f4a023d6b4de985ed9b5912126025f2e18.

| First to last checkpoint, seconds | Original | Split draws | Block sums |
|---|---:|---:|---:|
| 14 days | 120.34 | 121.62 | 60.91 |
| 7 days | 116.35 | 120.17 | 75.15 |
| 28 days | 117.76 | 123.49 | 69.85 |
| Sum | 354.45 | 365.28 | 205.91 |

This saved 41.9% versus the original and 43.6% versus split draws. The complete family call took 241.07 seconds including panel checks, writes and final reduction. No strategy replay was timed here. These are single runs on the same host. File caching, background load and the extra comparison reads can affect timings.

For each fixed batch of up to 64 contrasts the reducer builds circular prefix sums for the complete blocks and the final remainder. Rust uses the same registered start indices for every contrast. The two highest approximate scores per draw determine whether the maximum can be localized. The approximate scores are never published. The error allowance uses the largest absolute centered return divided by the normalization denominator, multiplied by 1e-8 with a 1e-90 floor. It covers the rounding of up to 423 prefix additions and 58 block differences under the registered binary64 calculation. If the two leading values differ by at most twice the allowance, recompute all competing contrasts for that draw. Otherwise recompute the leading value with the original daily weights. Of 8,519,148 draws processed this way, 217,152 required the full comparison. Small batches, odd trailing groups and exceptional scales have dense handling.

The two-row matrix multiplication used for refinement depends on the pinned OpenBLAS reduction order. Recheck parity on other hosts or library builds. Twenty-four tests passed, including ties, near ties, sparse data, odd batches and modified-weight rejection. A preliminary build stopped on a different array serialization order. The corrected build reproduced the exact archive layout in a fresh directory. See ENGINE.md for the build ID and verification commands. The missing endpoint limitations in [[Round 7 driver verification]] are unchanged.

## Round 7 full-workload verification

The original [[Round 7 results]] took 1,590.969 seconds. A separate engineering replay took 772.140 seconds, saving 818.829 seconds (51.47%, 2.06× throughput). Both covered 6,718 schedules × 23 cells × two sizing modes or 309,028 replay slots. The 463,542 contrast slots, all three sets of 9,999 shared draws and the complete maxT reduction were retained.

| First to last checkpoint in each stage | Original seconds | Accelerated seconds |
|---|---:|---:|
| Replay and accounting | 1,163.4 | 341.3 |
| 14-day bootstrap | 120.3 | 121.6 |
| 7-day bootstrap | 116.4 | 120.2 |
| 28-day bootstrap | 117.8 | 123.5 |

These intervals omit the first shard and work between stages. End-to-end times come from the driver clocks. The comparison uses one full run of each build on the same host, with different system load and possible file caching. Compilation and the separate read-only archive comparison are excluded.

round07_fast.py deduplicates byte-identical signed schedules within each cell shard and restores all rule IDs, masks and outputs in order. round07_fast.rs calls the original native replay kernel with two workers, reuses trace buffers and checks fills, decisions, costs, review causes and marked equity in a single traversal. A separate split of the bootstrap replicates across workers took slightly longer in aggregate. Prefer the native replay with the existing single-threaded bootstrap for future integration. The measured total includes the split experiment.

All 2,508 payloads matched byte for byte, including 23 passive references, 621 replay shards, 1,863 null shards and the final family. Nineteen tests passed. No change to the original archive, sizing, risk, transaction assumptions, review vetoes or statistical interpretation. See ENGINE.md for commands. The next performance target is the bootstrap calculation.

2026-12-26. Engineering benchmark for [[Strategy engine development]] and [[Sequential screening engine]]. Round 6 has not started. No strategy ranking, threshold changes or performance optimization.

## What can be shared

For one immutable market and forecast configuration, build the chronological history once. Only matured labels update the forecaster. Cache both directions, the full neural and frequency distributions, payoff estimates, uncertainty, adverse probabilities, quantiles, contexts and correlation inputs. Entries can read these values without refitting. Rebuild when data, clocks, peers, features, model updates, execution assumptions or label and exit policy change. A model that learns from its own actual fills cannot share this cache.

Rust runs different schedules concurrently. Each schedule still processes time in order with separate cash, equity, position sizing, lot rounding, open risk, correlated exposure, drawdown halt, stop, target, trailing and timed exits. Use the reference engine for unsupported venue grids or model changes. Never use a future decision or label to construct a condition.

## Evidence

On the local i7-5600U with two workers, the earlier fixed momentum fixture matched the Python replay in all 24 market and timeframe combinations across 33,900 signals, 4,165 trade pairs and 199,948 equity marks. Checks include forecast vectors, decisions, exact fill prices and quantities, realized P&L, summary and scoring tolerances of 1e-10 and equity within 1e-10. The separate four-market hourly check matched 1,407 trades. A total of 62 tests passed. Single-worker full precision checksums matched the two-worker results for 147,456 schedules. Tests also cover future mutations, liquidation, risk limits and interrupted shards.

The hourly portfolio fixture recorded −0.823% net, −4.22 Sharpe, 0.833% drawdown, 0.727 profit factor, 1.147 realized reward/risk, 23,038 cash decisions and seven flagged trades. This is a regression check only. [[Round 6 readiness]] supplies the checked November 2020 through November 2021 inclusive UTC inputs, $10,000 account, one adverse tick per fill and per-side fees of 1 bp AAPL, 10 bp crypto and 0.35 bp EURUSD. Tick sizes are 0.01 except 0.00001 for FX, which also uses bid and ask. The 21 uncertain crypto trades in the grid remain flagged. Weekly FX has no eligible origins. Eleven grid cells stayed in cash and only seven reached 30 trades in the reference fixture.

## Capacity

The timing load uses 256 synthetic signed conditions, seed 692 and fixed five-condition votes. The conditions are independent of market outcomes. Timings include schedule assembly, replay, hashing and compact writes. They exclude one-time condition design and construction, detailed trace exports and downstream research. Each row represents a schedule evaluation. Different rows can generate identical trades.

| Workload | Measured rows | Wall seconds | Rows/s | Projected time per billion rows |
|---|---:|---:|---:|---:|
| BTC daily | 1,000,000 | 11.30 | 88,463 | 4.49 h |
| BTC hourly | 65,536 | 13.35 | 4,909 | 3.37 days |
| Four-market hourly portfolio | 16,384 | 18.40 | 891 | 18.57 days |

Assume 70% time availability. Equal allocation across AAPL, EURUSD, BTCUSDT and ETHUSDT on 15m, 30m, 1h, 4h, daily and weekly costs 222.91 seconds for one initial cache build across all cells and about 8.08 milliseconds per subsequent set of 24. This sums individual measured costs across 1,024 to 50,000 schedules per cell. The earlier serial run used 101.43 seconds for one set including detailed ledgers. The two output formats and decision loads differ. Use Python for isolated checks.

The projection is 7.46 million sets or 179 million individual evaluations in the first day. One billion individual evaluations take about 5.57 days. A billion complete sets take roughly 134 days and 600 GB at 25 bytes per result. At 80% of 81.48 GB free, about 2.61 billion individual rows or 108.6 million sets fit before extra bank, trace and cache costs. These short tests do not establish continuous multi-day speed. Recheck disk and actual rule density before scaling.

The compact six-field float32 index stores net return, Sharpe, drawdown, trades, profit factor and realized reward/risk in 24 bytes plus shard overhead. The default 56-byte index includes additional risk and forecast diagnostics. Simulation uses float64. Preserve inputs, code and compiled libraries. Recover full details by immutable job and ID before review. See ENGINE.md and private market_data/pre_seed_06/batch files sustained/timing.json, grid/timing.csv and capacity.csv.

Before any screening, predeclare credible distinct families and account for duplicate decisions and trade histories under [[Overfitting controls]]. Verify parity and throughput on those inputs. The timing generator supplies no evidence of statistical edge or of a billion distinct ideas.

## 2026-12-26T14:15:57+01:00 - Rust batch replay

Rust now combines quorum generation with replay in each worker. For a single instrument held up to four bars, it computes possible stop, trailing, target and end exits at unit size. Each schedule still determines its own entries, equity, quantity, grid rounding, drawdown and scores in time order. Reuse never exposes future outcomes to entry decisions. A drawdown halt reruns the full schedule through the general engine. Portfolio and longer paths use that engine directly. If neither direction at any bar can open at starting equity, equity is constant by induction, so the kernel only counts rejection reasons. The Python wrapper handles preparation, integrity checks, resumable output and detailed recovery.

The two-worker synthetic timing protocol above still applies. Under market_data/pre_seed_06/batch, fused_20261226_141307.csv reproduces the original grid/timing.csv row counts. All 525,569 rows across 24 cells matched the prior shard hashes for both the 34 doubles and compact records. Equal allocation uses the reciprocal of the average seconds per row, giving 11,129/s versus 2,970/s before, a 3.75× speedup. Weekly EURUSD was a blocked compatibility case only.

A separate run in fused_20261226_141330.csv measured 376,832 rows in 13.14 seconds, or 28,669/s. This uses 16,384 rows per eligible cell, excludes weekly EURUSD and checks the final row in each archive. The longer batches amortize tape verification. BTC and ETH 30m consumed 5.25 seconds combined. The mixed target requires another 6.98× at this batch size.

| Sustained fixture | Rows | Earlier rows/s | Rust combined rows/s |
|---|---:|---:|---:|
| BTC daily | 1,000,000 | 88,463 | 207,335 |
| BTC hourly | 65,536 | 4,909 | 18,298 |
| Four-market hourly | 16,384 | 891 | 1,120 |

See fused_stress_v1/timing.json. First-shard checks against the original single-worker engine covered 147,456 full records. All 63 tests passed. These timings include compact archive writes and exclude initial forecast generation. A schedule can duplicate another or remain in cash. No research selections or new performance claims follow from these checks. Next profile 30m crypto replay and measure independent shard scaling with the same checksums.

## 2026-12-26T14:29:00+01:00 - Rust venue cap and worker measurements

The second build uses 32-bar signal masks and proves when a long-only order is capped by the venue. At half starting equity the symbol and risk budgets must both cover that cap for every eligible entry. Monotonicity then ensures the same quantity above that floor, including the individual forecast multiplier and lot rounding. The kernel checks equity during replay and reruns the general path on a breach or drawdown halt. All-cash schedules still retain directional rejection counts. Other orders use the earlier dynamic sizing logic. The original costs, dates and risk controls apply.

Measured on the same two logical processors. The private evidence files below are relative to market_data/pre_seed_06/batch. One evaluation covers one instrument and timeframe. Rates include synthetic votes. Inputs use the previously compiled causal forecasts. Setup for constructing forecasts is excluded.

| Measurement | Individual evaluations/s | Evidence |
|---|---:|---|
| Original 24-cell batch sizes, equal weighting | 11,770 | fused_20261226_142629.csv |
| 16,384 per eligible cell including writes | 47,851 | fused_20261226_142439.csv |
| 65,536 per eligible cell including writes | 94,018 | fused_20261226_142503.csv |
| Same 65,536 rows per cell, loaded, one worker | 80,322 | workers_20261226_142819.csv |
| Same 65,536 rows per cell, loaded, two workers | 148,736 | workers_20261226_142819.csv |
| BTC daily, one million with writes | 278,135 | fused_stress_v2/timing.json |
| BTC hourly, 65,536 with writes | 55,932 | fused_stress_v2/timing.json |
| Four-market hourly, 16,384 with writes | 1,148 | fused_stress_v2/timing.json |

The original grid includes blocked weekly EURUSD for checksum compatibility only. Its 525,569 rows reproduced all hashes. The 23-cell archive took 16.03 seconds for 1,507,328 rows. Both worker checks matched every full-output shard hash. The loaded runs exclude tape loading, validation, hashing and disk writes. BTC and ETH 30m consumed 4.30 of 10.13 loaded seconds at two workers. Totals sum per-cell timers. These short measurements vary with system load. Tiling schedules in groups of 16 produced inconsistent timing and was discarded. See ENGINE.md, bench_fused.py and profile_fused.py. Next test parallel execution on additional physical cores and reduce tape and archive overhead. The mixed target remains unmet.

## 2026-12-26T14:38:00+01:00 - Vectorized replay and independent ranges

The new engineering target is one million individual schedule evaluations per second across the mixed workload. Distinct strategy counts remain unknown. Synthetic benchmarks use the same dates, conditions, forecast model, sizing, costs and risk limits as above.

Rust v6 combines signed votes into masks and evaluates four chronological marks with AVX2. Prefix highs preserve the peak at each mark. Repeating the final mark pads short trades without changing drawdown. Crossing a day boundary preserves intermediate closing equity. Compact writes now use contiguous buffers. General fallback and the portable CPU path remain available. Native tests passed on both builds. A local four-part test reassembled identical result bytes and rejected a damaged shard. Additional computers have not been tested.

| Synthetic workload | v2 rows/s | v6 rows/s |
|---|---:|---:|
| Original batch sizes, equal weight | 11,770 | 12,317 |
| 23 eligible cells, 65,536 each including compact writes | 94,018 | 112,157 |
| Same loaded, one worker | 80,322 | 101,204 |
| Same loaded, two workers | 148,736 | 168,874 |
| BTC daily with writes | 278,135 | 324,099 |
| BTC hourly with writes | 55,932 | 64,589 |
| Four-market hourly portfolio with writes | 1,148 | 873 |

The portfolio regressed in this run. Timings vary with machine load. Loaded timings omit input validation, initial model construction, output hashing and storage. Private evidence under market_data/pre_seed_06/batch includes fused_20261226_143413.csv, fused_20261226_143421.csv, workers_20261226_143437.csv and fused_stress_v6/timing.json. All 525,569 original rows matched prior compact and full hashes. Full hashes across 1,507,328 rows matched v2, both worker counts and the new archive.

Follow-up on six light workloads selected for timing only used one million rows per cell twice. EURUSD daily reached 1,132,484 and 1,108,177 loaded rows/s with 873,357 trades across 640,427 active rows each time. Weekly BTC and ETH each traded in just 38,470 rows. AAPL 15m and EURUSD hourly and four-hourly stayed in cash. Both repeats matched full hashes in v6_light_cells.csv and light_20261226_143742.csv. These results cannot establish mixed throughput. Next measure independent partitions on additional hardware using the same tape and checksum requirements.
