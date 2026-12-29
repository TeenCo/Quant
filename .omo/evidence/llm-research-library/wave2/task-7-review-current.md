# Task 7 independent re-review — NEEDS-FIX

The prior defect is **fixed**: the preserved digest-consistent archive with `"roots":["secret","secret"]` now fails the real CLI with exit 1 and `{"error": "corrupt_packet: roots must contain sorted unique strings"}`. The full suite passed **57 tests in 8.088 seconds**. A previously generated valid historical packet still passes archive verification and retains its byte SHA-256 `d7eda67ce8a7a10cb9415f4d5fce0e32ab539eb0db5d9eb2006600fd9c640b07`.

**New confirmed JSON-integrity gap:** `Research/Tools/build_llm_research_index.py:54-61` calls ordinary `json.loads`, which silently resolves duplicate object member names to the last value. It then checks keys and hashes only that decoded projection. A retained archive under `task-7-independent-json-duplicate/packets/c39024d55cae7faae596d015d132c40303c3668a556ccdcd1dec4b008d782a54.json` has two `caveats` members, first `["PRIVATE-SENTINEL: should not survive archive validation"]` and then `[]`. Its filename and packet ID are the correct canonical digest for the parsed last-wins six-key payload. The real packet CLI exited **0**, treating the ambiguous, extra-content archive as valid. This does not show that the builder disclosed private data; the sentinel was deliberately inserted into a QA artifact. It does show that archive verification does not establish one unambiguous JSON manifest, and differently decoding consumers can see content not covered by the checked manifest. Reject repeated object keys at every JSON object level before validating the decoded manifest; add a correctly digested regression fixture.

Exact reproduction from `C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2` with the retained JSON archive in that directory:

```text
python Research/Tools/build_llm_research_index.py --root Research/Tests/fixtures/valid --out .omo/evidence/wave2/task-7-independent-json-duplicate --record-id concept-00000000-0000-4000-8000-000000000001
# observed: duplicate_json_archive_exit=0; no stdout
```

## manualQa

Criterion: `Research/Plan.md:64`, and the exact manifest, immutable archive, rights, and revision rules in `Research/Data/LLM research library schema.md`, "Paths, collisions, snapshots, and stale state". All commands were run from the wave-2 worktree. I read the revised `archived_manifest`, `archives`, and the two new regression tests before the runs.

### surfaceEvidence

| Scenario ID | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Plan:64; archive graph validation | Python unittest CLI | `python -m unittest discover -s Research/Tests -p 'test_*.py' -v` | PASS: exit 0, 57 tests, 8.088 s; both new malformed-manifest/reference-status tests passed | A1 |
| S2 | Schema exact revision and immutable archive | Python packet CLI | `python Research/Tools/build_llm_research_index.py --root Research/Tests/fixtures/valid --out .omo/evidence/wave2/task-7-independent-valid --record-id concept-00000000-0000-4000-8000-000000000001 --revision sha256:d908cab9fd6e4faa68fdeb17ba5f9a56a7f8471857752f7b14b44ce8cba296e7` | PASS: exit 0; existing archived packet byte SHA-256 remains `d7eda67ce8a7a10cb9415f4d5fce0e32ab539eb0db5d9eb2006600fd9c640b07` | A1, A3 |
| S3 | Schema current rights override history | unittest filesystem builder and real restricted-root subprocess | `python -m unittest discover -s Research/Tests -p 'test_*.py' -v` (cases `test_current_rights_block_permissive_historical_snapshots`, `test_cli_emits_packet_and_rejects_stale_and_restricted_roots`) | PASS: both `ok`; tests assert historical restricted/unknown rejection and CLI exit 1 with `excluded_access` | A1 |
| S4 | Schema historical decision freshness | unittest filesystem builder on thirteen-type temporary chain | `python -m unittest discover -s Research/Tests -p 'test_*.py' -v` (`test_historical_chain_resolves_exact_snapshots_but_remains_stale`) | PASS: `ok`; test asserts old bytes unchanged and rebuilt view contains `stale_view` | A1 |

### adversarialCases

| Scenario ID | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| D1 | Schema exact roots and unique lists | Preserved correct-digest duplicate invalid roots | Reject as corrupt | PASS: CLI exit 1, `corrupt_packet: roots must contain sorted unique strings` | A1, A2 |
| D2 | Schema reference/snapshot consistency | Correct-digest absent root, duplicate snapshot, incompatible or invented relation, inconsistent edge/status/caveats | Reject malformed manifest or contradictory captured graph | PASS: new `test_digest_consistent_malformed_manifests_are_rejected` and `test_archive_reference_status_matches_captured_graph` both `ok`; each tests multiple actual filesystem packets | A1 |
| D3 | Schema archived manifest integrity | Duplicate JSON member with hidden first `caveats` value and valid last-wins digest | Reject ambiguous archived JSON instead of accepting unchecked raw content | **FAIL**: actual CLI exit 0, empty stdout | A1, A4 |
| D4 | Schema rights after archive capture | Current record changed from shareable to restricted or unknown | Reject historical snapshot despite previous shareable capture | PASS: both subtests in `test_current_rights_block_permissive_historical_snapshots` passed | A1 |
| D5 | Schema old approvals cannot become fresh | Captured approval followed by edited source revision | Preserve historical content but mark rebuilt view stale | PASS: `test_historical_chain_resolves_exact_snapshots_but_remains_stale` passed | A1 |

### artifactRefs

| ID | Kind | Description | Path relative to wave-2 worktree |
|---|---|---|---|
| A1 | QA-generated JSON transcript | Exact invocations, observed exits and full-suite relevant cases | `.omo/evidence/wave2/task-7-independent-json-duplicate/qa-current-transcript.json` |
| A2 | Preserved QA JSON archive | Prior malformed-root reproduction, now rejected | `.omo/evidence/wave2/task-7-independent-malformed/packets/d28f98dee5ef2cd7ea84032550b9717d8c940a1b51233c4c826c57f845e0e669.json` |
| A3 | CLI-generated valid packet JSON | Historical exact synthetic concept archive | `.omo/evidence/wave2/task-7-independent-valid/packets/e3f1bac2065f3db7ac495eb46b30161be575f5a08c6c6efeb3d43e4c2191c917.json` |
| A4 | QA-generated adversarial JSON archive | Duplicate `caveats` object member; accepted despite discarded sentinel | `.omo/evidence/wave2/task-7-independent-json-duplicate/packets/c39024d55cae7faae596d015d132c40303c3668a556ccdcd1dec4b008d782a54.json` |

Limitations: The rights and historical-chain checks ran through test fixtures whose temporary directories were cleaned up; the observed 57-test terminal output and inspected assertions are retained as an independently recorded summary in A1 rather than individual persistent packets. The duplicate-member result is a separately run CLI scenario with the exact adversarial archive retained. Neither this review nor its QA artifacts modify the original `task-7-review.md`, code, tests, plan, inventory, ledger, or raw data.
