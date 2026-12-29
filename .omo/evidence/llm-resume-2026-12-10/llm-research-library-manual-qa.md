# manualQa — llm-research-library / migration baseline

Executor `st_01a26112`. The matrix covers the delegated read-only baseline. `PASS` applies only to the named observation or control; there is no final strict or desktop verdict here. SDK status returned `ULW_LOOP_PLAN_MISSING`, so artifacts use the caller's evidence directory.

## Exact invocations

**C1 — Local filesystem/CSV/Markdown/record parser**

```sh
cd 'C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation' && python -B -X utf8 'C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/migration-probe.py'
```

**C2 — Market patch postimages, live destinations and exact pins**

```sh
cd 'C:/Users/Dell/Desktop/quant' && python -B -X utf8 '.omo/evidence/st_01a257e1/st_01a260f1-markets-check.py'
```

**C3 — Direct inspection of original notes and method/hypothesis caveats**

Read `Research/Markets/Options/Volatility surface Greeks and event variance.md` lines 1–73, `Research/Markets/Fixed Income/Bond duration curve and credit decomposition.md` lines 1–72, and the Options/Fixed Income hypotheses referenced in E1. Search the candidate `Research/Records/Markets` with `glob=method-*.md`, regex `^(scope|inputs|assumptions|failure_modes|unknowns|access|rights_basis):`, limit 73; search the same directory with `glob=hypothesis-*.md`, regex `^availability_constraints:`, limit 15; search `Research/Markets` with `glob=*.md`, regex `survivorship|feature.ready|redistribut|preliminary|delist`, limit 50. See the table in E1 for the particular comparisons.

## surfaceEvidence

| Scenario id | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| MI | Tasks 8–13: actual eligible file inventory | Local Markdown tree and CSV | C1 | PASS — 408/408, zero omissions, stale paths, duplicate rows or case collisions in the capture | E1, E2 |
| M09 | Task 9: allocation identities, reachability and overview return routes | Local file graph and exact revisions | C1 | PASS — 39 reachable originals and 58/58 matching, registered direct round trips | E1, E2 |
| M10 | Task 10: workflow link and registered records | Local workflow note, CSV, link graph and records | C1 | PASS — 56/56 direct round trips and exact self-digests; both workflow and CSV point to existing `Research/Market data.md` | E1, E2 |
| M11 | Task 11: Data/Engineering/Tools dispositions and exact records | Local files, CSV and record parser | C1 | FAIL at capture — one self-digest mismatch. All 41 referenced allocations have files and rows; five legitimately blocked originals and seven indirect wrapper returns are separate findings | E1, E2, E5 |
| M12 | Task 12: dispositions, stable source identities and navigation | Local source and typed files, CSV, exact reference and wiki-graph audit | C1 | FAIL at capture — 15 pending rows, 18 no-return allocations, two stale citation/evidence pins and one dead index link. No missing allocated file | E1, E2, E5 |
| M13-N | Task 13: eight overview routes and workspace allocations | Local market Markdown, CSV, link graph and exact revisions | C1 | PASS for static routes and allocation presence — eight overviews, ten topic routes and 30/30 direct round trips; separate from status and shared gaps below | E1, E2 |
| M13-P | Task 13: bounded market patch caveat preservation | Live Markdown compared with reconstructed, hash-anchored patch preimages and typed fields | C2 and C3 | PASS for the 15-file patch and named caveats observed across the eight chains; no all-record preservation claim | E1, E3, E4 |
| M13-S | Task 13 reference `Market microstructure.md` and separate shared-market inventory | Local shared Markdown and exact inventory allocations | C1 | FAIL — 18 workspace originals still pending; across four distinct shared originals another 12 allocations are genuinely absent, including the three for market microstructure | E1, E2 |
| M-GUI | Tasks 10/13 and F3: actual Obsidian navigation | Desktop | Not runnable by this audit: requires coordinator-authorized staged vault and native desktop actions/screenshots, not the original vault | FAIL (missing prerequisite); no desktop result inferred | E1 |
| M-STRICT | Tasks 9–13: final strict gate | Native validator CLI | Not run by this child: requires finished concurrent revision repairs and coordinator's final strict run with actual record selection | FAIL (missing prerequisite at baseline); pre-repair JSON is not final | E1, E5 |

## adversarialCases

| Scenario id | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| A01 | Tasks 8–13: exact inventory paths | Missing original / misleading row-only coverage | Remove the real registered Futures overview from the in-memory file set only; the CSV entry then becomes stale | PASS, C1 | E1, E2 |
| A02 | Tasks 9/12: real return navigation | Misleading provenance or embed | Bare provenance text or an embedded link must not count as a clickable return wiki route; qualified link control counts | PASS, C1 | E1, E2 |
| A03 | Task 13: link audit | Ambiguous bare basename | Insert a second `Futures.md` candidate into the live resolver's in-memory path index: bare `Futures` is ambiguous; qualified control still resolves uniquely | PASS, C1; static resolver only | E1, E2 |
| A04 | Task 13 and historical ledger 183 | Stale exact revision / stale baseline | Real new method pins resolve, old preimage pins do not; removed routes fail even when live destinations remain | PASS, C2 — four old pins rejected, 14 route preimage controls | E1, E3, E4 |
| A05 | Task 13: unknown implementation not invented | Missing or duplicated reason for `not_applicable` | In-memory removal and duplication of locator reasons both rejected for three live methods; one reason in live control | PASS, C2 | E1, E3, E4 |
| A06 | Tasks 9–13: dirty candidate / concurrent edits | Stale state and unintended mutation | Hash observed audit inputs before and after; check immutable HEAD and empty stage and conflict streams without taking optional Git locks | PASS, C1 and C2 for their captures; later concurrent repairs remain possible | E1, E2, E4 |
| A07 | Task 13: full caveat-preservation regression | Required prose-only timestamp caveat removed | A full all-record semantic parity audit flags deletion even when typed keys remain | FAIL (not established): no agreed complete per-record semantic comparison or repeated prose-only mutation for this lane; the scoped hash verifier is not a substitute | E1 |

No network service, browser or terminal UI is part of these data-shaped migration scenarios. Packet permission/timestamp and null promotion scenarios belong to the separate eligibility lane; this matrix makes no claim that their historical failures passed.

## artifactRefs

| id | kind | description | path |
|---|---|---|---|
| E1 | observed results and reproduction | Captured totals, exact outstanding rows/routes, caveat observations, commands, hashes and cleanup | `C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/migration-baseline.md` |
| E2 | QA probe | Read-only join of real files/CSV, native parser, graph and in-memory controls | `C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/migration-probe.py` |
| E3 | QA probe | Market hash/postimage/route checker read and actually rerun during the audit | `C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e1/st_01a260f1-markets-check.py` |
| E4 | independently corroborated earlier evidence | Prior market report matched by C2 rerun for scoped live postimage checks | `C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e1/st_01a260f1-markets-results.txt` |
| E5 | native pre-repair JSON | Corroborates the independently observed one digest defect and two stale exact pins, not final state | `C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a26111-strict-before.json` |
