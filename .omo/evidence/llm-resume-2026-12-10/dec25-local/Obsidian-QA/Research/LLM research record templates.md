# LLM Research Record Templates

Four compact example groups follow: concept/method, source/source revision, claim, and evidence assessment. Each fenced block is a complete schema-version-1 record with a distinct type-prefixed ID and revision digest. The linked synthetic source chain pins exact revisions. For real records, allocate persistent UUIDv4 IDs, finalize targets before references, and recompute `revision_id` after every content or metadata change as specified in [[LLM research library schema]].

These are synthetic examples only; no source text, measured result, or permission claim is reproduced. `origin` records provenance, not truth. A citation is not support; evidence grade is scoped to the named claim, and grade, recency, and novelty remain separate. Preserve locators and review depth; link and summarize copyrighted material rather than copying it.

## Concept and method

```text
---
schema_version: "1"
record_id: "concept-00000000-0000-4000-8000-000000000001"
record_type: "concept"
revision_id: "sha256:7f97f797d476e29cb6f844e072a954d529acdfb67cb7aed77e017efc07709b3b"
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

Synthetic example.
```

```text
---
schema_version: "1"
record_id: "method-00000000-0000-4000-8000-000000000025"
record_type: "method"
title: "Chronological forecast evaluation"
status: "draft"
created_at: "2026-10-21T00:00:00Z"
updated_at: "2026-10-21T00:00:00Z"
curator: "synthetic-author"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthetic example; permitted for sharing."
scope: "Synthetic forecast evaluation only."
limitations: ["No empirical result."]
unknowns: ["implementation_locator|not_applicable|No implementation is supplied; this is a method description only."]
relations: []
objective: "Estimate forecast error on later, unseen intervals."
inputs: ["Ordered observations with declared availability times."]
outputs: ["Out-of-time error and uncertainty."]
assumptions: ["Splits respect deployment chronology."]
steps: ["Set estimand and cutoff.", "Freeze chronological splits.", "Compare with a pre-specified baseline."]
applicability: "Forecast evaluation under chronological deployment."
failure_modes: ["Split leakage.", "Repeated tuning against holdout."]
validation_checks: ["Audit feature availability.", "Preserve trial and exposure history."]
implementation_locator: "not_applicable"
revision_id: "sha256:bcc5dc9ca6ada2fc621bcd19701d226f2c428f531055492fc975ebbfbb38b1c1"
---
# Chronological forecast evaluation

Synthetic example.
```

## Source and source revision

```text
---
schema_version: "1"
status: "draft"
created_at: "2026-10-21T00:00:00Z"
updated_at: "2026-10-21T00:00:00Z"
curator: "synthetic-author"
access: "shareable"
rights_basis: "Original synthetic examples; permitted for sharing."
scope: "Synthetic documentation only."
limitations: ["No empirical market observation."]
unknowns: []
relations: []
record_id: "source-00000000-0000-4000-8000-000000000021"
record_type: "source"
title: "Synthetic endpoint guide"
origin: "web_source"
authors: ["Example Provider"]
source_kind: "vendor documentation"
original_locator: "https://example.invalid/endpoint"
publication_info: "Synthetic version 1, 2026-10-21."
revision_id: "sha256:34807acc6c3a3f996da5dd9d66025b7ea0aad9e49c79506081459ae8c0fb0a86"
---
# Synthetic endpoint guide

Synthetic example.
```

```text
---
schema_version: "1"
status: "draft"
created_at: "2026-10-21T00:00:00Z"
updated_at: "2026-10-21T00:00:00Z"
curator: "synthetic-author"
access: "shareable"
rights_basis: "Original synthetic examples; permitted for sharing."
scope: "Synthetic documentation only."
limitations: ["No empirical market observation."]
unknowns: ["asset_reference|not_applicable|No local copy is included; retain only the locator."]
relations: ["version_of|source-00000000-0000-4000-8000-000000000021@sha256:34807acc6c3a3f996da5dd9d66025b7ea0aad9e49c79506081459ae8c0fb0a86"]
record_id: "source_revision-00000000-0000-4000-8000-000000000022"
record_type: "source_revision"
title: "Synthetic endpoint guide v1"
origin: "web_source"
original_version: "Synthetic version 1"
retrieved_at: "2026-10-21T00:00:00Z"
locator: "Endpoint schema section"
review_depth: "excerpt"
asset_reference: "not_applicable"
access_limitations: ["No source text copied."]
revision_id: "sha256:36f4f07bf91a5119c3c066124cedb89410fa73cc95354e34915123d66aa88cdd"
---
# Synthetic endpoint guide v1

Synthetic example.
```

## Claim

```text
---
schema_version: "1"
status: "draft"
created_at: "2026-10-21T00:00:00Z"
updated_at: "2026-10-21T00:00:00Z"
curator: "synthetic-author"
access: "shareable"
rights_basis: "Original synthetic examples; permitted for sharing."
scope: "Synthetic documentation only."
limitations: ["No empirical market observation."]
unknowns: []
relations: ["cites|source_revision-00000000-0000-4000-8000-000000000022@sha256:36f4f07bf91a5119c3c066124cedb89410fa73cc95354e34915123d66aa88cdd"]
record_id: "claim-00000000-0000-4000-8000-000000000023"
record_type: "claim"
title: "Documented endpoint fields"
origin: "web_source"
statement: "The documented endpoint schema names publication-time and receipt-time fields."
population: "The endpoint schema in the reviewed source revision."
sample_scope: "Documentation only; no observations assessed."
conditions: ["Applies only to the named endpoint version."]
measurable_meaning: "Both field names appear in that schema."
claim_state: "reported"
revision_id: "sha256:432df93bb59d71bcbc8f76341d628c881161997ad125ef46aecac1fe808070cc"
---
# Documented endpoint fields

Synthetic example.
```

## Scoped evidence assessment

```text
---
schema_version: "1"
status: "draft"
created_at: "2026-10-21T00:00:00Z"
updated_at: "2026-10-21T00:00:00Z"
curator: "synthetic-author"
access: "shareable"
rights_basis: "Original synthetic examples; permitted for sharing."
scope: "Synthetic documentation only."
limitations: ["No empirical market observation."]
unknowns: []
relations: ["assesses|claim-00000000-0000-4000-8000-000000000023@sha256:432df93bb59d71bcbc8f76341d628c881161997ad125ef46aecac1fe808070cc", "based_on|source_revision-00000000-0000-4000-8000-000000000022@sha256:36f4f07bf91a5119c3c066124cedb89410fa73cc95354e34915123d66aa88cdd", "supports|claim-00000000-0000-4000-8000-000000000023@sha256:432df93bb59d71bcbc8f76341d628c881161997ad125ef46aecac1fe808070cc"]
record_id: "evidence_assessment-00000000-0000-4000-8000-000000000024"
record_type: "evidence_assessment"
title: "Assessment of documented endpoint fields"
origin: "record_synthesis"
assessment_state: "assessed"
assessment_relation: "supports"
assessor: "synthetic-reviewer"
assessed_at: "2026-10-21T00:00:00Z"
locator: "Endpoint schema section"
review_depth: "excerpt"
evidence_grade: "5"
rubric_version: "Source grading 1-10, reviewed 2026-10-21"
rationale: "Vendor documentation supports what its schema declares, not historical completeness or utility."
recency: "Version dated 2026-10-21; current applicability requires review."
novelty: "Not assessed; separate from grade."
evidence_dependence: "One provider document; no independent corroboration."
revision_id: "sha256:a8e9e906c607b3c4ef0317a71cd4e911ec915e24a80e1465651a959f4692981a"
---
# Assessment of documented endpoint fields

Synthetic example.
```

The assessment is for this exact claim revision, based on this reviewed source revision. Grade 5 is illustrative evidence strength, not probability or alpha. `reports`, `refutes`, and `limits` are alternative assessment directions with the same claim-scoped requirements; a citation alone never implies support.

An assessment without `assesses`, any record without `origin`, and a grade used as recency (for example `evidence_grade: "recent"`) are invalid under the schema. Recency and novelty are separate fields; unknowns require a reason.
