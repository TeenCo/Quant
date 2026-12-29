# manualQa — st_01a26613

Caller evidence directory used: no JS eval tool or `.omo/evidence/ulw` tree was available. Invocation Q (caller root): `python -B -X utf8 .omo/evidence/llm-resume-2026-12-10/st_01a26613-audit.py`. Product CLIs run from `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`; Q contains all argument vectors, using auto-cleaned OS temp output.

## surfaceEvidence

| Scenario | Criterion | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| Q1 | F1, IS-1/6/8 | Validator CLI | Q: `Research/Tools/validate_llm_research_library.py --root Research --strict --report <temp>/strict.json` | PASS: exit 0, 266 records, zero diagnostics, entire parsed report equals S | Q,S,O |
| Q2 | T15, IS-5/7/10 | Builder CLI and artifacts | Q: `Research/Tools/build_llm_research_index.py --root Research --out <temp>`; repeat with `--record-id hypothesis-f054b03c-5f70-45ac-b4b7-527c7d835dbc` | PASS for byte equality, live content, exact pins, caveats and exclusions; not the distinct mixed-evidence criterion | Q,S,I,P,O |
| Q3 | F1/F4; T10–16 | Parsed CSV and read-only Git CLI | Q: CSV via `csv.DictReader`; `git diff --cached --name-only`; `git rev-parse HEAD refs/heads/main` | PASS for disposition and no-stage reconciliation, not for semantic migration or publication | Q,O |
| Q4 | F3/F3a; IS-6 | Native Obsidian desktop | No safe launch invocation available | FAIL (prerequisite): verified staged-only isolated desktop and working independent input stop path missing; no product verdict | D |
| Q5 | IS-11 | Staged candidate and live remote | No invocation authorized | FAIL (plan gate, not a product defect): separate authorization and exact staged wave candidates required | O,V |

## adversarialCases

| Scenario | Criterion | Class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| Q2a | IS-7 | Stale exact revision | Request H with `--revision sha256:` plus 64 zeroes fails explicitly | PASS: exit 1 `stale_revision` | Q,O |
| Q2b | IS-5 | Unknown exact ID | `--record-id hypothesis-00000000-0000-4000-8000-000000000001` fails explicitly | PASS: exit 1 `missing_record` | Q,O |
| Q2c | IS-4/10 | Ineligible live dependencies | All omitted settled pins explained; resolved refs pin included snapshots only | PASS: 25 omissions; two access, four precision, 19 export eligibility; 38 excluded edges | S,I,O |
| Q4a | F3/F3a | Protected/live vault exposure | Isolated launch plus before/after hashes and stage allowlist | FAIL (prerequisite): same isolated desktop blocker as Q4 | D |
| Q5a | IS-11 | Out-of-allowlist candidate or remote divergence | Reject publication | FAIL (prerequisite): direct no-staging mode does not authorize either proof | V |

## artifactRefs

| ID | Kind | Description | Path |
|---|---|---|---|
| Q | Python | Executed read-only probe | [st_01a26613-audit.py](st_01a26613-audit.py) |
| S | JSON | Settled strict reference | [dec11-capture-strict.json](dec11-capture-strict.json) |
| I | JSON | Byte-verified index evidence | [dec11-build-a/index.json](dec11-build-a/index.json) |
| P | JSON | Byte-verified packet evidence | [Dec 11 packet](dec11-packet-a/packets/9822e49c3ed2f1decadcbad5a37c7dc46de00626ae7f0f46236655d58a3a8ece.json) |
| O | CLI receipt | Live run observations below | `st_01a26613-manual-qa.md#live-receipts` |
| D | Transcript and report | Native preflight only; no launch or screenshots | [transcript](obsidian-preflight-transcript.txt), [preflight](obsidian-preflight.md) |
| V | Markdown | Gate verdict and full IS map | [dec11-final-gate-audit.md](dec11-final-gate-audit.md) |

## Live receipts

Driver `Failures: []`. Native validator and both builds exited 0. Index file SHA-256 `d0bbdfbdf1af97196461c0107315d68d364833762d24f30695059a22a87ce874`, payload ID `sha256:346b05dff6666c70f49a81583c5361bea458f0cec6e3956430bd6679f0725693`, 241 snapshots and 690 caveats. Packet file SHA-256 `33b10c773827bf411193bf0fec33b1f221d93546d997b28c3f4924ad0720045f`, three snapshots, three resolved edges, four caveats and no exclusions. Both canonical files equal fresh and A/B artifact bytes. Every snapshot path, live text, self digest and strict pin matched. Packet pins:

- `concept-d54b1af5-eefe-4695-8fee-cae16cd82816@sha256:c8cb59e9964e3d83dbc21adf937e68302d151854bcf1d5ca0229c5cab41a1916`
- `hypothesis-f054b03c-5f70-45ac-b4b7-527c7d835dbc@sha256:89998122962e1cc3d0711479ab63782e465619d9906cfaa28cfa31c735086ee2`
- `method-a109fe38-ccf8-45b7-ab60-1a774f08747f@sha256:a642454ef0e81ffe9e76e636963322278c55089c3349547c0f8ddffc3800c6e7`

CSV 420 = 364 migrated + 53 pending + 3 blocked. Cached name stream empty, HEAD and local main both `54c665de834d17ef08a2bfafd5c1e65f18d7a154`. Prior synthetic fixture receipts support the criterion map but are not claimed as fresh runs here. No staging, remote, desktop, provider or raw-data actions.
