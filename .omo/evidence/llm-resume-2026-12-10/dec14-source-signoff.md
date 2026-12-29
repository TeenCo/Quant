# Dec 14 — independent Sources signoff

**7 close as bounded local attributions; 1 remains HOLD (14).** Criterion T12 is limited to the missing details in the eight original HOLD rows, exact locators, and review scope. Hashes and strict validation were not repeated. No external, vendor, or raw material was accessed.

## manualQa

### surfaceEvidence

Surface L: local Markdown in `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research/`. Invocation: `functions.grep` in `Records/Sources` for the row's `claim-`, `evidence_assessment-`, and `source_revision-` filename prefixes below; inspect statement/scope, relations, limitations, locator, review depth and assessment fields. Compare against `Sources/<note>.md` using `functions.read` (09, 10, 12, 15; also 07 at 69–72 and 14 at 72–106) or `functions.grep` for the named `##` heading with 14 following lines (02, 07, 13, 14). Row 14 additionally used `functions.read` on the full claim. Both assessment and revision locators name the note and headings shown below, suffixed `(local authored note only)`. All eight revisions and assessments say `excerpt`; assessments are unassessed `reports`, with no primary review claimed.

| Scenario | Criterion | Surface / invocation | Verdict | Finding | artifactRefs |
|---|---|---|---|---|---|
| 02 | T12 | L / E02 | PASS — close | `How to interpret the data`: claim and assessment distinguish reference from executable and now carry event/reference, first publication, UTC retrieval, revision/version and the latest-history-only fallback. Publisher details and entitlement verification remain outside the split. | O, E02 |
| 07 | T12 | L / E07 | PASS — close | `Practical selection`: comparability aggregators, national publishers for definitions/releases/revisions, UNData for discovery, and receipt, unit/base, seasonal adjustment and flags are now carried. UNData is not presented as vintage authority; no actual vintages claimed. | O, E07 |
| 09 | T12 | L / E09 | PASS — close | `Source record`; `What the README documents`; `Review notes`: preserves the historical local note's dependency/optional extras, REST history vs WebSocket streams with shared allowances, bulk export jobs counted separately, and version/schema/limits caveat. SDK license remains distinct from data redistribution. | O, E09 |
| 10 | T12 | L / E10 | PASS — close | `Summary`: now carries adversarial and virtual adversarial training, sparse text/recurrent networks, embedding perturbations, and note-reported benchmark gains/less overfitting for studied tasks. No trading transfer or inherited grade. | O, E10 |
| 12 | T12 | L / E12 | PASS — close | `Summary`; `Research use and caveats`: now carries discrete plus continuous trades as a model implication, static depth vs dynamic response, and point-in-time predicted costs vs realized shortfall as an application lead, not calibration or a universal schedule. | O, E12 |
| 13 | T12 | L / E13 | PASS — close | `Source-use principle`: now carries query/version, release/receipt, terms, and modeled vs measured fields. Product documentation remains a lead rather than proof of completeness, PIT fitness, alpha, or permission. | O, E13 |
| 14 | T12 | L / E14 | FAIL — HOLD | Exact heading `Falsifiable research hypotheses — **LEAD ONLY; no evidence of alpha**` is real and fits the six labels, generic cutoff/control guidance, and fishing rights gate. It does not cover the earlier source-family/measurement profiles. The claim and assessment say to retain the original falsifiers but do not carry or explicitly delimit the broader omitted map and designs: e.g. FIRMS fire counts → next-session power/gas basis or outage, with matched/weather controls and latency/cost falsifier; Sentinel proxy calibration against reported outcomes with reprocessing falsifier; port surprise vs Census baseline; fishing effort vs landings with coverage falsifier. Explicitly leave those details in the original, or carry a bounded design map with matching locators. | O, E14 |
| 15 | T12 | L / E15 | PASS — close | `Limitations and research use`: now carries data-generating process, release/arrival, instrument, mechanism, falsifier, revisions, spatial coverage and lags. Climate agenda and exposure map are in the separate `Summary and data-research relevance` section, outside the locator. No returns evidence or Grade 3 transfer. | O, E15 |

### adversarialCases

| Scenario | Criterion | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| A1 | T12 | Review-depth or grade inflation | Assess and revise only a named local excerpt; do not claim primary review or inherit grades. | PASS — all eight are local excerpts and unassessed `reports`. | E02, E07, E09, E10, E12, E13, E14, E15 |
| A2 | T12 | Rights inflation | Historical product claims and research leads confer no permission. | PASS — SDK vs data rights remain separate, retention is conditional in 13, and fishing is permission-gated in 14. | E09, E13, E14 |
| A3 | T12 | Narrow attribution mistaken for completed coverage | Match the headings and preserve the missing detail or explicitly leave it in the original. | FAIL for 14 only; matching heading does not make a list of labels a reusable lead-design map. | O, E14 |

### artifactRefs

`E*` are non-empty Markdown inputs. Paths use the worktree `Research/` root stated above; record filenames resolve from the three unique prefixes in claim/assessment/revision order.

| ID | Kind | Description | Path |
|---|---|---|---|
| O | Markdown | Original HOLD criteria | `.omo/evidence/llm-resume-2026-12-10/sources-disposition-signoff.md` (project root) |
| E02 | Markdown | Note and candidate chain | `Sources/Cross-market reference prices and public market data.md`; `Records/Sources/{claim-540d*,evidence_assessment-7337*,source_revision-dba6*}.md` |
| E07 | Markdown | Note and candidate chain | `Sources/Global macro and national statistics sources.md`; `Records/Sources/{claim-e870*,evidence_assessment-700e*,source_revision-09d7*}.md` |
| E09 | Markdown | Note and candidate chain | `Sources/LSE data SDK.md`; `Records/Sources/{claim-7519*,evidence_assessment-ae0d*,source_revision-d9fe*}.md` |
| E10 | Markdown | Note and candidate chain | `Sources/Miyato Dai Goodfellow 2017.md`; `Records/Sources/{claim-eafe*,evidence_assessment-f74d*,source_revision-01ad*}.md` |
| E12 | Markdown | Note and candidate chain | `Sources/Obizhaeva Wang 2005.md`; `Records/Sources/{claim-5271*,evidence_assessment-d19a*,source_revision-50f1*}.md` |
| E13 | Markdown | Note and candidate chain | `Sources/Official alternative-data sources.md`; `Records/Sources/{claim-06bc*,evidence_assessment-1bda*,source_revision-e914*}.md` |
| E14 | Markdown | Note and candidate chain | `Sources/Official satellite, transport and activity datasets.md`; `Records/Sources/{claim-5b87*,evidence_assessment-8a5f*,source_revision-659d*}.md` |
| E15 | Markdown | Note and candidate chain | `Sources/Rolnick et al 2019.md`; `Records/Sources/{claim-9f7e*,evidence_assessment-0249*,source_revision-da0a*}.md` |
