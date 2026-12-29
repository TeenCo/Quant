# Quantitative Research Obsidian Vault — Plan

> **Vault folder:** `Research` (Obsidian vault name: `research`)

## Purpose

Build a deep, linked library primarily for LLM-assisted quantitative research. Future research agents should retrieve auditable evidence, turn ideas from user input, internet research, and model reasoning into falsifiable hypotheses, and prepare credible experiments for human review. The project owner remains the author and reviewer; the existing curriculum, explanations, worked examples, and exercises support this research rather than define the primary audience.

The approved scope is **library first**: authored Markdown is authoritative; granular typed records, stable IDs, exact revision references, and explicit evidence relations prepare it for future retrieval and backtesting. Deterministic local indexes and static context packets are derived views. This phase does not build an LLM service, vector/graph database, retrieval runtime, or executable backtest/trading engine, and does not acquire or redistribute market data.

Collect a wide range of material, including less conventional or obscure leads. Preserve the distinction between a novel hypothesis and evidence that supports it: unusual correlations may inspire research, but must be labeled and tested rather than presented as established alpha.

## Source and evidence policy

- Search broadly across academic research, textbooks, lecture notes, technical writing, datasets, and documented practitioner accounts.
- Classify source claims on a **1–10 evidence/provenance scale** (lower is stronger). Grade 1 is a recent, reputable peer-reviewed/academic or primary-source item with transparent methodology, accessible provenance, and independently checkable evidence. Grades 2–3 are strong academic/official sources with minor caveats or early-stage status; grades 4–6 are useful but more limited, older, indirect, or methodologically incomplete; grades 7–8 are trade/practitioner and secondary material with partial verification; grades 9–10 are anecdotal stories, opaque claims, or unverified leads. The grade applies to the source's support for a specific claim, not to whether the idea deserves exploration.
- Keep **evidence grade**, **recency**, and **novelty** as separate fields. A dated foundational result may remain high-quality evidence; a recent vendor claim is not high-quality evidence simply because it is current.
- Record publication/update date, author or institution, source type, methods, limitations, and a direct link wherever available.
- Record whether metadata, abstract, excerpt, or full text was reviewed. Distinguish user input, external reporting, model inference, and record synthesis; a citation alone is not support, and model reasoning is not independent empirical evidence.
- Treat recency and reliability as separate considerations: an older foundational result can remain valuable, and a recent anecdote is not strong evidence merely because it is recent.
- Summarize and link copyrighted works. Include local copies only when distribution is permitted. Flag useful works that require the user to provide a copy.
- Include a practical London Strategic Edge data-source walkthrough, verifying access requirements, dependencies, data formats, quotas, and workflow against current official documentation and repository source.
- Preserve data rights and privacy: keep credentials, personally identifying material, restricted payloads, and raw LSE rows outside the vault and generated context. SDK licensing does not grant rights to retrieved data. Exclude unknown/restricted-rights records from packets; local-only rights do not authorize external-model submission.
- Preserve point-in-time semantics: reference/event time, publication/arrival, receipt, processing/feature-ready time, decision cutoff, timezone, and vintage/revision are distinct. Do not substitute latest values or favorable assumed timestamps for historically usable observations.
- Preserve reproducibility through exact source/data revisions, code and environment, transformations, universe, splits, search history, costs, parameters, and run artifacts. Keep failed and null runs alongside successful results. Separate catalog coverage, acquired coverage, QC, and experiment fitness.
- Keep a potential edge as a hypothesis until selection-aware inference, chronological validation, realistic costs, capacity, and robustness gates are satisfied. A final validated-edge label requires human approval tied to exact evidence revisions; library/tool completion does not establish alpha.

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

### LLM research library transition

The 2026-10-21 direction is library first. Earlier checked items below record content and tooling passes, not completion of the record migration, current acquisition coverage, or empirical validation. The old no-download context is superseded by the dated 2026-10-19 acquisition entries in `log.md`; current manifest totals are not remeasured by this purpose update. Full acquisition and validation remain open below, and a saved checkpoint must not be presented as live status.

- [x] Reframe `context.md` and this plan for LLM-assisted research as the primary audience while retaining educational support and evidence, rights, point-in-time, reproducibility, and append-only conventions.
- [x] Define the typed record, metadata, identity/revision, and research-lifecycle contracts and templates.
- [x] Implement and test dependency-free local validation and deterministic static indexes/context packets.
- [x] Inventory and migrate all 420 notes. The three historical LSE guides now distinguish SDK 3.0.3 documentation from observed 0.14.0 behavior. Live coverage, chain freshness and account permissions remain open.
- [x] Reconcile the two local acquisition manifests and reproduce the index and example packet.
- [ ] Verify navigation and Properties in an isolated Obsidian vault and complete independent acceptance.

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

### Completion boundaries

- [x] Document current source access, licensing, and point-in-time limitations; no restricted data or copyrighted papers were copied.
- [ ] If local copyrighted copies are desired, user provides files they are licensed to share; otherwise use linked online materials.
- [ ] For any empirical project, validate market-data SDKs/feeds using the user's credentials and intended account entitlements; the vault documents a walkthrough but makes no live claims about account access or observed data quality.
- [ ] Strategy-specific empirical replications are project-dependent; the vault is an evidence-linked research library with supporting educational content and does not establish a deployable edge.

## Research log

Treat `log.md` as append-only: add every entry at the end with an ISO 8601 timestamp and timezone; never edit or delete previous entries. Record areas reviewed, sources added, structural/grading decisions, blockers, corrections (as new entries), and next steps. Keep this checklist updated alongside the log.
