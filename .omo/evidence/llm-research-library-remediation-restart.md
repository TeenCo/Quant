# Research library remediation restart — 2026-12-08

The [direct-mode plan](../plans/llm-research-library.md) is still open. The candidate is `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`. Keep the original vault and Wave 3 candidate protected; no staging, commits, or PR. Preserve `.obsidian`, historical vault log entries, and raw LSE payload boundaries. Use only a fresh Markdown/JSON staging vault for Obsidian acceptance.

## Task 9: evidence and restart

- Independent baseline: `C:/Users/Dell/AppData/Local/Temp/quant-st_01a241bb-task9-qa/task-9-manual-qa.md`. Both native strict scopes exited 1 with 38 global inventory omissions. It also found 24 missing direct return routes and three indirect-only returns.
- Navigation worker: `C:/Users/Dell/AppData/Local/Temp/quant-st_01a242e8-task9-nav/task-9-manual-qa.md`. It reported 39 reachable overviews and 58 exact allocations with direct return routes after 27 link additions and four pin corrections. Both native strict scopes exited 1 with 36 global inventory omissions. This is a worker claim, not an independent acceptance verdict.
- **Inventory patch applied and independently verified** in [Task 9 manual QA](st_01a257e6/llm-research-library-manual-qa.md) and [observed output](st_01a257e6/observed-output.txt). At that checkpoint the CSV SHA-256 was `cdcaf3276bb8e5bbf444215f673e2ba06e0c2d27f53f87582666321fb1ca7dea`, 169,468 bytes, 332 LF, no BOM or CRLF. The two Machine Learning routes, the adjacent Mathematics portfolio route, and the preserved Cboe Sources route matched the live index and resolved with exact case. Reversing the three substitutions reproduced the recorded preimage. Do not reapply the patch; legitimate registrations will change the full-file digest.
- For an exact replay against the preserved preimage only: find the `index.md` row (then line 313), require unique old tokens and a unique insertion anchor, and edit only `links_to_preserve`. Case-correct `Machine learning/` to `Machine Learning/` for `Supervised learning` and `Sequence models`, retaining their labels. After `[[Portfolio construction and estimation risk]]`, insert `[[Mathematics/Portfolio construction]]`. Verify byte equality against the expected postimage and compare all four wiki-links with `Research/index.md`.

The independent verifier ran both commands: narrow exit 1 with 0 selected; expanded exit 1 with 58 selected. Both had the same 77 global inventory omissions (53 Sources, 24 Markets) and three global Markets locator diagnostics as the baseline. After serial CSV integration and locator repairs, repeat from the candidate with `A` set to a fresh external evidence directory:

```bash
export PYTHONDONTWRITEBYTECODE=1
python Research/Tools/validate_llm_research_library.py --root Research --paths Research/Mathematics Research/Economics Research/Econometrics "Research/Machine Learning" --strict --report "$A/task-9-validation.json"
python Research/Tools/validate_llm_research_library.py --root Research --paths Research/Mathematics Research/Economics Research/Econometrics "Research/Machine Learning" Research/Records/Mathematics Research/Records/Economics Research/Records/Econometrics "Research/Records/Machine Learning" --strict --report "$A/task-9-expanded.json"
```

Record both exits, selected record counts and report paths. Separately verify the 39 overviews, 58 exact allocations, direct routes, corrected CSV links, empirical evidence or explicit unverified-lead designations, and an adversarial missing-backlink control. A navigation pass does not clear strict inventory omissions.

## Other open lanes

| Worker | Scope | Checkpoint |
| --- | --- | --- |
| `st_01a257df` | Independent H1, including archived approval | Dispatched; read its fresh output before disposing of H1. Recovered earlier worker logs in candidate `.omo/evidence/st_01a242e7/` do not constitute independent acceptance. |
| `st_01a257e0` | Read-only H2/H3 live reproduction | Dispatched; compare its fresh result to candidate `.omo/evidence/st_01a242e4/baseline.txt` and the [F2 review](llm-research-library-remediation-code-review.md) before sending only unfinished fixes. F2 remains blocked. |
| `st_01a257e1` | Read-only Sources and Markets audit | [Complete](st_01a257e1/llm-research-library-manual-qa.md): 77 registrations for existing records, 43 missing Sources returns, 14 missing Markets routes, and three Markets locator diagnostics. The Task 12 finish artifact was empty. Apply the reviewed CSV delta with one writer. |
| `st_01a257e3` | Independent workflow and Engineering migration audit | [Complete](st_01a257e3/llm-research-library-manual-qa.md): two retained templates lack inbound routes, two split allocations lack direct returns, and the fictional receipt precedes publication. Native diagnostics do not overlap Task 10/11. |

Then reconcile both LSE manifests through read-only SQLite connections after Tasks 11 and 13; rebuild the deterministic index and packets; refresh navigation and append the vault log. Run full offline tests, strict validation, repeat builds, protected-file hash checks and actual staged Obsidian QA. Record dispositions and cleanup in the [execution ledger](../ulw-execute/ledger.jsonl), then update the plan. Do not close the broader goal on these partial receipts.

## 2026-12-09 restart addendum

The [inventory preflight](st_01a257eb/st_01a25bd7-manual-qa.md) returned `STOP_ALREADY_POSTIMAGE` (exit 2). The candidate CSV is already the 408-row guarded postimage (195,771 bytes, SHA-256 `d2b22f56fcfad9b2f32db44625e4dec99594b5c2b0ed7235d4997364fd9b6935`). Do not replay the 77-row patch or use the older Task 9 whole-file hash as today's invariant. Check the four exact index tokens on the current CSV and rerun both saved Task 9 commands only against stable inputs; the older strict results above still stand as historical evidence.

The category routes failed before editing. The [execution ledger](../ulw-execute/ledger.jsonl) records the replacement dispatch: `st_01a25bd8` workflow/Engineering, `st_01a25bd9` Markets, `st_01a25bda` Sources, and `st_01a25bdb` packet eligibility. Reconcile each terminal receipt against live files before applying another patch. Independently verify finished lanes; check for exact cross-lane revision repins before running global checks or rebuilding generated output. Inventory registration is only a byte-level confirmation, not acceptance of these migrations.

Markets remains unapplied. [Worker `st_01a25bd9`](st_01a257e1/st_01a25bd9-manual-qa.md) verified the payload SHA-256 and 15 unique preimages, then stopped before writing because its tool lane lacks a permitted patch editor. The `writing` retry (`st_01a25bdc`) and `visual-engineering` retry (`st_01a25bdf`) both returned Gemini 4 Argon HTTP 404 before any tool call. Do not repeat either route with that model.

Restart Markets with an edit-capable product worker. From the primary checkout, verify `markets-remediation.apply_patch` in `.omo/evidence/st_01a257e1/` hashes to `a2dc2fd1bdfbdfcb9f26e7455efdd73ec8f59473b5a7230a5187b54a82b76b89`, then run `python -B -X utf8 .omo/evidence/st_01a257e1/st_01a25bd9-preimages.py pre`. Stop on any drift. Apply only the 15 Markdown hunks to the remediation worktree with `apply_patch`; the inventory is not part of this patch. Run the same checker with `post`, then independently verify 14 restored routes, four exact revision pins, and the three locator fixes. These scoped checks do not establish Task 13 acceptance.
