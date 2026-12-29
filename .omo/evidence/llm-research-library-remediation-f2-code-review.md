# F2 final code review: LLM research library

`codeQualityStatus: BLOCK` | `recommendation: REQUEST_CHANGES`

## CRITICAL

None found.

## HIGH

- **The eligibility regression suite is red against the intended copy-veto behavior.** `Research/Tests/test_llm_eligibility.py:78,97` expect exactly one `excluded` reference to the source revision. In the actual fixture graph, a claim packet also includes its evidence assessment (`Research/Tools/build_llm_research_index.py:249–252`); the claim's `cites` and assessment's `based_on` references are both excluded. Fresh discovery of the five eligibility tests returned exit 1: the shareable and local-only subtests at line 78 and the archived-dependency test at line 97 all saw `['excluded', 'excluded']` versus `['excluded']`. The early failures prevent later assertions from running, including source snapshot omission, approval diagnostics and strict closure denial. Assert the exact `cites` and `based_on` edges (origin, relation, target and status), retain the snapshot/strict checks, and rerun. Do not remove the assessment or change builder expansion to satisfy the stale expectations. The failure is in the tests; it does not demonstrate a copy leak.

## MEDIUM

- **Live capture rereads bytes after validating the revision and export permission.** `Research/Tools/llm_research_record_format.py:184–201,326–350` validates one read; `Research/Tools/build_llm_research_index.py:213–224` embeds a later read without checking that it matches. In this shared editable vault, a concurrent save can publish different bytes under the old pin and old permission decision, and then archive verification can reject that packet on the next replay. Capture the normalized text already parsed, or revalidate the exact bytes being embedded and abort on mismatch. This is a static consistency finding; no concurrent save or forbidden-payload leak was observed in the test runs.

## LOW

None found.

## Verification and scope

- Reviewed the actual untracked library tooling, schema, fixtures and tests in `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`, not just the tracked Git diff. Read the [prior BLOCK](llm-research-library-remediation-code-review.md), the [independent packet recovery review](llm-resume-2026-12-10/packet-recovery-independent.md), and checked the cited retry JSON for archive-only labeling, precision denial, copy-veto denial and the staged-path receipt.
- Fresh offline `python -B -m unittest discover -s Research/Tests -p <module>.py`: `test_llm_research_library` 49 passed; `test_llm_packet_builder` 15 passed; `test_llm_eligibility` 5 ran, 3 assertion failures described above. Strict root `scan()` returned 420 eligible Markdown paths, 266 parsed records and zero diagnostics with the inventory present. Staged-path tests require `git add` and are outside the authorized verification; no staged-path pass is claimed.
- No repeat of the old live promotion, historical freshness, availability precision or copy-veto failures was established: signal evaluation follows the exact executed frozen spec and exact reviewed run; archive verification and eligibility are separate, historical-only approvals are marked stale, and capture checks both the exact archived record and current same-ID denial. The fresh test failure must still be fixed; the independent CLI pass is not a substitute. Signed authority, actual statistical evidence, point-in-time fitness beyond the explicit clock contract, and recall of already-written artifacts are not established by these checks.
- `remove-ai-slops` and `programming` were not exposed in the skill registry or found in the checked local skill paths. Applied both documented fallback perspectives: no deletion-only, prompt-pinning, tautological or constant-mirroring tests identified, and no needless production data extraction, parsing, normalization, or abstraction identified in the scoped policy logic. The one-edge assertions violate the programming perspective's test robustness check and overfit the fixture's old output shape; the HIGH finding reflects the verified red regression suite, not a style preference.
- No JS eval/current attempt directory was available. This root fallback receipt uses the F2 goal suffix to preserve the old BLOCK artifact. No product edits or provider/raw data access; no staging, commit, push or Obsidian launch.
