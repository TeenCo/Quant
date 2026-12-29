# Quantitative Research Obsidian Vault — Plan

> **Vault folder:** `Research` (Obsidian vault name: `research`)

## Purpose

Build a deep, linked educational and research vault for interns learning to develop, research, and test ideas. The broad scope includes economics and quantitative methods, with the primary emphasis on quantifying data, identifying statistically credible market edges, and understanding how edges may decay.

Collect a wide range of material, including less conventional or obscure leads. Preserve the distinction between a novel hypothesis and evidence that supports it: unusual correlations may inspire research, but must be labeled and tested rather than presented as established alpha.

## Source and evidence policy

- Search broadly across academic research, textbooks, lecture notes, technical writing, datasets, and documented practitioner accounts.
- Classify source claims on a **1–10 evidence/provenance scale** (lower is stronger). Grade 1 is a recent, reputable peer-reviewed/academic or primary-source item with transparent methodology, accessible provenance, and independently checkable evidence. Grades 2–3 are strong academic/official sources with minor caveats or early-stage status; grades 4–6 are useful but more limited, older, indirect, or methodologically incomplete; grades 7–8 are trade/practitioner and secondary material with partial verification; grades 9–10 are anecdotal stories, opaque claims, or unverified leads. The grade applies to the source's support for a specific claim, not to whether the idea deserves exploration.
- Keep **evidence grade**, **recency**, and **novelty** as separate fields. A dated foundational result may remain high-quality evidence; a recent vendor claim is not high-quality evidence simply because it is current.
- Record publication/update date, author or institution, source type, methods, limitations, and a direct link wherever available.
- Treat recency and reliability as separate considerations: an older foundational result can remain valuable, and a recent anecdote is not strong evidence merely because it is recent.
- Summarize and link copyrighted works. Include local copies only when distribution is permitted. Flag useful works that require the user to provide a copy.
- Include a practical London Strategic Edge data-source walkthrough, verifying access requirements, dependencies, data formats, quotas, and workflow against current official documentation and repository source.

## Vault structure

Create a navigable `index.md` and a running `log.md`, then organize substantial subject areas into linked topic notes and subtopics. Keep market-specific material in dedicated folders and cross-link it to shared methods and concepts.

### Core areas to cover

- Mathematics: linear algebra, multivariable calculus, probability, statistics, optimization, and multidimensional geometry/topology.
- Econometrics and economics: time series, causal inference, forecasting, market and macroeconomic data, and empirical methods.
- Machine learning: supervised and unsupervised learning, deep learning, LSTMs and sequence methods, reinforcement learning, and applications to financial data.
- Research practice: data quality, feature construction, backtesting, validation, multiple testing, leakage, overfitting prevention, statistical significance, robustness, and edge decay.
- Engineering: efficient data workflows, profiling, runtime reduction, code execution and numerical optimization, reproducibility, and research pipelines.
- Data and alternative hypotheses: document provenance, transformations, limitations, and evidence quality; retain unconventional leads with clear uncertainty labels.

### Market folders

Create dedicated folders for at least:

- Forex
- ETFs
- Crypto
- Equities
- Futures
- Options
- Fixed income
- Commodities

Add further markets when useful. Each market area should cover relevant data, instruments, market structure, research considerations, and links to shared methods.

## Progress checklist

### Planning and structure

- [x] Capture the vault goals and scope.
- [x] Define source/evidence grading principles and copyright handling.
- [x] Specify the index, research log, and linked-note organization.
- [x] Specify market-specific folders.
- [x] Agree on a working source-grade rubric (1 strongest to 10 weakest; evidence, recency, and novelty recorded separately).
- [x] Create the folder structure and starter navigation files inside the `Research` vault.
- [x] Create `index.md`, `log.md`, shared topic folders, and dedicated folders/notes for Forex, ETFs, Crypto, Equities, Futures, Options, Fixed Income, and Commodities.

### Research and content

- [x] Inventory core topics and build an initial linked curriculum map.
- [x] Research and document London Strategic Edge, including dependencies and a step-by-step data-use walkthrough.
- [x] Collect and grade an initial group of sources across quantitative methods, ML, finance, research engineering, and data.
- [x] Develop first-pass topic notes and subtopic notes with summaries, links, limitations, and cross-links.
- [x] Expand edge-validation material with inferential pitfalls, alternative-data design, economics-to-market mapping, exercises, and additional academic research leads.
- [x] Add a microstructure/high-frequency research pass covering book reconstruction, execution costs, event models, and source-grounded exercises.
- [x] Add a primary financial/economic data-source directory and detailed point-in-time, vintage, identifier, revision, and access guidance.
- [x] Add an alternative-data opportunity map, physical-supply-chain case study, source notes, and an evaluation checklist.
- [x] Add practical ingestion architecture, schema validation, experiment tracking, and reproducibility guidance.
- [x] Deepen time-series research with forecast comparison, structural instability, volatility forecasting, and a practical stability exercise.
- [x] Add an options-market research pass on implied volatility, variance risk premia, VIX, data limitations, and a forecast-to-trading exercise.
- [x] Deepen existing statistical inference, forecast evaluation, probability, overfitting, and financial ML validation notes with derivations and worked examples.
- [x] Deepen existing mathematics, economics/econometrics, ML, research methods, data, engineering, and eight market workspaces with worked derivations, examples, and validation guidance.
- [x] Populate market folders with market-specific instrument conventions, data requirements, hypotheses, and validation exercises.
- [x] Break current broad topics into hyper-specific linked subnotes and research subtopics that lacked concrete derivations, data semantics, or validation exercises.
- [x] Broaden data coverage with global macro/national statistics, cross-market reference and public market data, and satellite/transport/agriculture/activity sources with access and point-in-time caveats.
- [ ] Enumerate the authorized London Strategic Edge catalog, reconcile all listed dataset/instrument/timeframe coverage, and transform acquired records only after access, quota, licensing, and completeness are verified.
- [x] Snapshot and profile the authorized LSE catalog metadata; document coverage, schema limits, anomalies, and staged acquisition criteria.
- [ ] Retrieve current LSE vault metadata, reference inventory, and account usage through the local preflight helper; use the result to size representative test exports.
- [x] Compare a second authorized LSE catalog snapshot and build a local, bounded representative sample plan without requesting data.
- [x] Retrieve timestamped vault metadata, reference inventory, and account usage; define an opt-in schema sample capped at 3 rows per call.
- [x] Run bounded endpoint schema samples with user confirmation and record response fields, request outcomes, basic QC, and a blocking freshness anomaly.
- [x] Normalize the bounded endpoint samples into a local lineage-preserving proof of concept; retain raw rows and record transformation/QC manifest.
- [x] Build resumable, safety-capped local runners for the selected daily-candle/series scope and the separate reference-export queue.
- [ ] Run full daily candles/series acquisition in bounded batches; reconcile every catalog task as complete, empty, blocked, or excluded.
- [ ] Reconcile blocked `stocks/VCTR` HTTP 500 after remaining daily/series tasks; verify endpoint/source or document as excluded.
- [x] Run and validate first bounded daily-candle ingestion pilot; preserve resume state and document QC.
- [ ] Run prioritized date-partitioned reference exports within weekly/monthly byte caps; reconcile all reference inventory partitions.
- [ ] Resolve LSE option-chain stale/expired results with provider documentation/support and independent data before using chain data; validate other families against independent sources before full transformation.
- [x] Inventory accessible online texts/PDF links and flag local copies that require licensing or user-provided material.
- [x] Preserve unconventional and obscure leads as explicit hypotheses with evidence limits, source grades, and falsification/validation requirements.

### Review and maintenance

- [x] Check wiki-links, source metadata, and grade consistency for current notes.
- [x] Record collection and review activity in append-only `log.md`.
- [x] Keep the index usable and link the newly deepened content.
- [x] Index the atomic subtopic notes by discipline, market, research design, and engineering.
- [x] Set up and verify the local [[Graphify]] index for vault notes and Python helpers.

### Completion boundaries

- [x] Document current source access, licensing, and point-in-time limitations; no restricted data or copyrighted papers were copied.
- [ ] If local copyrighted copies are desired, user provides files they are licensed to share; otherwise use linked online materials.
- [ ] For any empirical project, validate market-data SDKs/feeds using the user's credentials and intended account entitlements; the vault documents a walkthrough but makes no live claims about account access or observed data quality.
- [ ] Strategy-specific empirical replications are project-dependent; the vault is a research curriculum and does not establish a deployable edge.

## Strategy engine

- [x] [[Pre-seed engine validation]] adds Rust native batching, rolling kernels, neural execution, simulation-based inference and adaptive search operators.
- [x] Implement normalized depth replay, dated macro and option validation, fill calibration, daily EURUSD quote matching and intraday walk-forward checks.
- [ ] Obtain verified in-window release and receipt clocks, identified options, depth updates and independent fills before enabling those data-dependent claims. Review AAPL and EURUSD sparse sessions.
- [x] Complete [[Neural supervisor diagnosis after Seed Round 02]], replay all training behaviors and implement the paired exposure reward.
- [x] Record the initial screening mandate in [[Strategy engine development]]. Performance optimization stopped.
- [x] Retire derived 1m and 5m data and compare sizing controls in [[Pre Round 6 review]].
- [x] Implement the eight pre-Seed 6 improvements in [[Sequential screening engine]], including gap checks, configurable size limits, payoff forecasts and matched sizing controls.
- [x] Reconcile sources, audit size constraints and measure serial throughput in [[Round 6 readiness]]. Quarantine weekly EURUSD and flag 21 crypto trades without reliable reference bounds.
- [x] Build a reusable causal forecast cache and compiled risk replay. Check reference agreement, restart and throughput in [[Batch replay efficiency]].
- [x] Combine voting and replay in Rust and reproduce the archived 24-cell checksums in [[Batch replay efficiency]].
- [ ] Reach 200,000 individual evaluations per second across the mixed workload with costs, forecasts, dynamic sizing and risk controls intact.

- [ ] Measure one million mixed individual evaluations/s including writes across independent ranges in [[Batch replay efficiency]]. This supersedes the earlier 200,000/s target.
- [x] Register the causal families, duplicate accounting and storage budget. Complete [[Seed Round 06]] with 192 distinct preliminary passes and 160 paths flagged for review.
- [x] Inventory local fields and distinguish candidate features, controls, diagnostics and restricted inputs in [[Round 7 parameter catalogue]].
- [x] Specify causal definitions, masks and cache keys. Build 366 checked-input features and prepare sources for 71 more in [[Round 7 feature implementation]]. Verify the original clocks and preserve the weekly FX block.
- [x] Implement the remaining 71 features and run [[Round 7 reduction]] on the fixed 37-state family and the separate feature probes.
- [x] Reconcile all 9,234 flags in [[Round 7 reduction]], enforce compatible crypto quantities and prevent fills in zero-print intervals.
- [x] Compare disputed intervals with spot transactions, independent equity observations and direct FX quotes. Rebuild inputs and replay probes in [[Round 7 gap reconciliation]].
- [x] Explain the AAPL price-basis shifts and separate venue interruptions from coverage issues in [[Round 7 interruption audit]].
- [x] Review the state map and refresh dependence groups on the corrected clock in [[Round 7 reduction]]. Keep all 101 uncertain Apple timestamps quarantined.
- [x] Measure cross-cell dependence on the corrected daily returns and check time splits and review flags in [[Round 7 reduction]].
- [x] Freeze Round 7 methods, benchmark contrasts, shared block draws and multiple-testing controls in [[Round 7 inference registration]].
- [x] Bind the exact trial generator, family ledger, execution inputs, budget and shard plan to the methods digest in [[Round 7 execution plan]]. Round 7 remains paused.
- [x] Implement the driver and verify benchmark accounting, limits, recovery and family reduction on synthetic fixtures in [[Round 7 driver verification]].
- [x] Run and reconcile the authorized v1 descriptive screen in [[Round 7 results]]. All 23 passive holds remain vetoed. Keep v1 immutable.
- [x] Optimize Round 7 trace accounting and compare every payload with the frozen archive in [[Batch replay efficiency]]. Full-run speedup 2.06×.
- [x] Accelerate the bootstrap reduction and verify all 1,863 null shards plus the family output against both archives in [[Batch replay efficiency]].
- [x] Benchmark both Round 7 optimizations together from a fresh directory. Completed in 553 seconds with all 2,508 result payloads identical. See [[Batch replay efficiency]].
- [x] Test single-cell replay and in-memory contrast reuse against all original outputs in [[Batch replay efficiency]]. Best fresh time 541.234 seconds. Cached family access took a median 0.253 seconds.
- [ ] One-second fresh Round 7 target remains unmet. Keep fresh execution and saved-result timings separate.
- [x] Run and audit 100,000 strategies in [[Round 8 results]]. Keep findings descriptive pending mark reconciliation.
- [x] Run and audit one million strategies in [[Round 9 results]]. Zero passed all nine adjusted checks. Passive benchmark vetoes remain.
- [x] Run and audit ten million additional strategies in [[Round 10 results]]. Zero passed all nine adjusted checks. Passive benchmark vetoes remain.
- [x] Review passive fill bars, daily marks and interior flags in [[Round 7 driver verification]]. All 23 cells remain vetoed under v1.
- [x] Reconcile the 34 missing daily mark occurrences across 11 UTC dates in [[Round 7 driver verification]]. All 13 distinct minutes remain unavailable as unique primary closes.
- [ ] Specify and verify handling of unresolved marks before any revised registration or family inference. Preserve the v1 receipts.
- [ ] Resolve remaining FX quote gaps, document broker and short permissions and verify book coverage before relying on those paths. Audit suspect observations and pre-register dependence-aware tests for Round 6. Weekly EURUSD remains blocked.
- [x] Screen [[Seed Round 05]] across eight frames with causal neural sizing, exposure limits and realized reward-to-risk.
- [x] Run and audit [[Seed Round 04]] across 100 million configurations with probability diagnostics and diversity retention.
- [x] Add [[Round 03 probability forecasts]] to all Round 3 rule schedules and verify chronology, scoring and unchanged retention.
- [x] Complete [[Round 03 screening]] and preserve 903 hypotheses for later testing.
- [ ] Register dependence-aware statistical tests and benchmarks before evaluating the retained collection.
- [x] Register, run and reconcile [[Seed Round 02]] with 1,024,000 BTC/ETH configurations, five rolling folds and 6,000 second-stage proposals. No group passed the passive gate.

- [x] Add the [[Strategy parameter reference]] and test configurable rules, simulation gates, multibar execution and four supervisor objectives.
- [x] Audit available optional inputs and measure one million synthetic V4 execution variants and a separate 1,000-proposal end-to-end synthetic workflow. Optional input gaps are recorded above.

- [x] Verify the Rust replay and training throughput in [[Strategy engine development]].

- [x] Archive AAPL and ETHUSDT long strategies and audit seed round 01 in [[Strategy engine development]].

- [x] [[Strategy engine development]] implements cash decisions, risk-aware scoring, instrument fees, separate directions, rolling evaluation and robustness penalties.
- [ ] Calibrate execution assumptions against permitted evidence and check sensitivity to missing minutes. Keep all engine work within November 2020 through November 2021 UTC.

- [x] Apply same-instrument and SPY long and short benchmarks to both V3 audits. See [[Strategy engine development]].

## Research log

Treat `log.md` as append-only: add every entry at the end with an ISO 8601 timestamp and timezone; never edit or delete previous entries. Record areas reviewed, sources added, structural/grading decisions, blockers, corrections (as new entries), and next steps. Keep this checklist updated alongside the log.
