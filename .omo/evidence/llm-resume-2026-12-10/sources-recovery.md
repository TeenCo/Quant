# Sources recovery — st_01a261c5

Live preflight: 76/78 direct returns, two stale self digests, nine stale relation occurrences. Historical gaps were not replayed.

- Davis: only the assessment needed a backlink and three pins (`assesses`, `based_on`, `reports`); verified raw SHA `2732de413ac9ebaf5f23e97e1664c85456345af41b273bfc126bcc3dd6cee6a5`. Full text of the secondary note only; Grade 6 reports, not primary or performance evidence.
- Fisman: verified 4/4 reciprocal and six live pins exact; no edits.
- Harvey: only the assessment needed a backlink and three pins; verified raw SHA `6b8ef8d36ec7dc0a9bb4dd094fbba84bdb2d66adfba68bc3b50dfab34873736e`. Secondary-note excerpt; Grade 5 reports, not an independent or universal significance threshold.
- Moreira: all four backlinks already present. Recomputed revisions in source→source_revision→claim→assessment order, updating `version_of`, `cites`, `based_on`, `assesses`, and `reports`. All four records parse and all six exact pins resolve; no prose or review change. Full local secondary note only, reported claim and Grade 6 reports, no primary verification or net performance finding.
- Bacry: corrected only the index target to `Sources/Bacry Mastromatteo Muzy 2015`. The alias and displayed grade are byte-preserved. The four records were already reciprocal and exact; no edits to the chain.
- Diebold–Mariano: read-only verification. Claim and assessment raw hashes still match `revision-independent.md`; six pins resolve and four allocations are reciprocal. No edits.

Postflight static sweep: 78/78 present, registered, forward, direct return, and self-revision valid, with no broken exact pin reported. The native strict Sources selection exited 1 on 12 global Markets inventory omissions, with no Sources diagnostic in the report. The coordinator owns registration and the rerun. No desktop assertion; an authorized isolated Obsidian surface was not provided to this lane. Git HEAD and empty staged/unmerged streams were unchanged in the chain and migration checks. No raw data, providers, original vault, staging, commit, or push.

## CSV recommendations for coordinator

- `index.md`: if its `links` field contains `[[Sources/Bacry Et Al 2015|`, replace only that target prefix with `[[Sources/Bacry Mastromatteo Muzy 2015|`; preserve alias/disposition. If the field omits this reading-list link, add the corrected link only if the inventory's link-field convention requires it.
- `Sources/Davis Fuenzalida Taylor 2019.md`, `Sources/Fisman Hamao Wang 2014.md`, `Sources/Moreira Muir 2017.md` (baseline rows 284/287/294): all four allocated records are registered and reciprocal. Keep allocations and `split`; do not promote `pending` based on navigation/revisions alone. If the coordinator separately accepts the bounded local-note migration, document that exact scope before setting `migrated`; no primary review or independent result was added.
- `Sources/Harvey Liu Zhu 2016.md`, `Sources/Diebold Mariano 1995.md`, `Sources/Bacry Mastromatteo Muzy 2015.md`: no allocation/status change needed for this repair. No new typed rows or ID changes. Leave the other twelve pending Sources rows unchanged absent their own scope evidence.
- Native report lists the twelve exact Markets paths needing registration in the concurrent lane. No CSV edits by this worker.

See [manualQa](st_01a261c5-manual-qa.md).
