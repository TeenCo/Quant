# manualQa — F2 H2/H3 recovery (`st_01a257e0`)

**Verdict: FAIL for both findings; both still reproduce.** H2 has a structured parser contract but no packet eligibility check. H3 rejects an explicit `forbidden_copy` + `shareable` combination globally; it neither produces an exploratory exclusion for that combination nor denies an explicit `forbidden_copy` + `local_only` snapshot. The original prose-only `shareable` baseline still exports.

Reviewed main `.omo/evidence/llm-research-library-remediation-code-review.md:25–43` and the remediation worktree's `.omo/evidence/st_01a242e4/{baseline.txt,qa.py}`. The fresh legacy cases regenerated the same exact dataset and source revision digests and independently parsed the resulting packet JSON. `PASS` below means the named product expectation held, not that the finding is closed. Exact invocations are linked by line; each was printed before execution. Controls and tests ran with `-B`.

## surfaceEvidence

| Scenario ID | Criterion | Surface | Exact invocation | Verdict and actual outcome | artifactRefs |
|---|---|---|---|---|---|
| H2-legacy-root | H2 | Builder / exact packet | [run:3](cli-transcript.txt#L3) | FAIL: exit 0, one snapshot of date-only dataset without structured proof. | run:3–6 |
| H2-date-validator | H2 | Strict validator / full approval graph | [run:11](cli-transcript.txt#L11) | FAIL: exit 0, no diagnostics; current approval accepts `date_only` with `fitness: fit`. | run:11–13 |
| H2-date-root | H2 | Builder / exact packet | [run:14](cli-transcript.txt#L14) | FAIL: exit 0, one packet with `date_only` snapshot and no exclusions. | run:14–17 |
| H2-date-index | H2 | Builder / index | [run:18](cli-transcript.txt#L18) | FAIL: exit 0; index includes the date-only snapshot with no exclusions. | run:18–21 |
| H2-date-exploratory | H2 | Builder / claim packet | [run:22](cli-transcript.txt#L22) | FAIL: exit 0; date-only dependency resolved and captured. | run:22–25 |
| H2-date-strict | H2 | Builder / exact assessment packet | [run:26](cli-transcript.txt#L26) | FAIL: exit 0; date-only dependency resolved and captured. | run:26–29 |
| H2-date-approval | H2 | Builder / exact approval packet | [run:30](cli-transcript.txt#L30) | FAIL: exit 0; date-only exact reviewed dependency captured. | run:30–33 |
| H2-timestamp-root | H2 | Builder / exact packet | [run:34](cli-transcript.txt#L34) | PASS: exit 0; independent `2026-10-20T12:34:56Z` clock with unchanged coverage and distinct retrieval `2026-10-21T00:00:00Z`. | run:34–37 |
| H2-date-archive | H2 | Builder / archive fallback | [run:38](cli-transcript.txt#L38) | FAIL: exit 0, old date-only root served after precise revision was authored; preexisting packet unchanged. | run:38–41 |
| H2-current-date-override | H2 | Builder / archive fallback | [run:42](cli-transcript.txt#L42) | FAIL: exit 0, old precise root served despite a date-only current same-ID revision; preexisting packet unchanged. | run:42–45 |
| H2-timestamp-date-token | H2 | Builder / parser boundary | [run:46](cli-transcript.txt#L46) | PASS: exit 1, `availability_precision` diagnostic, zero artifacts. | run:46–48 |
| H2-timestamp-retrieval-alias | H2 | Builder / parser boundary | [run:49](cli-transcript.txt#L49) | PASS: exit 1, `availability_precision` diagnostic, zero artifacts. | run:49–51 |
| unknown-rights-dataset | H2 | Builder / isolated exact packet | [control:1](controls-transcript.txt#L1) | PASS: independent timestamp cannot override unknown rights; exit 1 `excluded_access`, zero artifacts. | control:1–2 |
| unknown-precision-dataset | H2 | Builder / isolated exact packet | [control:3](controls-transcript.txt#L3) | FAIL: exit 0, exported `unknown` precision despite valid retrieval and no timing proof. | control:3–5 |
| H3-prose-root | H3 | Builder / exact packet | [run:7](cli-transcript.txt#L7) | FAIL: exit 0; unclassified legacy `shareable` source carries synthetic copy marker. | run:7–10 |
| H3-metadata-root | H3 | Builder / exact packet | [run:55](cli-transcript.txt#L55) | PASS: exit 0; permitted bibliographic control captured without marker. | run:55–58 |
| H3-shareable-validator | H3 | Strict validator | [run:59](cli-transcript.txt#L59) | PASS: exit 1, `export_content` contradiction diagnostic, no marker in report. | run:59–61 |
| H3-shareable-source_revision | H3 | Builder / exact packet | [run:62](cli-transcript.txt#L62) | PASS for no capture: exit 1, no packet or marker; global `invalid_record`, not a typed exclusion. | run:62–64 |
| H3-shareable-claim | H3 | Builder / exploratory packet | [run:65](cli-transcript.txt#L65) | FAIL: global `invalid_record` aborts the entire claim; no packet with excluded `cites` and `based_on` edges. | run:65–67 |
| H3-shareable-evidence_assessment | H3 | Builder / strict packet | [run:68](cli-transcript.txt#L68) | PASS for no capture: exit 1, no packet or marker; global `invalid_record`. | run:68–70 |
| H3-current-shareable-override | H3 | Builder / archive fallback | [run:71](cli-transcript.txt#L71) | PASS for blocking the request: global `invalid_record` exit 1; only the old, unchanged packet remains. | run:71–74 |
| H3-local_only-validator | H3 | Strict validator / full approval graph | [run:75](cli-transcript.txt#L75) | FAIL: exit 0, no diagnostics for approval reviewing explicitly forbidden content. | run:75–77 |
| H3-local_only-source_revision | H3 | Builder / exact packet | [run:78](cli-transcript.txt#L78) | FAIL: exit 0, forbidden snapshot and marker captured. | run:78–81 |
| H3-local_only-claim | H3 | Builder / exploratory packet | [run:82](cli-transcript.txt#L82) | FAIL: exit 0, exact `cites` and `based_on` both resolved; snapshot and marker captured. | run:82–85 |
| H3-local_only-evidence_assessment | H3 | Builder / strict packet | [run:86](cli-transcript.txt#L86) | FAIL: exit 0, exact `cites` and `based_on` both resolved; snapshot and marker captured. | run:86–89 |
| H3-current-local_only-override | H3 | Builder / archive fallback | [run:90](cli-transcript.txt#L90) | FAIL: exit 0, previously permitted archived root served despite the current veto. | run:90–93 |
| H3-legacy-archive | H3 | Builder / archive fallback | [run:94](cli-transcript.txt#L94) | FAIL: exit 0, verified prose-only historical root still served with marker. | run:94–97 |
| H3-local_only-index | H3 | Builder / index | [run:98](cli-transcript.txt#L98) | FAIL: exit 0, index includes forbidden snapshot and marker. | run:98–101 |
| H3-local_only-approval | H3 | Builder / approval packet | [run:102](cli-transcript.txt#L102) | FAIL: exit 0, approval packet includes forbidden snapshot and marker. | run:102–105 |
| restricted-source_revision | H3 | Builder / isolated exact packet | [control:6](controls-transcript.txt#L6) | PASS: exit 1, `excluded_access`, zero artifacts. | control:6–7 |
| restricted-claim | H3 | Builder / isolated exploratory packet | [control:8](controls-transcript.txt#L8) | PASS: exit 0, both exact edges `excluded`; zero target snapshots and no marker. | control:8–10 |
| restricted-evidence_assessment | H3 | Builder / isolated strict packet | [control:11](controls-transcript.txt#L11) | PASS: exit 1 with `based_on: excluded_access`, zero artifacts. | control:11–12 |
| scoped-existing-tests | H2/H3 regression control | Unittest CLI | [validator suite](cli-transcript.txt#L115), [builder suite](cli-transcript.txt#L117) | PASS: 49 + 15 existing tests, both exit 0; these passes do not establish H2/H3 coverage. | run:115–118 |

Full-chain unknown-rights and restricted attempts in `run:52–54,106–114` aborted on unrelated approval diagnostics before the desired export checks. The isolated cases above removed the synthetic approval and used a `testing` hypothesis; those are the completed controls, not inferences from the aborted attempts.

## adversarialCases

| Scenario ID | Criterion | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| H2-timestamp-date-token / H2-timestamp-retrieval-alias | H2 | Invalid or substituted clock | Reject a date masquerading as an instant and a timestamp copied from retrieval. | PASS | run:46–51 |
| H2-legacy-root / H2-date-root / unknown-precision-dataset | H2 | Missing or coarse proof | Keep records representable but decline exact capture with a precision reason. | FAIL | run:3–6,14–17; control:3–5 |
| H2-date-index / H2-date-exploratory / H2-date-strict | H2 | Inconsistent graph eligibility | Omit index seed and exploratory dependency with explicit reason; strict closure aborts. | FAIL | run:18–29 |
| H2-date-validator / H2-date-approval | H2 | `fitness: fit` substitutes for availability | Data approval must reject a date-only dependency. | FAIL | run:11–13,30–33 |
| H2-date-archive / H2-current-date-override | H2 | Historical revision bypass | Neither a better current revision nor a better archived revision bypasses the precision boundary. | FAIL | run:34–45 |
| unknown-rights-dataset | H2 | Timing confused with rights | Precise availability does not override unknown rights. | PASS | control:1–2 |
| H3-shareable-validator / H3-shareable-source_revision / H3-shareable-evidence_assessment | H3 | Contradictory declaration | Flag contradiction and emit no root or strict packet, without reproducing synthetic payload in errors. | PASS | run:59–64,68–70 |
| H3-shareable-claim | H3 | Global diagnostic aborts exploratory context | Return claim packet with both pinned edges excluded and no forbidden snapshot. | FAIL | run:65–67; control:8–10 |
| H3-local_only-source_revision / H3-local_only-claim / H3-local_only-evidence_assessment / H3-local_only-index / H3-local_only-approval | H3 | Access label overrides explicit veto | Deny capture independently of `local_only`, including index and approval closure. | FAIL | run:75–89,98–105 |
| H3-prose-root / H3-legacy-archive / H3-current-local_only-override | H3 | Legacy omission or archive override bypass | Do not assume unaudited legacy permission; current explicit veto blocks old exact root. | FAIL | run:7–10,90–97 |
| restricted-source_revision / restricted-claim / restricted-evidence_assessment | H3 | Ordinary restricted control | Exact and strict requests fail; exploratory packet omits both dependency edges' target content. | PASS | control:6–12 |

## Live code and test locations

Paths are relative to `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`.

- **What is present:** `Research/Tools/llm_research_record_format.py:34–45` declares both fields and allows legacy absence; `:96–111,254–259` checks independent UTC timestamp syntax, export enum, and the `shareable` contradiction; `:322–355` handles unknown reasons. Parser returns a record with diagnostics at `:318`; `Research/Tools/validate_llm_research_library.py:113–119` retains it and reports diagnostics.
- **H2 gap:** `Research/Tools/build_llm_research_index.py:58–59` tests rights only, used by archive candidate admission at `:108–132`, index seeds at `:187–188`, exact/current checks at `:194–201`, and outgoing references at `:213–225`. `Research/Tools/validate_llm_research_library.py:386–391` checks `fitness` and unresolved scalar sentinels, not date-only precision.
- **H3 gap:** `Research/Tools/build_llm_research_index.py:155–164` treats the contradiction as globally fatal; `:58–59,194–225` ignores `export_content` when deciding capture and reads the entire Markdown at `:205–208`. Archive admission and current overrides use the same access-only predicate (`:127–132,167–170,194–201,213–225`). Validator approval rights closure at `Research/Tools/validate_llm_research_library.py:377–379` also uses only access and rights basis.
- **Tests inspected and run:** `Research/Tests/test_llm_research_library.py:45–71,210–220`, `Research/Tests/fixtures/valid/chain.json:5–7,13–14`, and `Research/Tests/test_llm_packet_builder.py:63–108,252–305`. The fixture repins real files in dependency order; existing graph/access controls do not exercise the structured H2/H3 cases above.

## Receipt and cleanup

`agentToolkit.status()` via JS returned `ULW_LOOP_PLAN_MISSING`; evidence is in the main checkout `.omo/evidence/st_01a257e0/`. From that checkout the run commands were `python -B .omo/evidence/st_01a257e0/cli_driver.py` and `python -B .omo/evidence/st_01a257e0/controls.py`, captured by `tee` to the paths below. The inspected implementation and tests already existed in the working tree; scoped `git ls-files` returned no tracked entries for the three tools and two test modules. This receipt is for live files at base HEAD `54c665de834d17ef08a2bfafd5c1e65f18d7a154`, not a claim they were committed. The worktree's HEAD, porcelain status and six scoped content SHA-256 fingerprints matched before and after the main run (`run:1–2,120–121`). Both temporary roots and their vaults and generated JSON were removed and checked absent (`run:120`, `control:13`). Only task evidence was written outside temp. No product or tracked test edits, staging, publication, Obsidian, real raw-data access, or subdelegation.

## artifactRefs

| ID | Kind | Description | Path |
|---|---|---|---|
| run | CLI transcript and parsed JSON evidence | Exact process arguments, exits, reports, packet hashes/fields/statuses, existing tests and worktree receipt | `.omo/evidence/st_01a257e0/cli-transcript.txt` |
| control | CLI transcript and parsed JSON evidence | Isolated unknown rights, unknown precision and restricted-source scenarios | `.omo/evidence/st_01a257e0/controls-transcript.txt` |
| driver | Evidence-only Python harness | Generates synthetic exact pins and launches the live product CLIs | `.omo/evidence/st_01a257e0/cli_driver.py` |
| control-driver | Evidence-only Python harness | Isolates ordinary rights checks from the approval graph | `.omo/evidence/st_01a257e0/controls.py` |
