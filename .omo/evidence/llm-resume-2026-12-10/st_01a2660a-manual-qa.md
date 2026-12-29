# manualQa — Task 11/14 read-only audit (st_01a2660a)

Scoped strict and saved-snapshot reconciliation pass. All five rows remain `blocked` in the live CSV; recommend closing only rows 60 and 66 as documentation dispositions. Task 11 overall remains open, and Task 14 integrated acceptance still depends on Tasks 11 and 13. SDK status supplied no attempt path; evidence uses the caller directory.

## surfaceEvidence

| Scenario | Criterion | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | T11 scoped strict | Validator CLI | In remediation worktree: `python -B -X utf8 Research/Tools/validate_llm_research_library.py --root Research --paths Research/Data Research/Engineering Research/Tools Research/Records/Data Research/Records/Engineering Research/Records/Tools --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a2660a-strict.json` | PASS: `valid: true`, zero diagnostics | V |
| S2 | T11 disposition audit | Live CSV | `functions.grep` on `Research/Data/LLM research library inventory.csv` with regex `blocked\r?$`; `functions.read` offset 60 limit 8 | PASS: exactly rows 60, 64–67, all in Data | I |
| S3 | T14 exact saved totals and provenance | Saved transcript and live Markdown | `functions.read` on `lse-manifest-preflight.md` section Q; `functions.grep` pattern `17:47:16`, context 8, on N1/N2 | PASS: both notes match saved scope, totals, exact query timestamps and limits | Q, N1, N2 |
| S4 | T14 historical checkpoints | Local byte-check CLI | From caller root: `node .omo/evidence/llm-resume-2026-12-10/lse-notes-byte-check.mjs` | PASS: preimages recovered at 5,812 and 11,059 bytes, both expected SHA-256 digests | B, N1, N2 |

## adversarialCases

| Scenario | Criterion | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| A1 | T14 missing input | Missing worktree manifests mistaken for zero/complete | Both live notes explicitly say unknown and separate project-root partial counts | PASS for live note interpretation of saved `SQLITE_CANTOPEN` evidence; no manifest reopened | Q, N1, N2 |
| A2 | T11 packet eligibility | Date-only proof treated as usable | Explicit packet rejection rather than guessed clock | Historical CLI evidence corroborated: `H2-date-only-root` exit 1, `excluded_availability_precision`. Not a fresh packet verdict; the prior synthetic fixture was cleaned up and packet execution was outside this scoped audit. | P |

## Disposition recommendations

| CSV line | Note | Recommendation |
|---|---|---|
| 60 | Exhaustive dataset inventory and transformation protocol | Close as `migrated` with existing `split` and registered method `method-1e9f22ba-4c72-4087-905c-9fe454ea68f7`. The dated workspace reconciliation is present. Do not revive the generic dataset reservation. |
| 66 | LSE daily series acquisition pilot | Close as `migrated` with existing in-place `refresh`. The manifest-only summary is exact and the old pilot is preserved. No claim of acquisition completion. |
| 64 | LSE bounded schema sample findings 2026-10-18 | Retain `blocked`: needs authorized, dated bounded schema/QC metadata and current options-chain freshness/expiry and DTE evidence. Manifest totals cannot refresh the finding. |
| 65 | LSE catalog coverage review 2026-10-18 | Retain `blocked`: needs a permitted current dated catalog capture, scoped key/category counts and metadata QC, not acquisition queue counts. |
| 67 | London Strategic Edge | Retain `blocked`: needs current authoritative access, account entitlement/quota and data-rights evidence, including use/retention/redistribution as applicable; the walkthrough and SDK license do not establish those. |

Both notes give query times `2026-12-10T17:47:16.456402+00:00` (daily/series) and `2026-12-10T17:47:16.577238+00:00` (reference); 19,780 tasks = 14,145 complete + 5,632 pending + 3 blocked, 14,548,610 rows, 15,261 pages, 5,036,368,651 recorded bytes; 692 reference tasks pending, 0 recorded output bytes. The pilot also matches the saved per-kind task breakdown and both file mtimes. Neither note establishes partition integrity, catalog completeness or point-in-time fitness. No product edits, staging, provider or raw-data reads, manifest opens, or live app use.

## artifactRefs

| ID | Kind | Description | Path |
|---|---|---|---|
| V | JSON | Fresh scoped strict report | [st_01a2660a-strict.json](st_01a2660a-strict.json) |
| I | CSV | Live inventory, rows 60 and 64–67 | `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research/Data/LLM research library inventory.csv` |
| Q | Saved CLI transcript | Read-only preflight, exact query times, task/page/byte aggregates and missing paths | [lse-manifest-preflight.md](lse-manifest-preflight.md) |
| N1 | Markdown | Live pilot, lines 62–69 | `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research/Data/LSE daily series acquisition pilot.md` |
| N2 | Markdown | Live protocol, lines 12–19 | `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research/Data/Exhaustive dataset inventory and transformation protocol.md` |
| B | CLI result | Fresh byte checker stdout: `P removed [5812,7206); original 5812 bytes 2f02a1cc206e9f7455590c86cdad1f42caff22c9a2d61c0ba92990d11221a99c; PASS` and `I removed [1088,2092); original 11059 bytes e21f36ccf1b06e4f6186e4b4eadc198125392ff0642a45e62394441cb6518a20; PASS` | This matrix; [checker](lse-notes-byte-check.mjs) |
| P | JSON | Saved packet CLI argv and output, `H2-date-only-root` | [h2-cli.json](st_01a2622a-retry/h2-cli.json) |
