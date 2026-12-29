# manualQa — Task 10/11 narrow patch handoff

Candidate: `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`, HEAD `54c665de834d17ef08a2bfafd5c1e65f18d7a154`. Toolkit status returned `ULW_LOOP_PLAN_MISSING`; the caller's evidence directory is the fallback. The payload was replayed against the live Markdown in memory, with exact unique hunk matching. It was not applied to the candidate. Navigation verdicts are for the parsed wiki-link graph, not an Obsidian UI session.

Invocation V, from `C:/Users/Dell/Desktop/quant`: `PYTHONIOENCODING=utf-8 python -B C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e3/t10-t11-check.py` (exit 0). The check invokes the candidate's native `scan(..., strict=True)` with only the five patched Markdown reads overlaid for the proposed state; the inventory and all other inputs use their on-disk contents. Revisions were also probed directly via `python -B C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e3/t10-t11-revisions.py` (exit 0).

## surfaceEvidence

| Scenario ID | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| P-01 | Task 10 retained navigation (rows 260, 261) | Parsed candidate wiki-link graph, baseline vs patch | V | PASS — both formerly orphaned templates are directly linked by `Research/index.md`; original notes unchanged. | patch, result |
| P-02 | Task 11 direct split backlinks (rows 85, 302) | Parsed candidate wiki-link graph, baseline vs patch | V | PASS — both typed records link directly to their source guides; existing forward links still resolve. | patch, result |
| P-03 | Task 11 point-in-time clock example (row 58) | Parsed card values normalized to UTC | V | PASS — receipt is now 2 seconds after publication; the feature becomes ready 1 second after cutoff and remains ineligible. | patch, result |
| P-04 | Task 11 exact revision integrity | Native hasher, authored reference scan, strict validator | V | PASS — concept, dataset, and dependent method have new correct digests. Only the method pins the concept. No authored Markdown pin to the dataset or method required a further repin. The complete native diagnostic list is unchanged (80 global, 0 against the five patch paths). | patch, result |
| P-05 | Read-only handoff and no inventory edit | Payload write-set and candidate byte comparison | V | PASS — all hunks matched uniquely; payload targets exactly five Markdown files; those candidate files and the inventory remained byte-identical. | patch, result |
| P-06 | Task 11 vault-wide native strict validity (baseline context) | Native strict validation without filtering diagnostics | V | FAIL — the existing 80 global inventory and Markets diagnostics still prevent a strict pass; exact diagnostics matched both the fresh baseline and the prior saved report. Vault-wide remediation is outside this payload. | result, prior |

## adversarialCases

| Scenario ID | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| PA-01 | Task 10 retained navigation | Existing document orphaned despite retained disposition | Both templates resolve directly from the actual index, not merely from a text match. | PASS | result |
| PA-02 | Task 11 split provenance | Indirect graph routes mask missing direct backlink | Both original guides are immediate backlink targets, with forward edges intact. | PASS | result |
| PA-03 | Task 11 point-in-time semantics | Mixed timezones and a feature ready after cutoff | Fix publication-to-receipt ordering without moving readiness to or before the decision cutoff. | PASS | result |
| PA-04 | Task 11 exact revision integrity | Body changes while an exact pin still points to the previous revision | Native validator emits `stale_revision` if the original method is retained against the patched concept; complete patch adds no diagnostic. | PASS | result |
| PA-05 | Narrow patch and candidate protection | Extra file or inventory edit | Only the five specified Markdown paths appear in the payload and checked on-disk bytes remain unchanged. | PASS | patch, result |

## artifactRefs

Paths are relative to `C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257e3/`.

| ID | Kind | Description | Path |
|---|---|---|---|
| patch | apply_patch payload | Complete candidate-root patch including all three revision updates and the dependent repin | `t10-t11-narrow.apply_patch` |
| result | Parsed CLI evidence | Selected actual output, including baseline failures, replay results, stale-pin rejection, and unchanged file hashes | `t10-t11-focused-result.txt` |
| runner | Python evidence driver | Replays the payload and invokes focused scenarios | `t10-t11-check.py` |
| revisions | Python evidence driver | Direct native revision probe | `t10-t11-revisions.py` |
| import | Python driver support | Imports the standalone revision probe into the focused checker | `t10_t11_revisions.py` |
| prior | Native JSON report | Prior strict diagnostics, compared against a fresh baseline and overlay | `scoped-native.json` |
