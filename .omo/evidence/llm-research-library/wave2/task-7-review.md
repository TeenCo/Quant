# Task 7 independent manual QA — NEEDS-FIX

**Finding (confirmed): archived manifest validation is incomplete.** The schema's "Paths, collisions, snapshots, and stale state" contract requires every `roots` item to be an exact revision reference and all lists to be duplicate-free. `Research/Tools/build_llm_research_index.py:58-66` checks the six top-level keys, canonical digest, filename, and each snapshot, but never checks the types, uniqueness, or content of `roots`, `references`, `caveats`, or `exclusions`. A digest-consistent malformed archive with `"roots":["secret","secret"]` was accepted by the actual CLI (exit **0**), rather than reported as `corrupt_packet`. This is a manifest-integrity defect, not demonstrated disclosure of restricted records. Add complete normative manifest validation on archive load and a regression scenario that gives a malformed archive its *correct* digest and filename; the existing corruption test only modifies bytes without updating the digest.

Reproduction from `C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave2`: place artifact **A5** in `.omo/evidence/wave2/task-7-independent-malformed/packets/` under its existing digest filename, then run:

```text
python Research/Tools/build_llm_research_index.py --root Research/Tests/fixtures/valid --out .omo/evidence/wave2/task-7-independent-malformed --record-id concept-00000000-0000-4000-8000-000000000001
```

Observed stdout was empty and `malformed_archive_cli_exit=0`. The archive's packet ID and filename equal SHA-256 of canonical JSON omitting only `packet_id` (`d28f98dee5ef2cd7ea84032550b9717d8c940a1b51233c4c826c57f845e0e669`); the separate file-byte SHA-256 is `12648c7a1fc15ec4da29f035884f2afc6abcdaad196bc975d80466dc734f3617`. The generated valid concept packet does not repair or validate the accepted bad archive.

## manualQa

All invocations below use the Python CLI or unittest terminal surface, from the worktree root. `Research/Plan.md:64` is the validation/index/packet checklist criterion; schema section references are to `Research/Data/LLM research library schema.md`.

### surfaceEvidence

| Scenario ID | Criterion reference | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Plan:64; schema "Paths, collisions, snapshots, and stale state" | Python unittest CLI | `python -m unittest discover -s Research/Tests -p 'test_*.py' -v` | PASS: exit 0, 55 tests in 7.088 s, including 12 packet-builder tests | A1 |
| S2 | Plan:64; deterministic manifest | Python builder CLI and byte comparison | `python Research/Tools/build_llm_research_index.py --root Research --out .omo/evidence/wave2/task-7-independent-a`; `python Research/Tools/build_llm_research_index.py --root Research --out .omo/evidence/wave2/task-7-independent-b`; `cmp .omo/evidence/wave2/task-7-independent-a/index.json .omo/evidence/wave2/task-7-independent-b/index.json` | PASS: 0/0/0; both byte SHA-256 `dba17d21da17784f83b0cdbbc9e1d555ed7593e2f8c59d3a462b9dc9a7ceff6a` | A1, A2, A3 |
| S3 | Plan:64; schema "Revision calculation" and "Paths, collisions, snapshots, and stale state" | Python builder CLI | `python Research/Tools/build_llm_research_index.py --root Research/Tests/fixtures/valid --record-id concept-00000000-0000-4000-8000-000000000001 --out .omo/evidence/wave2/task-7-independent-valid` | PASS: exit 0; one complete snapshot, relative path `concept.md`, exact root revision `sha256:d908cab9fd6e4faa68fdeb17ba5f9a56a7f8471857752f7b14b44ce8cba296e7`, limitation retained | A1, A4 |
| S4 | Plan:64; schema exact historical resolution | Python builder CLI | `python Research/Tools/build_llm_research_index.py --root Research/Tests/fixtures/valid --record-id concept-00000000-0000-4000-8000-000000000001 --revision sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa --out .omo/evidence/wave2/task-7-independent-valid` | PASS: exit 1; JSON error `stale_revision: concept-00000000-0000-4000-8000-000000000001@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | A1, A4 |
| S5 | Plan:64; schema forbidden rights | unittest's real subprocess CLI with temporary restricted authored fixture | `python -m unittest discover -s Research/Tests -p 'test_*.py' -v` (`test_cli_emits_packet_and_rejects_stale_and_restricted_roots`) | PASS: test invokes CLI against `access: "restricted"` and asserts exit 1 plus JSON `excluded_access`; test observed `ok` | A1 |
| S6 | Plan:64; schema evidence relation directions and exact pins | unittest's filesystem packet builder and temporary thirteen-type fixture | `python -m unittest discover -s Research/Tests -p 'test_*.py' -v` (`test_contrary_assessments_and_exact_dependencies_are_expanded`) | PASS: support, refutation, `based_on`, locator and resolved exact refs asserted; test observed `ok` | A1 |
| S7 | Plan:64; schema immutable historical snapshots and freshness | unittest's filesystem packet builder and temporary approval chain | `python -m unittest discover -s Research/Tests -p 'test_*.py' -v` (`test_historical_chain_resolves_exact_snapshots_but_remains_stale`) | PASS: original packet bytes unchanged, newly built historical view includes `stale_view`; test observed `ok` | A1 |

### adversarialCases

| Scenario ID | Criterion reference | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| D1 | Schema archived manifest six-key contract and duplicate-free lists | Digest-consistent malformed archive | Reject archive with duplicate non-reference roots as `corrupt_packet` | **FAIL**: actual CLI exit 0; see exact reproduction above | A1, A5 |
| D2 | Schema path escapes | Digest-consistent archived snapshot path `../secret.md` | Reject before snapshot resolution | PASS: CLI exit 1, `{"error": "corrupt_snapshot: invalid shape or relative path"}` | A1, A6 |
| D3 | Schema no silent revision substitution | Old revision absent from archive | Reject requested old digest, do not emit packet for it | PASS: `stale_revision` and exit 1 | A1, A4 |
| D4 | Schema restricted/unknown rights; excluded raw dirs | Restricted/unknown authored records and forbidden raw directory sentinel | Omit forbidden snapshots; reject restricted root and archival reuse after current restriction | PASS: three corresponding tests observed `ok`, with subprocess restricted-root assertion | A1 |
| D5 | Schema approval freshness | Changed source revision after archived approval | Preserve old immutable packet, label newly built view stale | PASS: historical-chain test observed `ok` | A1 |
| D6 | Schema archive corruption | Existing packet modified without digest update | Reject malformed packet | PASS: `test_corrupted_archive_is_rejected_before_resolution` observed `ok` | A1 |

### artifactRefs

| ID | Kind | Description | Path (relative to wave-2 worktree) |
|---|---|---|---|
| A1 | QA-generated JSON transcript | Independently observed terminal invocations, exit statuses, outputs and test case names | `.omo/evidence/wave2/task-7-independent-a/qa-transcript.json` |
| A2 | Generated JSON index | First CLI-built empty authored-record index | `.omo/evidence/wave2/task-7-independent-a/index.json` |
| A3 | Generated JSON index | Second independent CLI-built byte-identical index | `.omo/evidence/wave2/task-7-independent-b/index.json` |
| A4 | Generated JSON packet | Direct CLI synthetic concept snapshot with limitations and exact revision | `.omo/evidence/wave2/task-7-independent-valid/packets/e3f1bac2065f3db7ac495eb46b30161be575f5a08c6c6efeb3d43e4c2191c917.json` |
| A5 | QA-generated adversarial JSON | Correct-digest archive with duplicate malformed roots, accepted by CLI | `.omo/evidence/wave2/task-7-independent-malformed/packets/d28f98dee5ef2cd7ea84032550b9717d8c940a1b51233c4c826c57f845e0e669.json` |
| A6 | QA-generated adversarial JSON | Correct-digest archive with unsafe relative path, rejected by CLI | `.omo/evidence/wave2/task-7-independent-escape-clean/packets/33d6800aa175d6559a009a38e0f6fe06bda1d5986184e99087a07c66bddf5bfb.json` |

Limits: The live `Research` index has no authored snapshots; it does not exercise nonempty real-vault retrieval. Restricted-root, rights closure, contrary assessments, and historical approval were executed in the repository's real unittest scenarios with temporary fixture roots; their temporary packet files are not retained, and the test's `ok` outcome is the available evidence for those assertions. I did not author extra Markdown fixtures outside the allowed write paths. The malformed-archive failure is separately reproduced with retained JSON and an actual CLI run. `git diff --check` exited 0; other worktree modifications existed and were not changed by this review.
