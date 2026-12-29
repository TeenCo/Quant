# Independent packet recovery QA — st_01a2622a

**PASS for the focused CLI criteria in [eligibility-baseline.md](eligibility-baseline.md).** No remaining product failure reproduced in the requested scenarios. A denied replay writes no new packet; it does not erase previous files on disk. The historical approval replay emits a new labeled packet and leaves the original capture untouched.

## manualQa

### surfaceEvidence

All product commands ran from `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`, HEAD `54c665de834d17ef08a2bfafd5c1e65f18d7a154`. Each named key's `argv` is the exact invocation; brace notation enumerates keys. Drivers were `python -B .omo/evidence/llm-resume-2026-12-10/st_01a2622a-retry/run.py` and `python -B .omo/evidence/llm-resume-2026-12-10/st_01a2622a-retry/old.py`.

| Scenario | Criterion | Surface | Exact invocation locator | Verdict and observed result | artifactRefs |
|---|---|---|---|---|---|
| H1-archive-only | H1 stale archive labeling | Packet/index CLI | A1 `H1-{archive-seed,empty-live-index,archive-only}.argv` | PASS: exits 0/0/0; empty live index has zero snapshots. Replay writes a distinct 13-snapshot packet with 29 `stale_view` caveats, including the approval's `historical-only snapshot; current validated_edge use blocked`. Fresh seed had zero stale caveats. | A1 |
| H2-timestamp | H2 positive control | Validator and packet/index CLI | A2 `H2-timestamp-{validate,root,index,dep,approval-validate,approval-packet}.argv` | PASS: all exit 0; dataset captured and approved closure has 13 snapshots. | A2 |
| H2-date-only | H2 capture and promotion | Validator and packet/index CLI | A2 `H2-date-only-{validate,root,index,dep,approval-validate,approval-packet}.argv` | PASS: standalone validator exits 0; exact dataset and approval packet exit 1 `excluded_availability_precision`, no output. Index and variable packet exit 0, omit dataset and set `derived_from` to `excluded`. Approval validator exits 1 on `reviewed_revisions` and `research_stage`. | A2 |
| H2-legacy | H2 missing clock proof | Validator and packet CLI | A2 `H2-legacy-{validate,root}.argv` | PASS: local validation exits 0, exact capture exits 1 `excluded_availability_precision`, zero files. | A2 |
| H2-archive | H2 archive precision | Packet CLI | A2 `H2-precise-to-date-{seed,old}.argv`; A4 `results.H2-{date-to-precise,legacy-to-precise}.argv` | PASS: precise seed exit 0; after current downgrade, exact old request exit 1. Two byte-verified baseline packets (date-only, missing proof) likewise exit 1 against precise current record. All three denials report `excluded_availability_precision`; existing hashes unchanged. | A2, A4 |
| H3-permitted/restricted | H3 access controls | Validator and packet/index CLI | A3 `H3-{permitted,restricted}-{validate,root,explore,strict,index}.argv` | PASS: permitted cases all exit 0 with source revision included. Restricted root/strict exit 1 `excluded_access` with no packet; exploratory/index exit 0, exclude both references and omit the source revision. | A3 |
| H3-local-veto/conflict/legacy | H3 explicit veto and missing permission | Validator and packet/index CLI | A3 `H3-{local-veto,conflict,legacy}-{validate,root,explore,strict,index}.argv` | PASS: local veto and missing state parse (exit 0); shareable contradiction validator exits 1 on `export_content`. Root and strict exit 1 (`excluded_forbidden_copy` for explicit veto, `excluded_export_content` for missing state), zero files. Exploratory/index exit 0, omit source revision and exclude both `cites` and `based_on`; no synthetic copy marker in any export. | A3 |
| H3-archive | H3 current veto over old revision | Packet CLI | A3 `H3-permitted-to-veto-{seed,old}.argv`; A4 `results.H3-legacy-to-veto.argv` | PASS: permitted seed exit 0; same-ID local veto denies its exact older revision and the byte-verified legacy baseline packet. Both exit 1 `excluded_forbidden_copy` with unchanged file hashes. | A3, A4 |

### adversarialCases

| Scenario | Criterion | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| H1-archive-only | H1 | Stale approval fallback | Historical display explicitly distinguished from current eligibility. | PASS | A1 |
| H2-date-only/legacy | H2 | Insufficient or missing clock proof | Do not capture imprecise dataset or promote date-only chain. | PASS | A2 |
| H2-archive | H2 | Archive precision bypass | Enforce current downgrade and reject captured imprecision even after live correction. | PASS | A2, A4 |
| H3-local-veto/conflict/legacy | H3 | Copy veto overrides access; missing proof | Deny root and strict capture; exploratory/index omit the revision without aborting. | PASS | A3 |
| H3-archive | H3 | Current veto bypass via older archive | Deny exact retrieval for both older permitted and older unclassified packets. | PASS | A3, A4 |

### artifactRefs

| ID | Kind | Description | Path |
|---|---|---|---|
| A1 | JSON | H1 argv, exits, manifests, hashes | [h1-cli.json](st_01a2622a-retry/h1-cli.json) |
| A2 | JSON | H2 argv, reports, manifests, hashes | [h2-cli.json](st_01a2622a-retry/h2-cli.json) |
| A3 | JSON | H3 argv, reports, manifests, hashes and marker scans | [h3-cli.json](st_01a2622a-retry/h3-cli.json) |
| A4 | JSON | Three baseline archive replays, including cleanup | [old-cli.json](st_01a2622a-retry/old-cli.json) |
| C1 | JSON | Full run cleanup and worktree probe | [cleanup.json](st_01a2622a-retry/cleanup.json) |
| C2 | JSON | OS-temp duplicate run cleanup probe | [cleanup.json](st_01a2622a-short/cleanup.json) |

Cleanup: main scratch removed (173 files before removal); replay scratch removed. Main worktree probe matched before/after (HEAD, Git index hash, staged paths, status fingerprint and scoped file hashes); staged paths were empty. No baseline overwrite, product edits, staging, raw-source reads, or provider access. The given 49/15 suite passes were not rerun; this was focused CLI QA.
