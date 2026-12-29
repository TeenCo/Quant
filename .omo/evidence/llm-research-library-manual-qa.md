# manualQa — detached remediation baseline preflight

Task `st_01a24029`, 2026-12-04. Scope: read-only assessment, not product acceptance or snapshot creation. `agentToolkit.status()` returned `ULW_LOOP_PLAN_MISSING` and no `currentAttemptDir`; this direct-mode task uses the plan's `.omo/evidence/` fallback. The project plan name supplies the filename stem. The only writes were these QA evidence files.

## surfaceEvidence

| scenario id | criterion reference | surface | exact invocation | verdict | artifactRefs |
|---|---|---|---|---|---|
| S1 | Main instructions, handoff, paused Boulder, and plan | Local text files in `C:/Users/Dell/desktop/quant` | `functions.read` on `AGENTS.md`, `handoff.md`, `.omo/boulder.json`, `.omo/plans/llm-research-library.md` (default and continuation offsets 145, 190, 303) | PASS — current handoff is direct no-commit; Boulder is paused against the preserved candidate. Historical publication steps are not current authorization. No prior product verdict was adopted as a finding of this preflight. | A1 A2 A3 A4 |
| S2 | Candidate HEAD, worktree registrations, and staging state | Git CLI / parsed metadata | `python .omo/evidence/st_01a24029-baseline-paths.py --report` (exact Git argument vectors in A5) | PASS — both registrations at `54c665de834d17ef08a2bfafd5c1e65f18d7a154`; candidate branch `ulw/llm-research-library-wave3`; staged and unmerged counts zero; full, ordinary candidate index. | A5 A6 |
| S3 | Name-only delta and exact proposed local transfer | Git CLI / NUL path metadata | `python .omo/evidence/st_01a24029-baseline-paths.py --report` | PASS — 105 dirty tracked paths, 519 untracked paths; all sets pinned by count and SHA-256. Local overlay selects 105 tracked and 228 untracked paths. | A5 A6 |
| S4 | Base exclusions and fresh destination | Git tree metadata and Windows filesystem metadata | `python .omo/evidence/st_01a24029-baseline-paths.py --report` | PASS — base contains 15,016 omitted paths; destination `lstat` found no entry and its parent is a directory. | A5 A6 |
| S5 | Design a viable detached baseline without materializing exclusions | Installed Git CLI flag help and parsed path metadata | `GIT_OPTIONAL_LOCKS=0 git worktree add -h`; same environment for `git read-tree -h`, `git update-index -h`, `git checkout-index -h`, `git archive -h`; `python .omo/evidence/st_01a24029-baseline-paths.py --report` | PASS for the read-only design criterion. The write sequence below was not run. | A5 A6 |

## adversarialCases

| scenario id | criterion reference | adversarial class | expected behavior | verdict | artifactRefs |
|---|---|---|---|---|---|
| A-S1 | S3/S4 | Protected paths inherited from HEAD | Detect existing tracked `.obsidian`, raw/provider and archived-chat paths even when they are not dirty; reject a full checkout. | PASS — observed 5 `Research/.obsidian` paths, 14 catalog, 14,994 daily/series, 1 reference export, and 2 archived-chat paths in HEAD. None qualify for materialization. | A5 A6 |
| A-S2 | S3 | Untracked contamination and ignored paths | Inspect both untracked views and exclude candidate-local app state, QA evidence, bytecode and generated artifacts. | PASS — both untracked views returned 519; excluded 291: 5 root `.obsidian`, 278 `.omo/evidence`, 7 bytecode, 1 generated index. | A5 A6 |
| A-S3 | S3 | Path alias / link escape | Check the actual selected paths for Windows case-fold collisions and reparse ancestors; do not copy through aliases or links. | PASS — no collisions or reparse points in the selected files or their ancestors. All selected paths are regular files. | A5 A6 |
| A-S4 | S4 | Destination collision, including a dangling link | Require actual absence, not merely that a following existence check returns false. | PASS — `lstat` returned `FileNotFoundError`; destination also absent from the worktree list. | A5 A6 |

## artifactRefs

| id | kind | description | path (relative to main) |
|---|---|---|---|
| A1 | source | Workspace rules read directly | `AGENTS.md` |
| A2 | source | Current handoff read directly | `handoff.md` |
| A3 | source | Paused Boulder state read directly | `.omo/boulder.json` |
| A4 | source | Active plan read directly | `.omo/plans/llm-research-library.md` |
| A5 | CLI probe and exact manifest generator | Read-only, fails closed if a pinned name set changes; emits sorted names verbatim | `.omo/evidence/st_01a24029-baseline-paths.py` |
| A6 | observed CLI output | Ref/absence receipt, audit counts and SHA-256s, observed command support | `.omo/evidence/st_01a24029-baseline-observed.txt` |

## Exact proposed allowlist

A5 emits **exact path lists**, not wildcard copy instructions. Run `python .omo/evidence/st_01a24029-baseline-paths.py <group>:lines` for a human-readable list or drop `:lines` for UTF-8 NUL-delimited output. `tracked` and `untracked` are the entire observed name-only dirty lists; `new` is the 228 selected untracked paths, `overlay` is the exact 333-path dirty transfer list, `base` is the 160-path base materialization list, `omit` is its complement within the base tree, and `snapshot` is the exact 388-file destination set (`base ∪ new`). The counts and digests in A6 pin each manifest against accidental broadening. Path fingerprints do not certify file content, provenance, publication rights, or wave ownership.

The local scope includes the authored vault notes and records, explicitly selected inventory CSV, Python source and tests, and the one designated JSON test fixture `Research/Tests/fixtures/valid/chain.json`. It excludes both `.obsidian` locations, `.omo`, `.venv`, provider snapshots/manifests/payloads, archived chats, cache and generated output, and unrelated files. The 333-path overlay deliberately captures mixed-wave work for analysis; it is **not** a staging, commit, or publication allowlist.

## Proposed sequence — do not execute as part of this preflight

Safest next action: use a separate, authorized write step, while the candidate is quiescent. Re-run the metadata preflight; then capture SHA-256 over each of the 388 selected source files only. If any selected file's suitability for local copying is in doubt, stop for owner review. Use no-checkout creation and direct file copying so Git never performs a content checkout, runs a checkout filter, or reads an excluded blob. The linked worktree uses the existing shared object store; the omissions are filesystem exclusions, not a history or confidentiality boundary. If excluded objects must be inaccessible, do not create a linked worktree; authorize a filesystem-only export instead.

Proposed Git Bash commands (A5 has read-only output modes; the Git write commands and copy loop are unrun):

```bash
set -euo pipefail
export GIT_OPTIONAL_LOCKS=0 GIT_NO_LAZY_FETCH=1
main='C:/Users/Dell/desktop/quant'
src='C:/Users/Dell/Desktop/quant-wt/llm-research-library-wave3'
dst='C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation'
sha=54c665de834d17ef08a2bfafd5c1e65f18d7a154
probe="$main/.omo/evidence/st_01a24029-baseline-paths.py"
python "$probe" --report
# Capture selected-file hashes before copying; freeze source writers until verification.
python "$probe" snapshot | (cd "$src" && xargs -0 -r sha256sum --)
git -C "$main" worktree add --detach --no-checkout "$dst" "$sha"
git -C "$dst" read-tree --no-sparse-checkout "$sha"
python "$probe" omit | git -C "$dst" update-index --skip-worktree -z --stdin
python "$probe" snapshot | while IFS= read -r -d '' p; do
  if [[ "$p" == */* ]]; then mkdir -p -- "$dst/${p%/*}"; fi
  cp -p --no-clobber -- "$src/$p" "$dst/$p"
done
# Compare both complete hash outputs with the pre-copy receipt before using this worktree.
python "$probe" snapshot | (cd "$src" && xargs -0 -r sha256sum --)
python "$probe" snapshot | (cd "$dst" && xargs -0 -r sha256sum --)
git -C "$dst" rev-parse HEAD
git -C "$dst" symbolic-ref -q HEAD  # expected exit 1 (detached)
git -C "$dst" diff-index --cached --name-only --no-renames HEAD --
```

Run the final commands as independent checks (the expected exit 1 from `symbolic-ref` must not abort the remaining checks). Require HEAD at the pin, cached diff empty, and `git -C "$dst" ls-files -v -z` to show exactly the 15,016 omitted index entries marked `S` and no other `S` entries. Enumerate the destination filesystem without following links and require equality to `snapshot` plus the linked worktree's `.git` pointer; reject extra files, including ignored files. Require all three byte-hash manifests to match, the destination untracked list to equal `new`, and its name-only tracked delta to equal `tracked` (use porcelain `git diff --name-only --no-renames -z --` for this index, which has no populated stat cache). Re-run the original candidate manifest checks. Stop on discrepancies and preserve the candidate. No staging, publish gate, provider state access, or Obsidian session is part of this baseline.
