# Task 3 evidence: restricted metadata and revision contract

Date: 2026-10-21. Scope: checkbox 3 only, extending the ontology from checkbox 2. Result: contract complete; future validator and packet-builder execution are not certified.

## DoneClaim

Changed only:

- `Research/Data/LLM research library schema.md`
- `.omo/evidence/wave1/task-3.md`

The schema now specifies the exact closed common/per-type key sets for all thirteen record types, single-block string/scalar-list grammar, schema/status/access enums, UUIDv4 identity retention, explicit unresolved-value reasons, typed exact revision references, cardinalities, finite revision dependency construction, canonical record hashing, NFC/casefold path collisions, immutable packet content snapshots, deterministic packet identity, exact resolution failures and stale approval/view handling. Existing ontology content is retained; two introductory sentences now point to the implemented serialization section rather than a forthcoming extension.

No parser, validator, packet generator, runtime dependency, migration, acquisition, approval authentication, or empirical research validation was implemented or claimed. No commit or staging was performed.

## Inputs inspected

Used `read` on the parent work plan `.omo/plans/llm-research-library.md`, especially checkbox 3 and dependent validator/template/packet tasks; `C:/Users/Dell/desktop/quant/Research/AGENTS.md`; and worktree copies of:

- `Research/Data/LLM research library schema.md`
- `Research/Engineering/Data contracts and lineage.md`
- `Research/Data/Data provenance and point-in-time.md`
- `Research/Research/Point-in-time feature availability contract.md`
- `Research/Plan.md` and `Research/CONTEXT.md` (Windows resolves the existing differently cased context path to the current note).
- `.omo/evidence/wave1/task-2.md` for the existing QA taxonomy and ontology handoff.

There is no `Research/Data/AGENTS.md` in the worktree: the attempted read returned ENOENT. Root vault guidance was available and followed. Historical guidance surfaced by the root read still described no downloads; the current Plan/context explicitly supersede that with partial acquisition checkpoints and open full-acquisition/validation work. No live manifest totals are asserted.

## Manual QA artifact

| Contract check | Actual inspection/result |
|---|---|
| Restricted grammar | Read the resulting contract: strict UTF-8, CRLF-to-LF, exact delimiters/key separator, JSON strings or arrays of strings only; no nested values, YAML aliases/tags/blocks, duplicate keys or implicit coercion. |
| Exact machine fields | Common table has 16 keys, including both curation timestamps; concept adds three. All thirteen types have exact required keys and list/scalar annotations; enum dimensions remain distinct. |
| Reference/self-reference | Full type-prefix UUID plus exact SHA-256 pin; relation tokens split at one pipe. Own-ID references rejected. Dependency nodes are exact revisions, so reverse assertions use a later revision instead of impossible mutually computed hashes. |
| Unknowns | Exact `field|sentinel|reason` list representation; split on first two pipes; reasons tied to present sentinel-valued keys; missing/orphan/duplicate reasons rejected. Unknown rights do not grant packet access. |
| Revision scope | Only the containing frontmatter revision line and its LF are omitted. Body occurrences, target pins, key order, spaces, timestamps and terminal LF remain hashed; no Unicode normalization of content. |
| Snapshot/staleness | Full LF-normalized Markdown content captured with identity, revision, path and access. Packet hash excludes only its own top-level ID. Missing old content fails explicitly; historic resolution never silently updates an approval or validated-edge chain. |
| Collision adversaries | Python NFC/casefold keys agree for `Data/Clock.md` versus `data/clock.md`, and composed versus decomposed `Cafe` plus acute accent paths. Contract requires diagnostic with both paths, not renaming. |
| Future rejection cases | Nested syntax, alias/tag/block syntax, duplicate keys/IDs, invalid hashes, case/Unicode collisions and self/cyclic pins have explicit diagnostic requirements. These are documented requirements, not a validator test pass. |
| Actual Markdown rendering | Rendered actual note text in memory with `Bun.markdown.html`: 6 tables, 77 total table rows; canonical example and expected digest present. Long reference, sentinel, enum and manifest paragraphs were inspected in full in bounded output chunks. |

No Obsidian UI or visual screenshot is claimed. The rendering/metadata inspection and this table are the manual QA artifact, not a command-exit-only acceptance claim. No new automated prose tests were added; none exist for this checkbox. Markdown has no applicable language-server diagnostics.

## Canonical revision calculation

Python standard-library `hashlib.sha256` computed this expected digest over the canonical synthetic concept example, with exactly its frontmatter `revision_id` line omitted:

```text
sha256:d908cab9fd6e4faa68fdeb17ba5f9a56a7f8471857752f7b14b44ce8cba296e7
```

The canonical bytes are precisely the schema's sole `text` fenced example after removing its revision line: opening delimiter included; final `Documentation example only.` has one terminal LF. The example was extracted from actual file content returned by `read`, not reconstructed from command output, then compared byte-for-byte with the initial canonical string.

Reproduction in Python, where `example` is the actual fenced content returned by `read`:

```python
import hashlib
import json

lines = example.replace("\r\n", "\n").splitlines(keepends=True)
closing = lines.index("---\n", 1)
metadata = {}
for line in lines[1:closing]:
    key, value = line.rstrip("\n").split(": ", 1)
    assert key not in metadata
    metadata[key] = json.loads(value)
payload = "".join(
    line for i, line in enumerate(lines)
    if not (0 < i < closing and line.startswith("revision_id: "))
)
assert metadata["revision_id"] == (
    "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()
)
```

Observed final Python output:

```text
PASS: actual canonical example, 19 unique keys, UUIDv4, stored hash d908cab9fd6e4faa68fdeb17ba5f9a56a7f8471857752f7b14b44ce8cba296e7
PASS: CRLF equivalence; terminal LF and body revision_id sensitivity; both path collisions
```

The manual probe initially expected 20 keys by mistake; the actual concept has 16 common plus 3 type keys. Correcting that probe to 19 completed the assertions without changing the example or expected digest. This probe checks the example's actual JSON values/hash and normalization cases, not the complete future parser's acceptance/rejection behavior.

## Git checks and protected paths

Baseline `git status --short` returned exit 0 and showed concurrent modifications to `Research/Plan.md`, `Research/context.md`, untracked `.omo/`, and the ontology schema. These pre-existed this executor's edits and were not reverted. A later all-untracked status identified sibling evidence files `task-1.md`, `task-2.md`, and `.omo/evidence/task-2-gate-review.md`; none were edited here.

The initial `git diff --check` run returned exit 0 with no diagnostics. Because the schema is untracked, it was also checked explicitly with `git diff --no-index --check -- /dev/null <schema-path>`: exit 1 for a new nonempty file, no whitespace errors, only Git's LF-to-CRLF working-copy warning. That warning does not affect the contract's LF-normalized content hash. Protected-path `git diff --name-only -- Research/.obsidian lse_catalog_snapshot lse_daily_series lse_reference_exports` produced no paths. Final scoped checks cover this evidence file too; their exact results are recorded below.

## Adversarial QA classes

- `dirty_worktree`: compared initial and subsequent status; preserved concurrent Plan/context/ontology work and sibling evidence. Protected-path diff is empty. Only the two assigned paths were edited by this executor.
- `stale_state`: compared historical root guidance with current Plan/context; neither saved checkpoints nor current documentation is presented as live acquisition coverage or parser implementation.
- `misleading_success_output`: inspected actual schema text, rendered tables and parsed fenced metadata; recomputed the actual example digest. Recorded the no-index exit 1/warning and corrected the probe's mistaken key count rather than claiming every invocation succeeded.
- `malformed_input`: no executable parser/input boundary is delivered; therefore no runtime malformed-input QA applies yet. Nested/duplicate/hash adversaries are explicitly specified for the future parser, not asserted to be rejected by an existing validator.
- `empty_input`: all mandatory governing notes were present and read; no empty research/data input was consumed or interpreted. The optional missing folder guidance was an explicit ENOENT, not a successful empty read.
- `partial_failure`: no acquisition, transformation, run pipeline or packet generation ran. The two authored prose deliverables are complete; hypothetical partial packets have documented restrictions.
- `timeout`: no long-running service, watch, build or external request was started; bounded local Git commands completed.
- `missing_dependency`: no packages installed and no runtime dependency introduced; JSON/hash/UUID/normalization checks used Python standard library. Bun's installed Markdown renderer was used only for manual authoring QA.
- `permission_denied`: authorized local note edits required no provider access, external publication, protected configuration write or raw payload access; no such operation was attempted.

## Cleanup, assumptions, and risks

No temporary files, installed packages, staged files, commits, or persistent processes were created. Local Git background commands completed. Protected `.obsidian` and raw LSE paths were not edited or read. Sibling changes remain intact.

Serialization decisions made from the task scope: schema version `"1"`; full record-type UUID prefixes; JSON double-quoted strings and scalar-list values rather than bare YAML; UTC library timestamps; exact relation/reviewed-reference tokens; packet snapshots in deterministic JSON, separate from authored frontmatter. Dependency-free parser/template authors must implement these exact contracts, not general YAML. Historical content may be unavailable due to retention/rights, in which case exact resolution must fail visibly. Human approval authentication and empirical correctness remain outside metadata validation. No remaining task-3 blocker.
