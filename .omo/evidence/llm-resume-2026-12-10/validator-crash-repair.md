# Validator crash repair — 2026-12-10

**Bounded repair: PASS. Global strict validity: FAIL with 16 reported diagnostics.** Worktree: `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`. Python: 3.14.0.

## Reproduction and repair

From the worktree root, the native validator below exited 1 without writing its report. The traceback reached `scan` at `Research/Tools/validate_llm_research_library.py:113`, then `path_key` at `Research/Tools/llm_research_record_format.py:398`, where `path` raised `NameError: name 'path' is not defined. Did you mean: 'Path'?`.

```bash
python -B Research/Tools/validate_llm_research_library.py --root Research --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a261c1-strict-before.json
```

At line 398, replaced only `path` with the function parameter `relative_path`; both NFC normalization calls and the intervening `casefold()` are unchanged. The target was already untracked. The preimage Git blob ID was `0d53e15a4ebb2e857baf407aab725378323ec97f`; the postimage ID is `4ab885e77fa26e011cffb4c0e18e7921f192649e`; reversing the one token in memory restored the preimage ID. The staged diff was empty before and after, and HEAD remained `54c665de834d17ef08a2bfafd5c1e65f18d7a154`. No staging, commit, push, provider access, or raw-data access was performed.

## Verification and residuals

```bash
python -B Research/Tests/test_llm_research_library.py -v ResearchLibraryTests.test_casefold_and_nfc_path_collision_is_reported
python -B Research/Tools/validate_llm_research_library.py --root Research --strict --report C:/Users/Dell/Desktop/quant/.omo/evidence/llm-resume-2026-12-10/st_01a261c1-strict-after.json
```

The collision test errored with the same `NameError` before the edit and passed after it (one test, exit 0). Native strict validation then wrote a nonempty JSON report covering 255 records, with no traceback. It exited 1 with `valid: false`: two Sources digest mismatches, nine stale Sources relation references, four inventory `folder` findings, and one missing inventory row for `Records/Markets/concept-3247a960-19a3-47b3-abe5-34c2fdf3e512.md`. The [separate diagnostics file](st_01a261c1-residual-diagnostics.json) was checked for parsed equality against the report's full ordered diagnostics array, including duplicate findings. These are the residuals from this run; no inventory or packet policy changes were made.

[QA matrix](st_01a261c1-manual-qa.md) · [Pre-fix strict transcript](st_01a261c1-strict-before.log) · [Post-fix transcript](st_01a261c1-postflight.log) · [Native strict JSON report](st_01a261c1-strict-after.json)
