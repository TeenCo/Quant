# Task 7 final independent review — CONFIRMED

Both previously failing, retained archives now fail the actual packet CLI with exit **1**: duplicate invalid roots produce `corrupt_packet: roots must contain sorted unique strings`, and duplicate JSON members produce `corrupt_packet: duplicate JSON object member`. The valid archived synthetic packet succeeds with exit **0** and unchanged file SHA-256 `d7eda67ce8a7a10cb9415f4d5fce0e32ab539eb0db5d9eb2006600fd9c640b07`. The full suite passed **58 tests in 5.148 seconds**. Two fresh CLI indexes were byte-identical (`cmp` exit 0; SHA-256 `dba17d21da17784f83b0cdbbc9e1d555ed7593e2f8c59d3a462b9dc9a7ceff6a`).

The requested defect is closed in `Research/Tools/build_llm_research_index.py`: `archived_manifest` passes `unique_members` as `json.loads(..., object_pairs_hook=unique_members)`, and the hook raises `BuildError` on duplicate names at any object depth before the parsed packet's digest is checked. I inspected `Research/Tests/test_llm_packet_builder.py:test_duplicate_json_members_fail_despite_valid_parsed_digest`: it exercises both a top-level `caveats` duplicate and a nested snapshot `access_at_capture` duplicate while preserving the parsed packet's valid digest. Existing graph, rights, and history tests also passed; no further defect was observed in the requested verification scope.

## manualQa

Commands below ran from `C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2`. Criterion: `Research/Plan.md:64` and the normative snapshot/manifest, immutable history, and rights contract in `Research/Data/LLM research library schema.md`.

### surfaceEvidence

| Scenario ID | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Plan:64; schema archived exact revision | Python packet CLI | `python Research/Tools/build_llm_research_index.py --root Research/Tests/fixtures/valid --out .omo/evidence/wave2/task-7-independent-valid --record-id concept-00000000-0000-4000-8000-000000000001 --revision sha256:d908cab9fd6e4faa68fdeb17ba5f9a56a7f8471857752f7b14b44ce8cba296e7` | PASS: exit 0; archived packet file hash unchanged | A1, A4 |
| S2 | Plan:64; schema deterministic index | Python builder CLI and byte comparator | `python Research/Tools/build_llm_research_index.py --root Research --out .omo/evidence/wave2/task-7-independent-final-a`; `python Research/Tools/build_llm_research_index.py --root Research --out .omo/evidence/wave2/task-7-independent-final-b`; `cmp .omo/evidence/wave2/task-7-independent-final-a/index.json .omo/evidence/wave2/task-7-independent-final-b/index.json` | PASS: exits 0/0/0; both file hashes `dba17d21da17784f83b0cdbbc9e1d555ed7593e2f8c59d3a462b9dc9a7ceff6a` | A1, A5, A6 |
| S3 | Plan:64; archive, current rights and history | Python unittest CLI | `python -m unittest discover -s Research/Tests -p 'test_*.py' -v` | PASS: exit 0; 58 tests, 5.148 s, including restricted/unknown rights, stale historical approval, and nested/top-level duplicate-member regression | A1 |

### adversarialCases

| Scenario ID | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| D1 | Schema exact roots and unique lists | Retained digest-consistent duplicate invalid roots | Reject archived packet | PASS: CLI exit 1, `{"error": "corrupt_packet: roots must contain sorted unique strings"}` | A1, A2 |
| D2 | Schema unambiguous archive JSON | Retained correct parsed digest with duplicate `caveats` JSON name | Reject archived packet before last-wins interpretation | PASS: CLI exit 1, `{"error": "corrupt_packet: duplicate JSON object member"}` | A1, A3 |
| D3 | Schema JSON object integrity at every depth | Duplicate top-level and nested snapshot object keys | Reject both independently even when last-wins digest matches | PASS: `test_duplicate_json_members_fail_despite_valid_parsed_digest` observed `ok` in 58-test run | A1 |
| D4 | Schema rights and approval freshness | Restricted/unknown current rights after archive capture; changed source after archived approval | Block old permitted snapshot and mark rebuilt historical view stale | PASS: `test_current_rights_block_permissive_historical_snapshots` and `test_historical_chain_resolves_exact_snapshots_but_remains_stale` observed `ok` | A1 |
| D5 | Schema graph integrity | Digest-consistent inconsistent roots, references, snapshots or statuses | Reject malformed archive | PASS: `test_digest_consistent_malformed_manifests_are_rejected` and `test_archive_reference_status_matches_captured_graph` observed `ok` | A1 |

### artifactRefs

| ID | Kind | Description | Path relative to worktree |
|---|---|---|---|
| A1 | QA-generated JSON | Independently observed command/results transcript | `.omo/evidence/wave2/task-7-independent-final-a/qa-final-transcript.json` |
| A2 | Preserved QA JSON | Duplicate-roots archive used for direct CLI rejection | `.omo/evidence/wave2/task-7-independent-malformed/packets/d28f98dee5ef2cd7ea84032550b9717d8c940a1b51233c4c826c57f845e0e669.json` |
| A3 | Preserved QA JSON | Duplicate-member archive used for direct CLI rejection | `.omo/evidence/wave2/task-7-independent-json-duplicate/packets/c39024d55cae7faae596d015d132c40303c3668a556ccdcd1dec4b008d782a54.json` |
| A4 | Generated JSON | Valid archived concept packet | `.omo/evidence/wave2/task-7-independent-valid/packets/e3f1bac2065f3db7ac495eb46b30161be575f5a08c6c6efeb3d43e4c2191c917.json` |
| A5 | Generated JSON | First fresh index | `.omo/evidence/wave2/task-7-independent-final-a/index.json` |
| A6 | Generated JSON | Second fresh index | `.omo/evidence/wave2/task-7-independent-final-b/index.json` |

Limitations: The current authored `Research` vault produces an empty index, so byte determinism there does not establish nonempty production retrieval. Rights and historical approval scenarios ran in passing temporary unittest fixtures, whose individual packet files are not retained. This verdict confirms the requested defects and listed exercised behaviors, not the truth of any research claim or external rights grant. No code, CSV, plan, or prior review was edited.
