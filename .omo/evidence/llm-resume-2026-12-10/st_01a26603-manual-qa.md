# December 11 independent verification — st_01a26603

Read-only against `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`. JS eval/status was unavailable to this child; artifacts are in the caller's evidence directory. No staging, product writes, provider or raw-data access.

## manualQa

### surfaceEvidence

| Scenario | Criterion | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| W | Task 13 S/R/C | Live typed Markdown + computed revisions | `python -B -X utf8 .omo/evidence/llm-resume-2026-12-10/st_01a26603-counts.py` | PASS: 11 affected records match declared and receipt revisions; ten contain substantive repairs, one is a pin-only dependent | A |
| P | Six exact updated pins | Live repository Markdown | Same command as W | PASS for six distinct target/revision values; seven occurrences, all exact. A claim of exactly six occurrences would fail. | A |
| F | Task 9 four residual candidates | Live Foundation Markdown | Same command as W | PASS: four unsupported generalizations replaced with checks or conditional cautions | A |
| S | Receipt scope | Local JSON | Same command as W; parses both strict JSON receipts | PASS: workspace requested paths empty, 266 returned; Task 9 eight requested Foundation roots, 58 returned; both global safety scope, valid and no diagnostics | B, C |

### adversarialCases

| Scenario | Criterion | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| W1 | Task 13 S | Survivor-only historical population | Require expired/discontinued commodity contracts, closed/merged funds and historical FX dealer/feed eligibility, with missingness or stop rules | PASS on live typed fields | A |
| W2 | Task 13 R | Scope creep in FX rights | Require per-input acquisition/use/retention/redistribution checks | PASS on live method | A |
| W3 | Task 13 C | Confounded attribution | Control simultaneous releases; exclude directional VIX inference; require stress, tails and equity-beta attribution in a strategy extension | PASS on live typed fields | A |
| P1 | Exact revision integrity | Stale or duplicate inbound pins | Check every occurrence targeting edited records against a live recomputation and the receipt; count unique values separately | PASS: zero stale matches; repeated VIX concept pin is current in both consumers | A |
| F1 | Task 9 | Conditional risk misread as empirical prevalence | The four specific lines prescribe checks or state conditional mechanisms without a frequency or dominance claim | PASS | A |

### artifactRefs

| id | kind | description | path |
|---|---|---|---|
| A | Manual observation receipt | Live values and field observations below, from successful parsed CLI probe | `.omo/evidence/llm-resume-2026-12-10/st_01a26603-manual-qa.md` |
| B | JSON | Workspace strict receipt, previously generated | `.omo/evidence/llm-resume-2026-12-10/workspace-caveats-strict.json` |
| C | JSON | Filtered Foundation strict receipt, previously generated | `.omo/evidence/llm-resume-2026-12-10/task9-integrated-strict.json` |

### Live observations

Paths are under `Research/Records/Markets` and IDs are shortened below. Compared directly with the gaps in `st_01a26238-manual-qa.md`:

- Commodities `57c91a5f:24`: control simultaneous releases, retain eligible expired/discontinued contracts and log missing history. `4ad8ba59:30`: account for those contracts and report missing history before interpretation.
- ETFs `4e970319:24` and `49f54ea7:24`: reconstruct point-in-time eligibility including closures and mergers; the former rejects today's survivors and the latter distinguishes fund exits from underlying-market closures. `35876689:30` and `deae0d05:30`: do not interpret the test if fund closures and mergers are missing from the eligibility audit.
- Forex `625c8e81:24`: freeze historically eligible dealers/feeds, report discontinued coverage, failed access and missing quotes, and check acquisition/use/retention/redistribution separately for each dealer quote and rate feed. `8686dbcf:30`: stop if historical eligibility or discontinued coverage cannot be audited; report access failures and missing quotes.
- Options `d54b1af5:19`: VIX is not an S&P 500 directional forecast. `a109fe38:24`: explicit stress scenarios and tail-risk summaries; check equity beta before attribution to variance exposure. `f054b03c` is the eleventh affected record, carrying two updated pins rather than a new prose caveat.

Each hash below was checked against the live target recomputation and strict receipt. The probe also matched the declared revision to its recomputation and receipt for all 11 records.

| Consumer ID(s) | Target ID | SHA-256 |
|---|---|---|
| `4ad8ba59` | `57c91a5f` | `060f4c190c903d537b5b602366487068f4803d104420f1dd4099a64bfc7b725a` |
| `35876689` | `4e970319` | `58c225ca005198df23053787b32e2ea0a970d4313c65f03ca2941b606a472369` |
| `deae0d05` | `49f54ea7` | `829285e609a4fdc6d6ca3b707404cefa1945863f031323f7aeb220eabd51ba51` |
| `8686dbcf` | `625c8e81` | `2292352bdcb40e0a06b2182affe70961ce0b7d4247adfc4d07baa6e02841decc` |
| `f054b03c`, `a109fe38` | `d54b1af5` | `c8cb59e9964e3d83dbc21adf937e68302d151854bcf1d5ca0229c5cab41a1916` |
| `f054b03c` | `a109fe38` | `a642454ef0e81ffe9e76e636963322278c55089c3349547c0f8ddffc3800c6e7` |

Compared live Foundation lines against the four residual candidates named by `task9-claims-repair.md`:

- `Mathematics/Statistics.md:3`: check the sample for dependence, heteroskedasticity, selection and structural change rather than assuming them.
- `Mathematics/Calculus and optimization.md:40`: compare sensitivity to input estimation error with sensitivity to solver tolerance.
- `Econometrics/Causal inference.md:22`: if traders anticipate a public announcement, prices can respond before it.
- `Machine Learning/Reinforcement learning.md:30`: if transitions come from historical data or a simulator, check whether they respond realistically to the agent; fixed replay violates independence if the action affects liquidity or price.

The first probe incorrectly assumed six occurrences and exact draft prose; it stopped on those assumptions. The final count-aware probe used live fields and completed. Strict validation itself was not rerun: the receipts establish recorded scope and results; this run independently checked live content and revisions.
