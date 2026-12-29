# LLM Research Library Schema

## Purpose and boundary

The library represents reusable research knowledge and the evidence behind research decisions as typed Markdown records. Authored Markdown is authoritative; indexes and LLM context packets are derived views, not evidence or execution engines. Broad overview notes may remain navigation rather than being split mechanically into records.

This ontology defines meaning, minimum information, and relation constraints. The normative metadata contract below defines exact serialization keys, identifier syntax, revision hashing, parser rules, and snapshot handling. The symbolic aliases in the evidence chain are explanatory, not valid serialized records.

The governing notes are [[Source grading]], [[Research workflow]], [[Data dictionary and provenance card]], and [[Data contracts and lineage]]. Their claim-scoped grades, decision gates, clock distinctions, rights, and immutable lineage apply throughout.

## Required identity envelope

Every record must identify:

- Its stable record identity, independent of title and file path; its allowed record type; title; schema version; and exact content revision.
- Lifecycle status, creation/update provenance, accountable author or curator, and origin: `user_input`, `web_source`, `model_inference`, or `record_synthesis`. Origin describes how the record was introduced; it does not certify its truth or independence.
- Access class: `shareable`, `local_only`, `restricted`, or `unknown`, with rights/permission basis or an explicit unknown reason. Local-only permission is not redistribution permission. Restricted or unknown-rights records must not enter generated packets.
- Typed outgoing relations, each naming a target identity and the exact target revision on which the assertion or decision depends. Path/title links aid navigation but do not replace record identities or revision pins.
- Known limitations and explicit unknowns with reasons. Required information may not disappear silently because it has not been established.

A revision identifies record content, not necessarily a provider's publication version. A source revision record therefore has both library identity/revision and the original work's edition, release, retrieval, or other version locator. Material changes require a new content revision; old decisions must not silently resolve to new content.

## Thirteen allowed record types and minima

The envelope is required for every row. The additional minima below are semantic requirements; the serialization contract later in this note defines their machine-readable keys. Detailed contracts and assessment rationales may additionally be authored in the body.

| Record type | Meaning and additional minimum information |
|---|---|
| `concept` | A reusable definition: definition, scope, assumptions, exclusions, and related concepts or applicable methods. Distinguish a definition from an empirical assertion requiring a claim record. |
| `method` | A reusable procedure: objective/estimand, inputs and outputs, assumptions, steps, applicability, failure modes, validation checks, and versioned implementation locator if implemented. An unimplemented method is not an executed experiment. |
| `source` | A bibliographic or provider identity: author/institution, title, source kind, original locator, publication/update information, access/rights basis, and available revision records. It carries no document-wide evidence grade. |
| `source_revision` | A specific reviewed source version: `version_of` source, original version/date and retrieval time, exact locator (page/section/endpoint where relevant), review depth (`metadata`, `abstract`, `excerpt`, or `full_text`), permitted asset/checksum reference where available, and review/access limitations. Unknown edition or review scope remains explicit. |
| `claim` | A bounded proposition: statement, population/universe, time/sample scope, conditions, measurable meaning or theoretical assumptions, and whether it is proposed, reported, or assessed. Separate access, coverage, data quality, mechanism, predictive effect, and net strategy performance into different claims. |
| `evidence_assessment` | A claim-specific judgment: exact claim revision, exact source revision or run/result revision, assessed relation (`reports`, `supports`, `refutes`, or `limits`), scope, locator, assessor and assessment date, origin, review depth, evidence grade or explicit unassessed state, rubric version, rationale, limitations, recency, novelty, and dependence/independence of evidence. |
| `dataset` | A product/snapshot contract: provider/product/query, source version and retrieval time, universe/identifiers and mapping history, advertised coverage separately from acquired coverage, QC actually performed and findings, rights, acquisition state, research fitness for a named use, schema/keys, revision/vintage policy, time/calendar semantics, missingness and known biases. Store compliant metadata/locators, not restricted rows. |
| `variable` | A consequential field: owning dataset or transformation, definition, key/granularity, units/currency, valid domain, null/suppression policy, native frequency, reference/event/publication/receipt/processing/decision-time semantics as applicable, timezone/calendar, availability cutoff, revisions, and adjustment policy. Unknown availability is not usable point-in-time availability. |
| `transformation` | A versioned derivation contract: producer/consumer, exact input and output identities/revisions, formula or code digest, parameters, environment, key/order, units, time and cutoff logic, invariants, validation results, and failure disposition. Record mapping, filtering, labels, and universe changes as lineage, not just model code. |
| `hypothesis` | A proposed research explanation and prediction: origin, mechanism separately from empirical prediction, universe, decision rule/time, horizon, target/estimand, meaningful baseline, prediction, pre-specified falsifier, data/variable requirements, availability constraints, costs/capacity assumptions, validation design, stop rules, and unresolved limitations. Novelty is separate from evidence. |
| `experiment_specification` | A frozen test design: target hypothesis revision, exact input/method/transformation revisions, estimand/universe, baseline, chronological splits, purging/embargo or dependence handling, search family and selection/multiplicity controls, prior result-exposure history, holdout access policy, parameters, costs, uncertainty method, falsifier/equivalence criteria, decision gates, and stopping/monitoring rules. |
| `run_result` | An execution and its observed outcome: experiment specification revision, subtype (for example `backtest`), exact inputs/code/configuration/environment, start/end times, execution status and errors, output artifact locators/checksums where permitted, metrics/uncertainty and benchmarks, scientific outcome, all trials/exposure history, gate findings, limitations, and reproducibility status. A backtest subtype specifies a handoff contract; it does not supply an engine. |
| `approval` | A human decision: approver identity/role, decision/time/rationale, exact hypothesis, experiment, run/result and evidence revisions reviewed, each required gate's finding, scope and limitations, conditions for monitoring/review, and staleness/revocation status. Presence checks cannot authenticate a person. |

### Assessment semantics

An evidence grade applies only to the named claim, evidence revision, assessed direction, and scope. Grade 1 is strongest and 10 weakest under [[Source grading]]. Record why the evidence merits that grade and what prevents a stronger one. An unassessed grade is not silently Grade 10; Grade 10 is an explicit judgment of unverified evidence.

A source grade is not a probability, posterior, confidence percentage, alpha score, expected return, or estimate of tradability. Never average grades across unlike claims. Publication age, current applicability, and novelty have separate fields; a recent or unusual claim gets no automatic upgrade. An assessment based on an abstract must not imply full-text review, replication, or independent verification.

## Typed relation domain and range

These are the allowed semantic relation names. `Any` means any of the thirteen record types, not arbitrary files. Each relation resolves to an identified target; exact evidence/decision dependencies pin revisions. Relation assertions belong to a specific originating record revision and retain their rationale and scope there.

| Relation | Domain (source type) | Range (target type) | Meaning / constraint |
|---|---|---|---|
| `cites` | Any | `source_revision` | Points to reviewed material or a locator. Citation alone is not support, assessment, or independent evidence. |
| `version_of` | `source_revision` | `source` | Identifies the bibliographic/provider work of this particular version. |
| `assesses` | `evidence_assessment` | `claim` | Names exactly one claim revision being judged. |
| `based_on` | `evidence_assessment` | `source_revision`, `run_result` | Names one or more exact evidence revisions and locators; multiple dependencies must disclose overlap, not count duplicated evidence as independent. |
| `reports` | `source_revision`, `run_result`, `evidence_assessment` | `claim` | Attributes a statement or observation. A report is not endorsement; an assessment using this direction still names its evidence through `based_on`. |
| `supports` | `evidence_assessment` | `claim` | A reasoned, scoped positive judgment, not entailed by a citation or successful run. Its target must match `assesses`. |
| `refutes` | `evidence_assessment` | `claim` | A reasoned scoped contradiction under an applicable falsifier or equivalent justified rule. Its target must match `assesses`. |
| `limits` | `evidence_assessment` | `claim`, `dataset`, `variable`, `transformation`, `hypothesis`, `experiment_specification`, `run_result` | Records a boundary or caveat. An assessment always retains its one claim target; a non-claim limitation target identifies the affected object and does not erase the scoped proposition. |
| `derived_from` | `concept`, `method`, `claim`, `dataset`, `variable`, `transformation`, `hypothesis`, `experiment_specification`, `run_result` | `concept`, `method`, `source_revision`, `claim`, `dataset`, `variable`, `transformation`, `hypothesis`, `experiment_specification`, `run_result` | Records intellectual or computational ancestry, not evidential support. Require a derivation description and exact input revisions for computational lineage; reject circular derivation. |
| `uses` | `method`, `transformation`, `hypothesis`, `experiment_specification`, `run_result` | `concept`, `method`, `dataset`, `variable`, `transformation` | Declares a dependency or planned input; consumption does not certify data fitness. |
| `tests` | `experiment_specification`, `run_result` | `hypothesis` | Names the pre-specified hypothesis revision under test; a run must identify the specification it executed. Testing does not mean passing. |
| `executes` | `run_result` | `experiment_specification` | Names exactly one frozen specification revision for the run. |
| `produces` | `transformation`, `run_result` | `dataset`, `variable`, `claim` | Identifies outputs; producing a claim does not establish support for it. Record computational inputs through `derived_from` as well. |
| `approves` | `approval` | `hypothesis` | Records the human decision on exactly one hypothesis revision; the decision may approve, reject, or defer and carries exact reviewed dependencies. |
| `supersedes` | Any | Same record type as source | Explicit replacement or correction of a distinct record, never deletion or silent retargeting. Use content revisions for an edit to the same record. No self-link or replacement cycle. |

`reports`, `supports`, and `refutes` assessment directions target the same claim as `assesses`; a `limits` assessment must state how the limitation affects that claim, including any affected data or test record. Direct source-to-claim `supports` edges are not allowed: the assessment makes the evidential judgment visible. No relation implicitly promotes another relation: `cites` is not `supports`, `derived_from` is not `supports`, and `tests` is not `approves`.

## Lifecycle and decision states

Keep record curation, acquisition, execution, scientific outcome, and approval states distinct. A document can be reviewed while the hypothesis remains untested.

| Dimension | Allowed states and progression |
|---|---|
| Record lifecycle (all types) | `draft` -> `reviewed` -> `active`; `draft`, `reviewed`, or `active` may become `retired` or `superseded`. Material edits to reviewed content require fresh review; a superseded/retired revision remains resolvable. These are curation states, not truth labels. |
| Assessment | `unassessed`, `assessed`, `needs_review`; new or changed evidence makes the old assessment require review rather than silently retaining its judgment for the new revision. |
| Dataset acquisition | `not_started`, `partial`, `complete`, `blocked`, `excluded`; complete refers only to an explicitly bounded inventory and observed acquisition evidence. |
| Dataset fitness (named research use) | `unknown`, `not_evaluated`, `fit`, `unfit`, `conditional`; fitness requires rights, coverage, clocks and QC for the stated estimand. Acquisition completion never implies fitness. |
| Hypothesis research stage | `proposed`, `specified`, `testing`, `evaluated`, `validated_edge`, `stopped`; a failed gate stops or downgrades progression. Revisions retain previous decisions and nulls, rather than resetting search history. |
| Experiment specification | `draft`, `frozen`, `retired`; changes after freezing require a new revision and disclosure of already observed results. |
| Run execution | `planned`, `running`, `succeeded`, `failed`, `cancelled`; terminal runs retain errors and partial-artifact limitations. A new execution is a new run, not an overwritten failure. |
| Scientific outcome | `not_evaluated`, `supportive`, `null`, `contradictory`, `inconclusive`; interpret only within the specified scope, uncertainty and rule. A failed run normally has `not_evaluated`, not scientific refutation. |
| Approval decision / validity | Decision: `approved`, `rejected`, `deferred`; validity: `current`, `stale`, `revoked`. An approved old revision is not approval of new evidence. |

`validated_edge` requires recorded passage of the data, signal, robustness, implementation, and monitoring gates in [[Research workflow]], plus a current human approval tied to all exact reviewed evidence revisions. Rights, point-in-time fitness, selection-aware uncertainty, realistic costs/capacity, robustness/replication, and prospective monitoring cannot be replaced by an LLM judgment, source grade, or validator success. Changed dependencies flag the approval stale and prevent carrying the label to the changed chain without review.

## Unknown and null semantics

- `unknown` means the fact is not established and requires a reason, affected scope, and follow-up owner/action where applicable. It is not zero, false, empty coverage, permission, or a favorable default.
- `not_applicable` requires a justification tied to the record's scope. `not_evaluated` means no relevant check was performed; `unavailable` means the evidence could not be accessed, with the access limitation recorded. These meanings must not be collapsed into a missing value.
- Missing required information is a contract failure, not an implicit unknown. Explicit unknowns preserve a draft/lead but block any downstream gate requiring the fact. Unknown/restricted rights exclude a record from packets.
- Data nulls follow the variable contract: missing, suppressed, estimated, and invalid values are distinct from numeric zero. Contract failures quarantine/block downstream use, preserving permitted lineage.
- A scientific `null` means a completed analysis did not establish the specified effect under its design. Failure to reject a null is not automatically refutation. Low power, wide intervals, data failure, and a pre-specified equivalence/falsification rule have different meanings; only a justified assessment can assert `refutes`.

## Synthetic evidence chain

All aliases below are fictional and stand for distinct records with pinned revisions. No real data, measured effect, license grant, or approval is asserted.

1. `C-clock` (`concept`) defines earliest usable information; `M-walk` (`method`) describes a chronological validation method using that concept.
2. `S-guide` (`source`) identifies fictional provider documentation; `SR-guide-v1` (`source_revision`) `version_of` `S-guide` captures the reviewed endpoint section, retrieval date, original edition, and full-text review scope. It `reports` `Q-fields` (`claim`): "this documented endpoint declares publication and receipt fields." This is not the claim that historic observations are complete.
3. `A-fields` (`evidence_assessment`) `assesses` `Q-fields`, is `based_on` `SR-guide-v1`, and `supports` `Q-fields` only for the documented schema. Its illustrative Grade 5 follows the vendor-documentation rubric, with assessor, rubric version, rationale, exact section, recency and novelty separately recorded. It does not support latency accuracy, historical completeness, or returns.
4. `D-events` (`dataset`) `cites` `SR-guide-v1`. Advertised coverage is separately recorded from partial acquired coverage; rights and point-in-time fitness are unknown with reasons. `V-release` (`variable`) `derived_from` `D-events` preserves reference/event/publication/receipt clocks, units, keys, and unknown historical availability. A successful acquisition cannot pass the data gate or enter a packet while rights remain unknown.
5. `T-lag` (`transformation`) `uses` and is `derived_from` `V-release` and `produces` `V-usable` (`variable`), which is `derived_from` `T-lag` and the exact input revision. Its cutoff formula, code/configuration/environment, invariants and failure disposition are recorded. Outputs do not make unknown clocks known.
6. `H-delay` (`hypothesis`) is a `model_inference` lead `derived_from` `C-clock`; it `uses` `V-usable` and states a mechanism, prediction, universe, decision time, costs, baseline and falsifier. `Q-predict` (`claim`) expresses that bounded empirical prediction and is `derived_from` `H-delay`. Citing `SR-guide-v1` gives origin context only, not support for `Q-predict`.
7. `E-1` (`experiment_specification`) `tests` `H-delay` and `uses` `M-walk`, `D-events`, and `T-lag` with exact revisions. It records chronological splits, dependence/search controls, result-exposure history, net-cost benchmark and gates. With this dataset's unknown rights/fitness it stays draft and no scientific run is justified.
8. In a separate explicitly synthetic branch where authorized data and every data-gate requirement are established, a frozen `E-2` supersedes `E-1`. `R-2` (`run_result`) `executes` `E-2` and `tests` `H-delay`. Suppose it succeeds operationally but yields a wide interval crossing the pre-specified effect threshold: scientific outcome `null`. It `reports` `Q-null` (`claim`) about that bounded result. `A-null` `assesses` `Q-null`, is `based_on` `R-2`, and `supports` only the reported null result. `A-power` (`evidence_assessment`) `assesses` `Q-predict`, is `based_on` `R-2`, and `limits` `Q-predict` because uncertainty is large. Neither assessment asserts `refutes` merely because significance was absent.
9. `P-review` (`approval`) `approves` the exact `H-delay` revision with decision `deferred`, listing `E-2`, `R-2`, and assessment revisions and the unresolved signal/robustness/implementation/monitoring findings. The hypothesis remains `evaluated`, not `validated_edge`. A later revision or superseding assessment cannot silently convert this decision into approval.

This chain covers all thirteen types while separating source reporting, judgment, derivation, testing, execution, and human decision. Contrary evidence and limitations remain alongside support; old failed trials and revisions remain available for audit.

## Normative serialization contract, schema version 1

This is a restricted frontmatter format, not a general YAML dialect. A Python standard-library implementation needs only text processing, `json`, `uuid`, `hashlib`, `datetime`, and `unicodedata`; it must not interpret YAML constructs. This schema note, overview notes, and fenced examples are not themselves records. A record is one Markdown file with the following envelope at byte zero. A file starting with `---` but failing this grammar is malformed, not an overview to skip.

### Bytes, lines, and values

1. Decode the complete file as strict UTF-8 without a BOM. Reject NUL, lone CR, and invalid encoding. Convert each CRLF to LF. Allow LF and tab in the Markdown body, but no tab in frontmatter. Unicode text in content is preserved, not NFC-normalized for hashing.
2. The first line is exactly `---`. The first subsequent line exactly `---` closes frontmatter. There must be a closing delimiter; `...` is not a delimiter. Each interior line is exactly `key: value`, where `key` matches `[a-z][a-z0-9_]*` and the separator is one ASCII colon and one ASCII space. No indentation, blank lines, comments, duplicate keys, or extra spaces outside values are allowed. Parse exactly one frontmatter block; a later `---` in the body is ordinary Markdown, not metadata.
3. A scalar is a JSON double-quoted string. A list is a single-line JSON array of such strings, including `[]`; after JSON decoding, reject numbers, booleans, null, objects, arrays within arrays, and any string containing U+0000 through U+001F or U+007F. JSON escapes are allowed subject to that decoded-string restriction; reject unpaired Unicode surrogates. Nonempty strings must contain at least one non-whitespace character. Empty strings are invalid. List items must be nonempty and unique after decoding, with exact case-sensitive equality. JSON whitespace inside arrays is ASCII space only. This permits `json.loads(value)` followed by type/content checks, not YAML coercion.
4. Every key is required unless explicitly conditional below. Unknown keys and keys belonging only to another type are errors, not extensions. Key order is unrestricted but significant to the revision. Scalar versus list is fixed by the tables: `S` means scalar, `L` means scalar-list. All numbers and enum values are strings (for example `"1"`, not `1`). No flow maps, block lists, nested YAML, aliases, anchors, merge keys, tags, single-quoted/bare values, or multiline blocks/strings are accepted.
5. Body Markdown is hashed in full but is not parsed as frontmatter or trusted as extra machine fields. Body prose may explain a field and relation scope/locator by quoting its exact key or relation token; it cannot override metadata. Semantic minima above still apply even when automated checks cannot establish their truth.

### Exact common keys

| Key | Shape | Constraint |
|---|---|---|
| `schema_version` | S | Exactly `"1"`; reject other versions without guessing or silent migration. |
| `record_id` | S | `<record_type>-<uuid>` as specified below. |
| `record_type` | S | Exactly one of the thirteen type tokens in the ontology table. |
| `revision_id` | S | `sha256:` followed by exactly 64 lowercase hexadecimal digits. |
| `title` | S | Human title; not an identity. |
| `status` | S | `draft`, `reviewed`, `active`, `retired`, `superseded`. |
| `created_at`, `updated_at` | S each | Real UTC timestamps, exactly `YYYY-MM-DDTHH:MM:SSZ`, no leap seconds; `created_at <= updated_at`. These are library curation clocks, never data publication/receipt clocks. |
| `curator` | S | Accountable author/curator locator or name. |
| `origin` | S | `user_input`, `web_source`, `model_inference`, `record_synthesis`. |
| `access` | S | `shareable`, `local_only`, `restricted`, `unknown`. |
| `rights_basis` | S | Specific permission/retention basis, or `"unknown"` with reason. `access: "unknown"` requires `rights_basis: "unknown"`. |
| `scope` | S | Bounded applicability of this record. |
| `limitations` | L | Known caveats; `[]` means none recorded, not proof of no limitations. |
| `unknowns` | L | Structured reasons below; `[]` only when no sentinel requires a reason. |
| `relations` | L | Typed revision-pinned tokens below; `[]` is explicit absence of outgoing relations. |

Generate a random RFC 4122 UUID version 4 once (`uuid.uuid4()`), store its canonical lowercase hyphenated spelling, and prefix it with the full type token and `-`, for example `source_revision-00000000-0000-4000-8000-000000000002`. UUID variant must be RFC 4122 and version must be 4. Validate by removing the known type prefix, not splitting at the first underscore or last hyphen. The prefix must equal `record_type`. Never derive the ID from a path, title, hash, provider symbol, or current date; retain it across edits and moves. A type change is a new record ID with explicit migration, not a prefix rewrite. Duplicate IDs at two authored paths are errors even if their bytes/revisions agree; immutable packet snapshots are a separate namespace. An edit retains ID and creation time but updates revision and update time. Review cannot carry to materially changed content without fresh review.

### Exact per-type keys

All listed keys are required in addition to the common keys; keys not annotated `L` are `S`. Free-text scalars may hold concise contracts; lists hold ordered assertions/steps, not encoded nested objects. Use the ontology minima above to supply the detailed information, including honest unknowns rather than vague `"documented"` values. Relations carry record references; do not invent duplicate `source_id`, `claim_id`, or path-valued reference keys.

| Type | Additional keys |
|---|---|
| `concept` | `definition`, `assumptions` L, `exclusions` L |
| `method` | `objective`, `inputs` L, `outputs` L, `assumptions` L, `steps` L, `applicability`, `failure_modes` L, `validation_checks` L, `implementation_locator` |
| `source` | `authors` L, `source_kind`, `original_locator`, `publication_info` |
| `source_revision` | `original_version`, `retrieved_at`, `locator`, `review_depth`, `asset_reference`, `access_limitations` L |
| `claim` | `statement`, `population`, `sample_scope`, `conditions` L, `measurable_meaning`, `claim_state` |
| `evidence_assessment` | `assessment_state`, `assessment_relation`, `assessor`, `assessed_at`, `locator`, `review_depth`, `evidence_grade`, `rubric_version`, `rationale`, `recency`, `novelty`, `evidence_dependence` |
| `dataset` | `provider_product_query`, `source_version`, `retrieved_at`, `universe_identifiers`, `advertised_coverage`, `acquired_coverage`, `qc_performed` L, `qc_findings` L, `acquisition_state`, `fitness`, `fitness_use`, `schema_keys`, `revision_policy`, `time_semantics`, `missingness_biases` L |
| `variable` | `definition`, `key_granularity`, `units_currency`, `valid_domain`, `null_policy`, `native_frequency`, `reference_time`, `event_time`, `publication_time`, `receipt_time`, `processing_time`, `decision_time`, `timezone_calendar`, `availability_cutoff`, `revision_policy`, `adjustment_policy` |
| `transformation` | `producer`, `consumer`, `formula_code_digest`, `parameters`, `environment`, `key_order`, `units`, `time_cutoff_logic`, `invariants` L, `validation_results` L, `failure_disposition` |
| `hypothesis` | `research_stage`, `mechanism`, `prediction`, `universe`, `decision_rule_time`, `horizon`, `target_estimand`, `baseline`, `falsifier`, `data_requirements` L, `availability_constraints`, `cost_capacity`, `validation_design`, `stop_rules` L |
| `experiment_specification` | `specification_state`, `estimand_universe`, `baseline`, `chronological_splits`, `dependence_controls`, `selection_controls`, `exposure_history` L, `holdout_policy`, `parameters`, `costs`, `uncertainty_method`, `falsifier_equivalence`, `decision_gates` L, `stopping_monitoring` |
| `run_result` | `run_subtype`, `code_configuration`, `environment`, `started_at`, `ended_at`, `execution_state`, `errors` L, `artifacts` L, `metrics_uncertainty`, `benchmarks`, `scientific_outcome`, `exposure_history` L, `gate_findings` L, `reproducibility` |
| `approval` | `approver`, `approver_role`, `decision`, `decided_at`, `rationale`, `reviewed_revisions` L, `gate_findings` L, `review_conditions`, `approval_validity` |

`retrieved_at`, `assessed_at`, `started_at`, `ended_at`, and `decided_at` use the UTC timestamp syntax above when known. Variable/data clock fields describe the source clock, precision, timezone and availability rule; they are not forced into invented UTC instants. Library hashing does not prove historical data availability. Keep reference/event, publication, receipt, processing/feature-ready, and decision clocks distinct, as required by [[Data provenance and point-in-time]] and [[Point-in-time feature availability contract]].

The closed enums for the additional keys are: `claim_state` = `proposed|reported|assessed`; `review_depth` = `metadata|abstract|excerpt|full_text`; `assessment_relation` = `reports|supports|refutes|limits`. `assessment_state`, `acquisition_state`, `fitness`, `research_stage`, `specification_state`, `execution_state`, `scientific_outcome`, `decision`, and `approval_validity` take exactly the corresponding dimension's states from the lifecycle table above. `evidence_grade` is `"1"` through `"10"` or `"unassessed"`; `"unassessed"` requires an `unknowns` reason and an assessment not in state `assessed`. An assessed record requires a numeric grade, rubric, rationale and evidence. Other fields are free text except for the conditional approval `gate_findings` grammar below; `run_subtype: "backtest"` is descriptive, not executable functionality.

### Explicit unresolved values

For `rights_basis`, `scope`, `limitations` and free-text type-specific fields, `"unknown"`, `"not_applicable"`, `"not_evaluated"` and `"unavailable"` are reserved whole-value sentinels. For lists other than `unknowns`, `relations`, and `reviewed_revisions`, a sentinel may appear only as the sole item. Each sentinel requires exactly one decoded `unknowns` entry `field|sentinel|reason`; split on the first two literal `|` characters, leaving any later pipes in the reason. Field must be a key present in this record with that exact scalar value or singleton list item; reason must be nonempty/non-whitespace. Multiple entries for one field, orphan reasons, and missing reasons are errors. The enum values `access: "unknown"`, `fitness: "unknown"`/`"not_evaluated"`, `scientific_outcome: "not_evaluated"`, and grade `"unassessed"` use the same reason rule. Other enum/identity/timestamp/envelope fields cannot be replaced by sentinels; the five type-specific timestamps may use `"unknown"` or `"not_applicable"` with a reason. Never replace a required field by `[]` to conceal an unknown.

Reasons must describe affected scope and, where applicable, owner and next action, for example `publication_time|unknown|Historic release clock not archived; curator must obtain vintages before strict testing.` Explicit unknowns allow honest drafts, not passage through a gate needing that fact. A `running`/`planned` run may have unknown end time but not claim a completed scientific outcome. Missing required fields remain errors.

### References, cardinalities, and self-reference

A revision reference is exactly `<record_id>@sha256:<64 lowercase hex>`. A `relations` item is exactly `<relation>|<revision-reference>` with exactly one pipe and no surrounding whitespace. Relation is one of the names in the domain/range table, whose type rules apply. Repeated identical tokens are errors. No bare IDs, paths, wiki-links, `"latest"`, unresolved placeholder hashes or prefix-only digests are references. A relation's body rationale/locator is keyed by its complete token where needed; changing that rationale also changes the originating revision.

`source_revision` requires exactly one `version_of`; `evidence_assessment` exactly one `assesses`, at least one `based_on`, and exactly one direction token matching `assessment_relation` (for `reports`, `supports`, `refutes`, its full target reference equals `assesses`; for `limits`, the affected target follows the ontology rule). `variable` requires at least one `derived_from` targeting a dataset or transformation. `transformation` requires at least one input `derived_from` and at least one `produces`. `experiment_specification` requires exactly one `tests`. `run_result` requires exactly one `executes` to a frozen specification and exactly one `tests` matching that specification's hypothesis reference. `approval` requires exactly one `approves`.

`reviewed_revisions` items use the revision-reference grammar without a relation prefix. An approval lists its approved hypothesis reference, at least one experiment specification, at least one run result, and at least one evidence assessment. These are dependencies subject to the same exact-resolution and staleness checks as relations; include every reviewed dependency, not just these minima. They do not widen `approves` to other target types.

There is no implicit reference to the containing record's own revision. Reject any relation or reviewed reference targeting the containing `record_id`, even an older revision; external revision history records succession instead. All outgoing pins must identify already finalized target content. A mutually dependent pair cannot be finalized by guessing hashes or omitting relation lines from hashing: record the reverse assertion in a later revision against the earlier finalized revision, or leave it as non-normative body navigation. Thus transformation A may produce variable B-v1, then B-v2 may derive from A; A must not be rewritten to pin B-v2 in the same closed revision cycle. Check cycles on exact `(record_id, revision_id)` nodes, not collapsed IDs, for `derived_from`; `supersedes` additionally rejects record-ID cycles. Each finalized revision dependency graph must be acyclic, including other relation kinds and reviewed references, so hashing has a finite construction order.

### Machine-consumed approval gate findings

This conditional contract applies to every `approval` with both `decision: "approved"` and `approval_validity: "current"`, whether or not its hypothesis already claims `validated_edge`. It adds no keys or nested values and retains schema version `"1"`. Such a record must have exactly five `gate_findings` items, one for each of `data`, `signal`, `robustness`, `implementation`, and `monitoring`. Ordering is immaterial to gate validation (but remains material to the content hash). No missing, repeated, additional, or prose item is allowed.

After JSON decoding, each item must match the entire grammar `<gate>|passed|<revision-reference>`: exactly two literal ASCII pipes, no whitespace or suffix, a case-sensitive gate name from the five names above, the literal status `passed`, and a complete revision reference as defined above. Do not trim, case-fold, search for substrings, or infer a finding from body prose. `pass`, `failed`, `unknown`, `not_evaluated`, `not_applicable`, `unavailable`, and `stale` are not accepted statuses in this branch. For example, `data gate did not pass` is not a token and cannot pass the data gate.

Each gate reference must resolve to a `run_result` or `evidence_assessment` revision and must occur verbatim in the same approval's `reviewed_revisions`. A hypothesis, dataset, specification, source, or another approval is not a gate-evidence target: cite observed checks or an evidence assessment, and include the underlying inputs/design in the reviewed dependencies. One evidence revision may anchor several gates if its scoped content actually addresses them; five distinct evidence records are not required. Additional evidence belongs in `reviewed_revisions` and in the body rationale keyed by the complete gate token, not in a sixth gate item or an extra pipe-delimited component. Gate references are thus a subset of existing reviewed dependencies, not a new relation kind or packet-manifest field.

The approval must retain exactly one `approves` relation to its exact hypothesis revision, include that reference and at least one experiment specification, run result, and evidence assessment in `reviewed_revisions`, and satisfy all existing type, cardinality, resolution, and acyclicity rules. The approval, approved hypothesis, and every recursively reachable relation/reviewed dependency must have `access` equal to `shareable` or `local_only` and a `rights_basis` other than any unresolved-value sentinel. `local_only` permits only the authorized local scope, never redistribution. A `restricted`/`unknown` access value or unresolved rights basis in this closure blocks current approval use; a gate token cannot override rights. These structural checks do not establish that stated permissions, fitness, clocks, or empirical findings are true.

A hypothesis with `research_stage: "validated_edge"` must have at least one approval satisfying this entire approved/current contract and pinning that exact hypothesis revision. A deferred, rejected, stale, or revoked record cannot satisfy it; the mere presence of such historical decisions does not invalidate a separate qualifying approval. `approver`, `approver_role`, `rationale`, `scope`, `review_conditions`, and `decided_at` must be known, not unresolved-value sentinels, in the qualifying approval. Validators check declared metadata, gate tokens, references, rights classes, and freshness; they cannot authenticate the human, confirm authority or actual review, validate empirical truth, or award an edge.

For any other approval decision/validity combination, `gate_findings` remains honest free-text history under the existing required-field and unresolved-value rules; `run_result.gate_findings` and `experiment_specification.decision_gates` also remain free text. Do not rewrite a deferred or failed finding into a `passed` token to satisfy validation. If the entire finding set is unknown, use `gate_findings: ["unknown"]` with exactly one matching reason such as `gate_findings|unknown|Prospective evidence is unavailable; curator must obtain it before review.` For a partly known set, write the individual failures/unknowns and their reasons in prose and keep the decision deferred/rejected or the old approval stale/revoked. That prose is not a machine-passing token set. Unresolved facts needed by a gate block that gate even when their sentinel has a valid reason; unrelated documented limitations need not be erased.

Freshness is separate from token syntax: every reviewed reference and its transitive dependencies must match current authored revisions for current `validated_edge` use. A matching old snapshot can preserve historical resolution but cannot restore current approval when the authored chain changed. Missing references, changed digests, or current access exclusions block the current claim and report the originating field and exact reference with the existing `missing_record`, `stale_revision`, or `excluded_access` cause. Derive stale state without mutating the historical approval or its packets; new review must pin the changed chain. Finalize the hypothesis revision including its declared stage before finalizing dependent evidence and approval; do not add a reverse approval pin to the hypothesis or silently change its stage after hashing.

### Revision calculation (no self-reference)

1. Perform the byte/line checks and normalize CRLF to LF as above. Locate frontmatter delimiters and require exactly one syntactically valid `revision_id` line inside that block.
2. Remove **only** that entire line, including its terminating LF. It must have a terminating LF because the closing delimiter follows it. Do not remove a `revision_id:` line in body text or inside a code fence. Do not omit any relation, timestamps, delimiters, comments in the body, or other field.
3. UTF-8 encode all remaining characters and compute `hashlib.sha256(bytes).hexdigest()`. The stored value must equal `"sha256:" + digest`. When creating a record, put any syntactically valid 64-hex digest in its own revision line, hash the remainder, then replace that value. Its prior value has no effect on the result.

Do not trim trailing spaces, reorder keys/lists, normalize Unicode, append a terminal LF, or remove the opening/closing delimiter. A missing versus present terminal LF is a different revision. CRLF and LF encodings of otherwise identical content produce the same revision. Moving unchanged bytes or renaming a file changes no revision. Changing content, metadata or a pinned target changes the revision, even when scientifically immaterial. Preserve all finalized older content needed by decisions where retention rights allow; a hash is identity, not a backup or permission to retain data.

### Paths, collisions, snapshots, and stale state

Paths are vault-relative POSIX strings for location only. Enumerate eligible Markdown paths under `Research`, excluding `.obsidian`, `_generated`, test fixtures and raw acquisition directories; do not follow symlinks outside the vault. Reject absolute paths, backslashes in stored relative paths, empty/`.`/`..` segments, and paths escaping root. Compute a collision key as `unicodedata.normalize("NFC", unicodedata.normalize("NFC", path).casefold())` for the full slash-separated relative path, including extension. Two distinct authored paths with the same key are fatal, regardless of host filesystem behavior or record IDs. Do not rename, merge, or select a winner automatically. Content hashing does not use this path normalization.

Generated packets must capture content, not merely mutable paths: for each included revision, store its complete LF-normalized Markdown text including its revision line, plus `record_id`, `revision_id`, `path_at_capture`, and `access_at_capture`. Store a packet manifest containing sorted exact revision references, requested root references, outgoing references with resolution status, caveats and exclusions. Sort references lexicographically by decoded ID then digest; do not inject build times or absolute paths into deterministic content. Packet identity is `sha256:` plus SHA-256 of UTF-8 JSON manifest serialized with `ensure_ascii=False`, `sort_keys=True`, `separators=(",", ":")`, no final LF, excluding only the top-level `packet_id` key. Embed snapshots under manifest `snapshots` as a list of the objects above ordered by exact reference; the `content` string is JSON-escaped Markdown. Other manifest keys are `roots` (sorted revision-reference strings), `references` (objects with `from`, `relation`, `to`, `status`, sorted by those first three strings), `caveats` and `exclusions` (sorted strings). Reference `status` is `resolved`, `missing`, or `excluded`; reviewed references use relation label `reviewed_revisions` in this manifest only. This defines one reproducible packet representation without requiring a tool yet.

The manifest has exactly those six keys: `packet_id`, `snapshots`, `roots`, `references`, `caveats`, `exclusions`. Each snapshot has exactly `record_id`, `revision_id`, `path_at_capture`, `access_at_capture`, `content`; all are strings. Each reference object has exactly the four keys above, all strings; `from` and `to` are exact revision references. All lists are duplicate-free. `roots` names requested revisions explicitly, never implied latest versions. `references` includes every outgoing relation/reviewed reference from captured records, recursively expanding permitted exact targets; `missing` covers missing/stale revisions with the specific error in `caveats`, and `excluded` covers access denial. These manifest objects are JSON derived artifacts, not an exception permitting nested authored frontmatter.

Verify each snapshot's parsed ID and computed revision before resolving it; identical ID/revision snapshots with unequal normalized content are corruption, never last-write-wins. Archive packets immutably by packet digest under the generated output root; never overwrite an old packet with a rebuild. An exact reference resolves from matching current authored content or a verified permitted packet snapshot. If only a different current revision exists and no exact snapshot exists, return `stale_revision`; if the identity is absent everywhere, return `missing_record`; if access prevents resolution, return `excluded_access`. Report the requested ID/revision, originating file/field and cause; never substitute current content. Snapshot capture does not grant rights: local packets admit only `shareable`/`local_only`, never `restricted`/`unknown`; current known restrictions also block reuse of a previously permissive snapshot. Never embed forbidden content in exclusions or diagnostics.

Partial exploratory packets may record unresolved/excluded outgoing references with caveats; they cannot label the dependency chain complete or validated. An unresolved/excluded requested root fails packet creation. A strict evidence/approval packet fails on any unresolved required dependency. Historical content may remain exactly resolvable while its approval is stale relative to the current chain: when any reviewed/transitive dependency no longer matches current authored revisions, mark the derived approval/view stale and block current `validated_edge` use. Do not rewrite immutable past packets or silently mutate authored approval fields. Rebuild a new view/packet and require new human review for a changed chain. Presence of metadata cannot authenticate the approver.

### Canonical synthetic record and rejection cases

The following fenced content is one complete synthetic concept record. Copy only the fence contents, with one LF after the final period. Its expected revision is `sha256:d908cab9fd6e4faa68fdeb17ba5f9a56a7f8471857752f7b14b44ce8cba296e7`.

```text
---
schema_version: "1"
record_id: "concept-00000000-0000-4000-8000-000000000001"
record_type: "concept"
revision_id: "sha256:d908cab9fd6e4faa68fdeb17ba5f9a56a7f8471857752f7b14b44ce8cba296e7"
title: "Synthetic clock"
status: "draft"
created_at: "2026-10-21T00:00:00Z"
updated_at: "2026-10-21T00:00:00Z"
curator: "synthetic-author"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthetic example; permitted for sharing."
scope: "Synthetic documentation only."
limitations: ["No empirical evidence."]
unknowns: []
relations: []
definition: "Earliest usable information time."
assumptions: ["Clocks are declared."]
exclusions: ["No trading conclusion."]
---
# Synthetic clock

Documentation example only.
```

These are required future diagnostics, not claims that a validator exists:

| Negative input | Required diagnosis |
|---|---|
| `time:` followed by `  event: "x"`, or `units: {"price": "USD"}` | File/line/key: nested/unsupported value syntax; never flatten it. |
| `title: &name "x"`, `title: *name`, `title: !tag "x"`, `title: \|`, or repeated `title` lines | File/line/key: forbidden syntax or duplicate key, not permissive YAML interpretation. |
| Two authored files copy the canonical `record_id` above | Both paths and ID: duplicate identity, even if hashes agree. |
| `Data/Clock.md` and `data/clock.md`; `Data/Caf\u00e9.md` and `Data/Cafe\u0301.md` (escapes here denote Unicode code points) | Both paths and normalized key: ambiguous collision; no winner. |
| Body edit without revision update; malformed digest; reference to missing old revision | File/ID/field: revision mismatch, invalid digest, or `stale_revision`, respectively. |
| Own ID in `relations`; two new revisions mutually pin each other | Source/target reference: prohibited self-reference or revision dependency cycle. |
