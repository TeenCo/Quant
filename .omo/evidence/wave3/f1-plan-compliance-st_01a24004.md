# F1 plan compliance — independent worker result

**Verdict: REJECT.** Worker `st_01a24004` returned an independent audit in its terminal message and did not save a report. This receipt records that verdict. This is not the result of the separately tracked repair worker `st_01a24009`.

| Criterion | Finding | Evidence |
|---|---|---|
| Task 10 / IS-3, IS-6 | Earlier synthetic QA accepted a nonsignificant result (`p=0.42`, prespecified `α=0.05`) as supportive after relabeling and repinning. The original workflow link `Markets/Market data` is unresolved. | Ledger 179–180; candidate `Research/Research/Research workflow.md:45`. |
| Task 11 | Earlier synthetic QA produced an exact-revision packet from date-only availability. Its unknown-rights control passed, but did not exercise timestamp precision. Engineering migration and inventory are incomplete. | Ledger 179, 181; candidate `task-11-packet-exclusion-st_01a23e64-manual-qa.md:64–74`. |
| Task 12 / IS-2 | Earlier synthetic QA passed strict validation and exported a source explicitly marked beyond permission when it was labeled `shareable`. Stale-revision and unassessed-grade controls passed. Source migration and coverage remain incomplete. | Ledger 179, 182; candidate `st_01a23e66-manual-qa.md:48–57`. |
| Task 13 / IS-6 | Options and Fixed Income lack all nine allocated records; 15 authored market records are not registered. An independent diff detected a caveat loss accepted by the strict CLI. The ambiguous-link result came from a local audit, not the CLI or Obsidian. | Ledger 183; candidate `task13-qa-st_01a23e67/task-13-manual-qa.md:47–63`. |
| Task 17 / F3 | The retained strict validation report is `valid: false` with 38 missing inventory rows. Obsidian index navigation, a migrated link, Properties inspection, and screenshots remain unrun. | Candidate `.omo/evidence/wave3/final-cli.fXFph9Gj/library-validation.json:1291–1516`; F3 ledger 194 and 196. |

Tasks 1–9 are checked in the main plan. Tasks 10–13 stopped at expired checkpoints, with some confirmed subsets; the expiry is not evidence of four failed executions. Tasks 14–17 were dependency-blocked and did not start. Canonical publication Tasks 18–21 are unmet under direct no-commit mode. The copies inside the HTML comment are inert.

The worker independently compared two retained index hashes, but did not run a fresh rebuild, CLI suite, or desktop QA. The earlier 63-test receipt and F3 stage, protected hashes, and sampled packet checks are prior evidence. The worker observed candidate HEAD `54c665de`, an empty staged diff, 105 tracked changes and 236 untracked `Research` paths. It reported no product, Git, network, or raw LSE operations and no temporary artifacts to clean up.

Parent cross-check: the retained `final-cli.fXFph9Gj` report contains exactly 38 `missing inventory row` diagnostics and `"valid": false`. Both retained `build-a/index.json` and `build-b/index.json` hash to `2f438a1b5804972f82c76985327a09a42980e268a191af4654cd62c826ee79e6`. This verifies saved index equality, not a fresh full-library build, packet manifest comparison, or final unit-suite pass.
