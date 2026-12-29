# lse-remaining-data-acquisition - Work Plan

## TL;DR (For humans)

**Who this is for:** The operator gets a safe way to resume both queues. Researchers get a dated record of what was verified, what returned no data, and what remains blocked or unsuitable for research.

**What you'll get:** Verified daily candles and series, validated reference exports where permitted, and a separate inventory of historical feeds outside the queues. An export pilot measures size before the reference queue scales.

**What this will not do:** Download new feeds, increase spend, publish private data, or clear suspect options-chain data without independent evidence.

**Effort:** XL. **Risk:** Medium because live account limits and export sizes can defer some partitions.

## Scope
### Affected user and ideal state

The local operator needs reproducible resume points. Researchers and interns need to distinguish verified local coverage from catalog entries, gaps, and raw data not cleared for research.

| Row | Statement | Reason |
| --- | --- | --- |
| IS-1 | Every catalog family has a dated coverage disposition. | A catalog listing does not prove local observations or access. |
| IS-2 | Both private queues advance from verified checkpoints within live limits. | Resuming must not duplicate work or overrun available capacity. |
| IS-3 | Files, checks, and gaps are traceable; suspect data stays out of research use. | Schema, freshness, and coverage errors otherwise propagate into research. |
| GAP-1 | Existing manifests cover different slices of a historical snapshot. | The current catalog and account coverage are not yet reconciled. |
| GAP-2 | The December 6 baseline was 14,145 complete, 5,632 pending, 3 blocked for daily/series and 692 pending for reference. | Earlier daily pacing hit 429, and reference sizes are unmeasured. |
| GAP-3 | The earlier 60-task delta has not been independently reconciled, no reference export is verified, and options-chain freshness remains open. | Completion counts alone cannot establish file integrity or suitability for research. |

### Must have
- Reconcile against the current authorized catalog without expanding the two frozen queues; finish all eligible, affordable queued work and record exceptions. Keep local checkpoints, exports, and verification evidence private.
- Use actual account usage, permitted date ranges and storage, and measured bytes, not public plan marketing or metadata row counts as authorization or size guarantees.
### Must NOT have (guardrails, anti-slop, scope boundaries)
- No new historical download lanes, live capture, paid upgrades, destructive rebuilds, Git publication of data, or transformations. No secrets in chat, command arguments, or logs. No bypass of provider limits.

## Verification strategy
- Tests-after: agent-executed read-only SQLite checks, streaming file reconciliation, controlled negative fixtures in scratch, and representative metadata checks with the installed project reader. A local operator enters the hidden key in a private console during separately authorized execution; the operator does not grade results.
- Keep sanitized evidence at `.omo/evidence/lse-remaining-data-acquisition/task-<N>.json` (or the execution attempt evidence directory). Store IDs/counts/statuses/check outcomes, not rows or private metadata. Record UTC time and manifest identity for every baseline and delta.

## Execution strategy
### Gates before any launch
1. **Bind the reviewed files and private state.** The operator checkout `C:/Users/Dell/Desktop/Quant` is the only execution root for the pinned runner commands and the owner of `.venv`, the original catalog inputs, `lse_daily_series`, `lse_reference_exports`, and `lse_catalog_snapshot`. Each wave, including final verification, gets a dedicated task-owned Git worktree for plan work and sanitized evidence, not a private data copy or an alternate runner root. Before wave 1, record the canonical worktree and execution paths, approved plan and runner/runbook hashes, interpreter identity, dated input hashes, and canonical manifest and output paths. Recheck them before each launch; abort on a mismatch, path escape, missing or empty manifest. Check that private paths, backups, snapshots, and logs are ignored or outside Git worktrees, untracked, and access-restricted; never copy them into wave worktrees. Do not reuse the library worktree. Require the native verdict on these plan bytes before checkpoint 1 and separate operator authorization before authenticated metadata or acquisition.
2. **Prove the freeze before writes.** Under exclusive operator control of both queues (including no background or competing writers), record canonical task IDs, unique keys and date bounds. Without running either CLI, check that the pinned daily initializer would remove no task or page rows and seed no keys from the pinned inputs; check that reference initialization sees a nonempty queue with unique keys. A preview is not read-only. Compare exact frozen scope before and after each invocation. For the `stocks/VCTR` requeue, obtain separate approval before launch for the write that occurs before the prompt; require it to be both the only transient row that would be requeued and the only selectable row after requeue. If cancellation or early stop leaves it pending, quarantine that invocation in the private ledger, stop normal runs and reconcile its state before any separately authorized retry; do not hand-edit the manifest.
3. **Fail closed at request release.** Before starting an invocation and at the gate releasing a data request or export, require fresh, valid limits and used counters for all applicable quota windows (including hourly export jobs), plus request/concurrency limits, applicable reset times, and disk checks. Treat absent or malformed fields as unknown, never as zero; only documented unlimited status can replace a cap. Reserve estimated transfer bytes **plus** the chosen weekly and monthly reserves; pass raised reserve flags explicitly. Budget all usage checks, retries, and export polling within the live rate and concurrency allowance. Prove authorization for every task and date reachable under the selected invocation, or shrink it to one provably safe request. Stop at an unapproved next row. The example commands below do not themselves prove these guarantees; the pinned runners can coerce missing counters to zero and do not enforce an entitlement allowlist or pace all retries/polls. Where the gate cannot actually be enforced, defer that invocation and record the needed separately scoped runner correction. A saved quota snapshot or successful login does not substitute for this gate.
4. **Reconcile interruptions before any relaunch.** Record the selected task, page/dates, and expected destinations privately before launch. An interrupted invocation remains unresolved even if SQLite still shows `pending`. Check exact manifest state and final and temporary files, and for exports identify and reconcile the original provider job if it can be identified. Never resubmit an ambiguous export or reuse an ambiguous partial file. If job state or destination ownership cannot be proved, defer the partition and record what evidence is missing. Do not delete or adopt artifacts as part of this plan.
5. **Count verified coverage only.** Before the paid reference pilot, identify an approved local Parquet reader and demonstrate that it opens a known-good scratch fixture and rejects a truncated one. Withhold unverified zero-row daily results and full pages without a valid advancing cursor from verified coverage, even if JSONL and SQLite agree. In scratch, cover a non-list response that looks empty, a full page without an advancing cursor, an incomplete live quota response reaching the release gate, and an interrupted export that leaves the manifest pending. Verify each withholds the affected next request or coverage claim. Record a blocker to permit ledger closeout, not to pass acquisition or unlock reference scaling.

### Parallel execution waves
- Wave 1: 1 establishes the local baselines; 2 follows 1 and covers authorized provider metadata; 3 follows 2. No data calls.
- Wave 2: 4, 5, 6, 7 in order. One authenticated job or batch at a time. Pause at quota resets or authorization blockers; do not start a duplicate process.
- Wave 3: 8 consolidates both queues and the nonqueued inventory. Final verification follows.
### Dependency matrix
| Todo | Depends on | Blocks | Can parallelize with |
| --- | --- | --- | --- |
| 1 | — | 2, 4 | — |
| 2 | 1 | 3, 4 | — |
| 3 | 2 | 8 | — |
| 4 | 1, 2 | 5 | — |
| 5 | 4 | 6 | — |
| 6 | 5 | 7 | — |
| 7 | 6 | 8 | — |
| 8 | 3, 7 | F1–F4 | — |

## Todos
- [ ] 1. Establish both read-only acquisition baselines
  Recommended task executor category: deep-low — compare database records with files.
  What to do: With both writers stopped, open `lse_daily_series/acquisition_manifest.sqlite` and `lse_reference_exports/reference_export_manifest.sqlite` read-only. Capture task identities and state counts (including `partial`, `empty`, `needs_review`, and `blocked` when present), page/row/byte totals, path/size checks, and `PRAGMA quick_check`. Independently reconcile the earlier 60-task run using `lse_daily_series/resume-20261204-console.log` (check encoding) and the checkpoint history in `progress.md`; distinguish it from the later 10-call diagnostic. If precise attribution is impossible, record the unreconciled range and run a full current file check before resuming; do not invent a delta. Back up both quiescent databases privately using the SQLite backup facility before any queue writes.
  Closes: GAP-2, GAP-3. Parallelization: wave 1; blocks 2 and 4. References: `progress.md`, both manifests, `Research/Tools/sync_lse_daily_and_series.py`, `Research/Tools/lse_reference_export_queue.py`.
  Acceptance: task counts reconcile, each recorded page/file exists under its owning root with matching size, and no unexplained corruption or missing files remain before 4. Classify unattached paths without deleting or adopting them.
  QA: happy — Python SQLite read-only `PRAGMA quick_check` plus manifest/path reconciliation returns `ok` and no unexplained mismatch; failure — remove a scratch fixture page, confirm the mismatch blocks resume. Evidence: `task-1.json`. Commit: N.

- [ ] 2. Confirm account access and execution budgets
  Recommended task executor category: deep-low — reconcile provider metadata and local capacity.
  What to do: In an approved execution session at the workspace root, run `.\.venv\Scripts\python.exe "Research\Tools\lse_metadata_preflight.py" "lse_catalog_snapshot\preflight"`. Verify the dated JSON has valid catalog, vault metadata, reference inventory, and usage; the command's exit alone does not prove all endpoints succeeded. Check current terms, eligible scopes and dates, current rate/concurrency and export allowance, weekly/monthly headroom, and private output-volume free bytes. Set a filesystem floor of 2 GiB plus 2× measured/estimated peak batch footprint (including working files), and retain runner weekly/monthly reserves of 512 MiB/1024 MiB or higher if observed sizes require it. Only treat missing quota fields as unlimited where provider documentation and account evidence explicitly say so. Record the next reset where known.
  Closes: GAP-1, GAP-2. Parallelization: wave 1; depends on 1; blocks 3 and 4. References: `Research/Tools/lse_metadata_preflight.py`, [provider API usage](https://londonstrategicedge.com/docs/api-usage/), `Research/Data/Exhaustive dataset inventory and transformation protocol.md`.
  Acceptance: every proposed run has recorded headroom, eligible next tasks and permitted storage; missing access, sizing, or reset information prevents affected downloads and is recorded, not defaulted.
  QA: happy — compare fresh usage to batch budget and `Get-PSDrive` free bytes; failure — use a scratch snapshot missing usage and confirm zero jobs approved. Evidence: `task-2.json`. Commit: N.

- [ ] 3. Inventory and size nonqueued historical feeds
  Recommended task executor category: deep-low — classify documented coverage and estimate capacity without retrieval.
  What to do: Compare both queued scopes to the dated account metadata and [provider catalog](https://www.londonstrategicedge.com/api-documentation/). List non-daily resolutions, raw trades/ticks, quotes/books/orders, nonqueued options, catalog additions and historical extensions, and any other discovered family. Separate live feeds as out of scope. For each historical gap record market, time range, entitlement evidence, intended access method, estimate or explicitly unknown size, assumptions, and later decision needed. Use metadata or documented estimates and label uncertainty; no downloads or new tasks in either manifest.
  Closes: GAP-1. Parallelization: wave 1; depends on 2; blocks 8. References: `Research/Plan.md:79-91`, inventory protocol, provider sources from 2.
  Acceptance: every discovered family has a scope row; no row labels data local without manifest evidence; no added download task.
  QA: happy — join a frozen inventory copy against queue scope and account entitlement; failure — insert a catalog-only book product into a scratch input and require `not acquired` plus `unknown` if sizing is unavailable. Evidence: `task-3.json`. Commit: N.

- [ ] 4. Resume and verify daily candles and series
  Recommended task executor category: deep-low — run a bounded checkpointed download loop.
  What to do: Run from workspace root with the original catalog and preflight inputs below, not the refreshed inputs from 2. Before each run capture manifest and disk/usage state; check that the account permits the next bounded slice. Start at 40 attempts; use at most 100 per invocation thereafter only after two clean 40-attempt batches and evidence of byte/disk headroom. Lower both cap and rate as required; keep at least 2 seconds between normal requests and allow headroom for `/usage` and retries. If the live rate is below 60/min, use at least `120/live_rate` seconds. On 429, allow only runner-bounded retries; if throttling persists, wait for the documented reset or `Retry-After` if available. Stop on missing usage, low headroom, persistent connection faults, entitlement errors, or checkpoint mismatch. Never disable periodic quota checks. After each exit reconcile counts, cursor, newly written partitions, bytes, row totals and dataset/symbol; save sanitized results before repeating. Under the approved frozen scope, continue on allowed windows until no eligible pending/partial work remains or an evidenced constraint blocks it.
  ```powershell
  .\.venv\Scripts\python.exe "Research\Tools\sync_lse_daily_and_series.py" "lse_catalog_snapshot\lse_catalog_20261018T135141Z.json" "lse_catalog_snapshot\preflight\lse_metadata_preflight_20261018T135558Z.json" --out "lse_daily_series" --execute --max-calls 40 --pause-seconds 2 --usage-check-every 20
  ```
  Closes: GAP-2, GAP-3. Parallelization: wave 2; depends on 1, 2; blocks 5. References: `Research/Tools/Run LSE daily series sync.md`, runner arguments and stop checks, `lse_daily_series/retry-429-20261206-console.log`.
  Acceptance: every batch has independent before/after evidence; parse all new JSONL rows, confirm recorded bounds, no duplicate page identity, task row totals and monotone cursor; flag duplicate observations using the correct dataset key, and treat empties as observed endpoint outcomes only.
  QA: happy — Python read-only manifest query and JSONL scan match task/page/row deltas; failure — feed a tracked batch with mismatched byte size into the checkpoint audit and confirm next batch is withheld; actual 429 is observed if encountered, never provoked. Evidence: `task-4.json`. Commit: N.

- [ ] 5. Disposition daily and series exceptions
  Recommended task executor category: deep-low — distinguish transient faults from unsupported or suspect results.
  What to do: Verify blocked and `needs_review` task identities, symbols and date bounds against current metadata. `stocks/VCTR` (500): allow one dedicated bounded invocation (3 attempts max, normal safety flags) with `--retry-blocked` only when the eligible normal queue is drained, VCTR is still entitled, and the read-only transient-status set contains only this authorized task; the flag requeues every transient blocked task before confirmation and must never be used as a preview. If any other transient row would be requeued, leave blocked and record a targeted remediation decision. `corporate_bonds/INANADRPPF` and `INANADRPPE` (400): no blind retry; distinguish unsupported or provider-reported faults from actual absence, preserve IDs and recommend follow-up where inconclusive. Never relabel blocked as empty. Treat other unresolved entries likewise.
  Closes: GAP-2, GAP-3. Parallelization: wave 2; depends on 4; blocks 6. References: `Research/Plan.md:87-91`, daily runner requeue block and run guide.
  Acceptance: an evidence-backed disposition for each exception, including stop reason and next action if unresolved; no unapproved task transition.
  QA: happy — query the known status set and check dispositions match; failure — add a second transient row to a scratch manifest and assert the broad retry is withheld. Evidence: `task-5.json`. Commit: N.

- [ ] 6. Verify one permitted reference export
  Recommended task executor category: deep-low — assess the first export's actual integrity and footprint.
  What to do: Inspect the runner's next pending row (`ORDER BY row_estimate, task_id`) from a quiescent manifest. Confirm its dataset/date permissions, export slot, conservative estimated footprint, buffers from 2, and installed Parquet reader before login. If the first row cannot be safely sized or authorized, stop and record the blocker; the runner has no select-by-task flag. With both queues otherwise idle run the command below. Capture pre/post state and open the output independently; verify unique task identity, path containment, size, Parquet schema/row metadata, dates where applicable, and nonnegative observed usage delta or a documented reason it cannot be compared (e.g. reset). Runner exit 0 is not evidence of a successful export.
  ```powershell
  .\.venv\Scripts\python.exe "Research\Tools\lse_reference_export_queue.py" "lse_catalog_snapshot\preflight\lse_metadata_preflight_20261018T135558Z.json" --out "lse_reference_exports" --execute --max-jobs 1
  ```
  Closes: GAP-2, GAP-3. Parallelization: wave 2; depends on 5; blocks 7. References: `Research/Tools/Plan and run LSE reference exports.md`, `Research/Tools/lse_reference_export_queue.py:158-221`.
  Acceptance: exactly one independently validated new Parquet partition and corresponding manifest row. If absent, unreadable, or unvalidated, record the reason for the ledger, leave this acquisition milestone unmet, and do not start 7.
  QA: happy — use the installed Parquet reader's metadata and read-only SQLite to reconcile the resulting partition; failure — a truncated scratch copy fails validation even when the exit marker is zero. Evidence: `task-6.json`. Commit: N.

- [ ] 7. Drain eligible reference partitions by measured size
  Recommended task executor category: deep-low — schedule exports within account and disk limits.
  What to do: Repeat the existing reference command at one job per invocation so there is a verified checkpoint and live hourly allowance check before every job. Triage larger or different families independently; the smallest pilot is not a safe size proxy for options flow. Where one partition cannot be estimated with headroom, stop before launching it; do not skip or repartition by editing SQLite. Allow a later, separately reviewed affected-partition remediation if necessary. Check all output paths, bytes, readers and dates after each job. If a runner error leaves a blocked row or uncertain provider job creation, reconcile local files, usage/identifiers and provider state before any retry; do not silently requeue. Record blocked, quota-deferred, or not entitled with evidence. Do not mark options chains research-ready until independently checked for expected as-of date, expiry distribution and contract coverage; record unresolved freshness as a quarantine flag.
  Closes: GAP-2, GAP-3. Parallelization: wave 2; depends on 6; blocks 8. References: reference guide and runner, `Research/Plan.md:89-91`, inventory protocol.
  Acceptance: every eligible safe reference row is validated or has a dated actionable reason it cannot progress; estimate/actual bytes and status transitions are retained.
  QA: happy — the installed Parquet reader and read-only SQLite reproduce the acquired partition counts and byte totals; failure — a scratch oversized or denied next row yields no permission to launch and an explicit blocker. Evidence: `task-7.json`. Commit: N.

- [ ] 8. Publish the dated coverage and resume ledger
  Recommended task executor category: writing — synthesize verified evidence into project notes.
  What to do: Join the frozen manifests and current inventory at dataset/symbol/timeframe/partition grain as applicable. Record verified local dates and counts, coverage gaps, empties, blocked or deferred reasons, checks completed, data rights, schema/lineage caveats, and next safe action. Include an independent source spot-check for representative families or mark validation pending with an exact reason and keep research use limited. Update relevant `Research/Plan.md` checkboxes only when criteria hold, append checkpoints to `progress.md` and `Research/log.md`, and link any durable new coverage note from the vault index. Keep raw provider artifacts private. If any goal remains constrained, state remaining counts and do not claim full LSE acquisition.
  Closes: GAP-1, GAP-2, GAP-3. Parallelization: wave 3; depends on 3, 7; blocks F1–F4. If a Wave 2 checkpoint is constrained, record it as a documented blocked outcome so the ledger can still be produced; do not label the underlying acquisition complete.
  References: `AGENTS.md`, `Research/Plan.md`, `Research/Data/Exhaustive dataset inventory and transformation protocol.md`, both manifests and evidence from 1–7.
  Acceptance: each known family has a dated disposition, counts reconcile to both manifests, unverified chain data is flagged, and milestones are linked and reproducible.
  QA: happy — compare ledger totals and scope keys to the read-only count and inventory reports; failure — inject an unmatched scratch inventory row and confirm it is flagged, not counted as local. Evidence: `task-8.json`. Commit: N.

## Final verification wave
- [ ] F1. Plan compliance audit
  Compare evidence 1–8 with frozen keys, live gates, operator approvals, and exclusions. Confirm there were no downloads outside either queue. Record pass or precise gap in `final-F1.json`.
- [ ] F2. Code quality review
  Confirm no downloader code was changed without separate scope; assess read-only checks for false greens, including return code 0 with a blocked export. Record in `final-F2.json`.
- [ ] F3. Real manual QA
  Independently run both read-only SQLite checks, parse representative JSONL, open representative Parquet if any exist, and trace the actual checkpoint logs. Report missing examples as unverified, not passed, in `final-F3.json`.
- [ ] F4. Ideal-state fidelity
  Verify IS-1–IS-3 against the matrix below; add numbered remediation todos for unmet rows. Save `final-F4.json`. Do not mark execution complete without all verifier approvals and the user's final okay.

## Commit strategy
No commits unless separately requested. Never stage credentials, manifested raw files, exports, private snapshots, or quota logs.

## Success criteria
| IS | Delivering todos | Proving QA scenario | Evidence |
| --- | --- | --- | --- |
| IS-1 | 2, 3, 8 | Inventory join preserves catalog-only rows without claiming local observations. | `task-3.json`, `task-8.json` |
| IS-2 | 1, 2, 4, 5, 6, 7 | Batch delta matches bytes and states; missing usage, quota and disk constraints withhold launch. | `task-1.json`, `task-2.json`, `task-4.json`–`task-7.json` |
| IS-3 | 4, 6, 7, 8 | Damaged partitions fail; published coverage traces validated partitions, known limits and freshness quarantine. | `task-4.json`, `task-6.json`–`task-8.json` |
