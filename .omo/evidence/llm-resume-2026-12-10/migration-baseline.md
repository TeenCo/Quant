# Read-only migration baseline — tasks 9–13

Audit `st_01a26112`, 2026-12-10. Candidate: `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`. All vault paths below are relative to its `Research/` unless stated otherwise. This is a captured migration baseline, not a strict acceptance result. Revision repair is concurrent; the coordinator owns the final strict rerun and any acceptance verdict.

## Reproduction and observed output

From the remediation candidate (Git Bash):

```sh
cd 'C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation' && python -B -X utf8 'C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/migration-probe.py'
```

Exit 0. This means the probe completed on stable inputs, not that the products or tasks passed. It independently walks eligible Markdown (pruning app, generated, fixture and raw-data directories), joins exact CSV paths with parsed `record_id` values, checks self-digests and exact relation pins, audits named wiki-link paths independent of revision links, and compares hashes before and after. The probe emits all exact outstanding paths and IDs. Add `--caveats` only to emit extra source lines; the run above did not use that option. Key output:

```text
ROOT_DOCS 235 a951d47b0258e5c3f7d789e0019d6266a6bed23ca20405cb21cda71867910400 77ff83eaafc2718ad2e4bdc160e1806eab1975e8e3625902d9535849550e1a08
INVENTORY {"case_collisions": [], "duplicates": [], "files": 408, "hash": "d2b22f56fcfad9b2f32db44625e4dec99594b5c2b0ed7235d4997364fd9b6935", "missing": [], "rows": 408, "stale": [], "statuses": {"blocked": 5, "migrated": 362, "pending": 41}, "unique": 408}
TYPED 254 DUPLICATE_ID []
TASK 10 {"allocated": 56, "direct_return": 56, "forward": 56, "migrated": 32, "originals": 32, "present": 56, "registered_targets": 56, "revision_ok": 56}
TASK 11 {"allocated": 41, "blocked": 5, "direct_return": 34, "forward": 41, "indirect_return": 7, "migrated": 31, "originals": 36, "present": 41, "registered_targets": 41, "revision_ok": 40}
TASK 12 {"allocated": 78, "direct_return": 60, "forward": 78, "migrated": 6, "no_return": 18, "originals": 21, "pending": 15, "present": 78, "registered_targets": 78, "revision_ok": 78}
TASK 13 {"allocated": 30, "direct_return": 30, "forward": 30, "originals": 18, "pending": 18, "present": 30, "registered_targets": 30, "revision_ok": 30}
TASK 13-shared {"ABSENT_ID": 12, "allocated": 12, "originals": 4, "pending": 4}
TASK 9 {"allocated": 58, "direct_return": 58, "forward": 58, "migrated": 39, "originals": 39, "present": 58, "registered_targets": 58, "revision_ok": 58}
END_GUARD {"audit_sha256": "00f332db4f0c9986ba83cdbf0c5bbf79f323eef95f9b2e16a25dc1d2e3e6d35e", "input_drift": [], "ledger_drift": false, "plan_drift": false}
```

The audit read plan rows 222–270 and historical ledger rows 179–183 and 217 onward, through current line 235 (final-gate preflight, pending candidate results). Rows 179 and 217 identify the historical 38 inventory gaps (2 Engineering, 21 Sources, 15 Markets); rows 230 and 232–233 distinguish CSV registration from the Markets patch and any final acceptance. The independent filesystem join now agrees with the 195,771-byte postimage hash in the ledger. The 41 pending rows break down into 15 Sources, 18 workspaces, 4 shared market, and 4 root (`Plan.md`, `context.md`, `index.md`, `log.md`). Inventory equality does not imply completed dispositions or that reserved targets exist.

## Findings and exact outstanding rows

### 9 — Foundations and ML

39/39 original rows marked migrated and reachable from the index. All 58 allocations are present, registered, exact-revision valid, and have direct forward and return wiki routes. This resolves the historical 24 no-return, 3 indirect-only and unreachable alias deficits in the static graph. The formerly flagged ML links at `index.md:68–69` use `Machine Learning/Supervised learning` and `Machine Learning/Sequence models`. No fresh scoped strict result is claimed: the ledger's original-only `--paths` invocation selected zero typed records, so final evidence needs exact content selection under `Records/` as well. This check is not a claim-by-claim empirical audit.

### 10 — Workflow and validation

32/32 original rows migrated; 56/56 allocated records present, registered, and exact-revision valid with direct reciprocal links. `Research/Research workflow.md` and the CSV both use `[[Research/Market data|data]]`; the live file exists at `Research/Market data.md` (vault-relative). The old `Markets/Market data` target is not the active token. Prior global inventory gaps no longer reproduce. Null/approval behavior was not retested in this migration lane; it is owned by the sibling eligibility audit. Static resolution is not an Obsidian test.

### 11 — Data, Engineering, Tools

36 originals: 31 migrated, 5 explicitly blocked. The 41 allocation references include shared merge targets; all have files, rows and forward links. Seven tool-wrapper merges have indirect rather than direct returns, consistent with the navigation-wrapper disposition, not missing standalone methods: `Tools/{analyze_lse_catalog,build_lse_sample_plan,inventory_lse_catalog,lse_metadata_preflight}.py.md` use method `0a810ba8-d9f0-4dae-93a6-f9c911440a80`; `Tools/lse_reference_export_queue.py.md` uses `cd1599f9-a87a-4f5d-9a67-17d6d259c202`; `Tools/{normalize_lse_bounded_samples,sample_lse_dataset_endpoints}.py.md` use `b63db390-354e-4410-b796-6d85362f7f9f` (all prefixed `method-`). The prior two Engineering registration omissions are no longer present.

| CSV line | Blocked original | Why this is not a lost record |
|---|---|---|
| 60 | `Data/Exhaustive dataset inventory and transformation protocol.md` | Registered method `method-1e9f22ba-4c72-4087-905c-9fe454ea68f7` exists. The generic dataset allocation was explicitly withdrawn: a multi-provider protocol is not one dataset snapshot. Dated workspace-status reconciliation belongs to task 14. |
| 64 | `Data/LSE bounded schema sample findings 2026-10-18.md` | In-place refresh, no target IDs; requires permitted current metadata to revisit the bounded finding. A dated result does not establish current completeness or fitness. |
| 65 | `Data/LSE catalog coverage review 2026-10-18.md` | In-place refresh, no target IDs; needs permitted current catalog evidence, not an invented capture or inspection date. |
| 66 | `Data/LSE daily series acquisition pilot.md` | In-place refresh, no target IDs; preserve the dated pilot and defer approved manifest reconciliation to task 14. |
| 67 | `Data/London Strategic Edge.md` | In-place refresh, no target IDs; needs current access/entitlement/rights evidence. The walkthrough is not such evidence. |

One true revision-integrity defect was present at capture: `Records/Engineering/method-03263739-58e7-42eb-add6-83af3543779b.md` had a self-digest mismatch, recomputed `sha256:6b357001d7ff1ec11fe30916d1a146d676c0e8f7a95bfb1898b3e0e078453d8e`. This is not a missing file or blocked row. The coordinator's pre-repair `st_01a26111-strict-before.json` lists the same diagnostic; final state may change. The historical date-only/unknown-rights packet case belongs to the separate eligibility lane.

### 12 — Sources

The historical 32 absent IDs (including the four LSE SDK IDs) and 21 unregistered authored paths no longer reproduce. All 78 allocated files have CSV rows and exact self-digests. Each original links forward to each allocation. The following original rows still say `pending` in the exact CSV:

| CSV line(s) | Original(s) in `Sources/` |
|---|---|
| 282–284 | `Cboe VIX methodology and data.md`; `Cross-market reference prices and public market data.md`; `Davis Fuenzalida Taylor 2019.md` |
| 286–289 | `Financial ML field notes.md`; `Fisman Hamao Wang 2014.md`; `Forecasting Principles and Practice.md`; `Global macro and national statistics sources.md` |
| 291–294 | `Hawkes processes lead.md`; `LSE data SDK.md`; `Miyato Dai Goodfellow 2017.md`; `Moreira Muir 2017.md` |
| 296–299 | `Obizhaeva Wang 2005.md`; `Official alternative-data sources.md`; `Official satellite, transport and activity datasets.md`; `Rolnick et al 2019.md` |

Directory-level synthesis rows (283, 289, 297, 298) explicitly do not establish primary coverage of all constituent publishers and products. A registered summary or excerpt of a local note is not a primary review, current SDK/provider confirmation, access grant, or independently established performance. `Hawkes processes lead.md` is `retain` with no allocation; its open questions are leads, not missing claims. Pending authored chains are not proof of missing records; don't clear the statuses without reviewing the documented outstanding scope.

18 allocations have no resolvable return route to their original (not even indirectly in the static graph). Each full filename is emitted by `RETURN_GAP`:

| Original | Records with no return path |
|---|---|
| `Davis Fuenzalida Taylor 2019.md` | All four: source, source_revision, claim, evidence_assessment |
| `Fisman Hamao Wang 2014.md` | All four |
| `Harvey Liu Zhu 2016.md` | All four, although the original CSV row is marked migrated |
| `Moreira Muir 2017.md` | All four |
| `Diebold Mariano 1995.md` | `claim-e718aae5-27a3-4cca-9e83-0eda8c925722`, `evidence_assessment-578fca2a-5426-4949-a4e8-406c108512af`, although the original CSV row is marked migrated |

At capture those two Diebold–Mariano records also had stale exact `cites`/`based_on` pins to `source_revision-7210465c-52ae-4268-b749-325e1b0cf970@sha256:c71b3abb29258312ba6681812a2c45c7604c5316f4d125140df1bb08b9a38a81`; the target exists at `sha256:d59aae9ff6afaebc360a01c5a047f1ac21a11d55c3a476a79ea89e539121f2df`. The pre-repair strict JSON corroborates these diagnostics; they are time-bound, not claims about the coordinator's repaired result. A separate live dead link appears at `index.md:186`: `[[Sources/Bacry Et Al 2015|…]]` has no candidate; the registered original is `Sources/Bacry Mastromatteo Muzy 2015.md`, which remains reachable by another route.

### 13 — Market workspaces and shared market reference notes

All eight overview files resolve directly from `index.md`; all ten child-topic notes resolve directly from their workspace overview. All 30 allocations (including all nine formerly absent Options and Fixed Income files) exist, are registered with matching self-revisions, and have direct paths in both directions. The former 15 unregistered market files now have rows. However **all 18 original rows still say pending**:

| Workspace | Pending originals (each under `Markets/<workspace>/`) | CSV lines | Present/reserved |
|---|---|---|---|
| Commodities | `Commodities.md`; `Storage location inventory and curve mapping.md` | 103–104 | 3/3 |
| Crypto | `Crypto.md`; `Perpetual funding and venue clocks.md` | 105–106 | 3/3 |
| ETFs | `Daily leveraged ETF reset and path dependence.md`; `ETF NAV creation and basket mechanics.md`; `ETFs.md` | 107–109 | 6/6 |
| Equities | `Corporate actions and filing event clocks.md`; `Equities.md` | 110–111 | 3/3 |
| Fixed Income | `Bond duration curve and credit decomposition.md`; `Fixed Income.md` | 113–114 | 3/3 |
| Forex | `FX carry and forward parity.md`; `Forex.md` | 115–116 | 3/3 |
| Futures | `Futures roll execution and curve carry.md`; `Futures.md` | 117–118 | 3/3 |
| Options | `Implied volatility, variance risk premium and VIX.md`; `Options.md`; `Volatility surface Greeks and event variance.md` | 120–122 | 6/6 |

Separately, four **shared** market originals exist and resolve as references but their 12 allocations are truly absent: exact ID not found in either parsed metadata or any eligible Markdown filename. Do not count these against the 30 workspace allocations or call them missing CSV rows; the owner rows and reservations are present. `Market microstructure.md` is specifically referenced by task 13 and by the typed workspace notes.

| CSV line | Shared original in `Markets/` | Absent allocated IDs |
|---|---|---|
| 112 | `Execution costs and market impact.md` | `concept-3247a960-19a3-47b3-abe5-34c2fdf3e512`, `method-d64beaec-5878-442e-bfd1-0e74d3a0022e`, `hypothesis-f8f9d4a0-f91a-44f3-9fca-87b9139b74a5` |
| 119 | `Market microstructure.md` | `concept-a97eb6b3-fba7-4244-9e34-ff267ca00dd8`, `method-895d8fe3-c5c5-4bf3-8133-3a7724e2410a`, `hypothesis-ca0ba6f9-37ef-45c9-a4d5-110087114f29` |
| 123 | `Order book data and event-time reconstruction.md` | `concept-fe2f62c6-6cde-43d3-920e-bf39a4bb582f`, `method-85316cff-ee43-44dc-af81-02b6474047be`, `hypothesis-9ef8aaef-4b56-49e6-80b7-66c2e98630ed` |
| 124 | `Order flow and event models.md` | `concept-2238e123-edfb-4e35-b23e-6042c335eba5`, `method-977e3a0f-673e-4752-b545-47f0de2bec3a`, `hypothesis-6a3e07f5-41ea-40a8-8776-56f56b39a801` |

### Market caveats: live preservation evidence and limit

Hash-anchored patch check, rerun from the caller root after reading the checker and its inputs:

```sh
cd 'C:/Users/Dell/Desktop/quant' && python -B -X utf8 '.omo/evidence/st_01a257e1/st_01a260f1-markets-check.py'
```

Exit 0: `COMPLETE: 15 normalized postimages, 14 routes, 8 records, 4 exact pins, 3 locator sentinels, index checked`. All 15 live normalized hashes matched independently reconstructed guarded preimages plus patch hunks and the saved postcheck digests. All 14 new routes resolved against live paths; newly added routes were absent in preimage text with destinations still present. Four old `uses` pins were rejected against the live method, and missing/duplicate locator reasons were both rejected for the three affected methods. This verifies the actual patch content, not whether all earlier splits captured every original caveat.

The following are directly observed in the live originals and method/hypothesis fields, rather than inferred from the presence of `availability_constraints` or `access: shareable`. Method line references are `scope`, `inputs`, `assumptions`, `failure_modes`; for the hypotheses compare `universe`, `decision_rule_time`, `data_requirements`, `availability_constraints` and `stop_rules` (all 10 `availability_constraints` lines inspected).

| Workspace / chain | Caveats observed in live typed chain |
|---|---|
| Commodities / Storage | Delivery geography/grade/unit, contract crosswalk and months, survey/release/receipt/readiness and vintage distinct; no implied right to exchange, consensus or inventory data. |
| Crypto / Funding | Venue, product version and linear/inverse contracts; funding settlement vs prediction and market/receive/readiness clocks; outages and survivor-only venue/product selection are explicit failure modes; permissioned histories and cash flows. |
| ETFs / NAV and leveraged reset | Fund/share class and historic holdings versus creation basket, asynchronous NAV/quote/publication and AP dealing clocks; no inference of executable NAV; the leveraged chain requires matching sessions/distributions and a daily, not multi-period, target, with rights gating. |
| Equities / Corporate actions | Dated universe/identifiers including delistings and merger consideration; acceptance/publication/receipt/processing and later amendments kept distinct; missing availability/rights blocks use. |
| Fixed Income / Bond duration | Liquid historical universe retains exits/defaults/recoveries; clean vs dirty and optionality, evaluated vs traded marks, TRACE execution vs dissemination, receipt/processing; retention and redistribution separately confirmed before use. |
| Forex / Carry | Pair, sides, quote sizes, NDF fixing vs settlement, holiday vintage and DST; publication/receipt/readiness/cutoff separate from value date; hypothesis requires permissioned quote and historical coverage. |
| Futures / Roll | Expired/discontinued contracts and survivorship, notice/last trade/delivery dates, separate clock evidence and calendar vintage, no synthetic chart return as roll P&L, permissioned raw contract history. |
| Options / VRP and surface | Fixed underlying or preselected event grid; expired series/coverage gaps, contract style/settlement, quote/publication/receipt/processing and event/calendar vintage; historical retention/redistribution checks, no tradability claim. |

This review establishes named caveats in each workspace chain and no drift in the hash-anchored 15-file patch. It does not establish every concept, method and hypothesis individually preserves every applicable original detail; for example, the ETF NAV method addresses historical basket substitution, which is not itself a fund survival audit. Do not promote the `pending` rows on this evidence alone. The older ledger note that a strict validator accepted a prose-only timestamp deletion was reviewed (line 183) but not rerun or turned into a PASS. A full caveat-loss regression needs a mutation plus an agreed per-record semantic preservation check; no requirement that generic strict validation alone do that was assumed. No GUI or screenshots were obtained by this child; the original Obsidian vault was off limits and staged desktop belongs to the separate worker.

## Cleanup and limits

Before and after the migration probe, `git --no-optional-locks rev-parse HEAD` returned `54c665de834d17ef08a2bfafd5c1e65f18d7a154`, and `git --no-optional-locks diff --cached --name-only -z` and `git --no-optional-locks ls-files --unmerged -z` both returned empty streams (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`). Candidate Markdown, inventory, two validator inputs, plan and ledger showed no drift during the first probe. The market rerun independently returned zero staged entries. Scripts finished; no fixture directories, packets, vault copies, processes, bytecode, staging, commits, pushes, provider traffic, raw data reads, or original Obsidian access by this audit. Evidence only was retained in the caller's directory: the SDK status cell returned `ULW_LOOP_PLAN_MISSING`. See [manualQa](llm-research-library-manual-qa.md).
