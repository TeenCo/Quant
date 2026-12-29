# Independent Markets caveat QA — st_01a2623c

**PASS:** Four standalone caveats match their authored source notes, all eight typed files have valid current digests, and all four dependent hypotheses pin the current method exactly. Independent native strict scan: **266 records, 0 diagnostics**. The eight recomputed digests also match `markets-caveats-strict.json`. No product edits, staging, provider access, or raw-data reads.

## manualQa

### surfaceEvidence

All invocations below are **Q**: `python -B .omo/evidence/llm-resume-2026-12-10/markets-caveats-independent-probe.py`, run from `C:/Users/Dell/Desktop/quant` against `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation/Research`. Criteria refer to the four rows of **Live caveat comparison** in `markets-registration-independent.md`.

| Scenario | Criterion | Surface | Exact invocation | Verdict | artifactRefs |
|---|---|---|---|---|---|
| EX | Execution costs caveat and exact method pin | Authored Markdown, typed frontmatter and native strict scan | Q | PASS | O, P |
| MS | Microstructure caveat and exact method pin | Authored Markdown, typed frontmatter and native strict scan | Q | PASS | O, P |
| OB | Order-book reconstruction caveat and exact method pin | Authored Markdown, typed frontmatter and native strict scan | Q | PASS | O, P |
| OF | Order-flow caveat and exact method pin | Authored Markdown, typed frontmatter and native strict scan | Q | PASS | O, P |

### adversarialCases

| Scenario | Criterion | Adversarial class | Expected behavior | Verdict | artifactRefs |
|---|---|---|---|---|---|
| EX-old | EX exact method pin | Historical digest on current method ID | Reject with `stale_revision` on EX hypothesis `relations` | PASS | O, P, H |
| MS-old | MS exact method pin | Historical digest on current method ID | Reject with `stale_revision` on MS hypothesis `relations` | PASS | O, P, H |
| OB-old | OB exact method pin | Historical digest on current method ID | Reject with `stale_revision` on OB hypothesis `relations` | PASS | O, P, H |
| OF-old | OF exact method pin | Historical digest on current method ID | Reject with `stale_revision` on OF hypothesis `relations` | PASS | O, P, H |

### artifactRefs

| ID | Kind | Description | Path (relative to this directory) |
|---|---|---|---|
| O | Recorded observation | Live method text, verified file identities and digests, and observed diagnostics | `markets-caveats-independent.md` (below) |
| P | Executed probe | Reads and checks eight files; overlays each historical pin in memory and runs native strict validation | `markets-caveats-independent-probe.py` |
| H | Historical strict JSON | Pre-remediation method digests used in the four controls | `markets-registration-strict.json` |

### Recorded observations (O)

Each quote is a standalone entry in the typed method's `steps`, checked against the named original section. The execution-cost method also retains size/state stress and warns that small-size fits may not transfer.

| Scenario | Original authored section | Observed typed method step |
|---|---|---|
| EX | Execution costs and market impact.md:42, Impact curve and capacity sensitivity | “Treat linear, square-root and transient impact as competing models; stress extrapolation for crowding and changes in market response.” |
| MS | Market microstructure.md:30, Queue and adverse-selection tradeoff | “A passive order can be most likely to fill when the market moves against it; evaluate adverse markout conditional on fill.” |
| OB | Order book data and event-time reconstruction.md:41, Latency alignment | “Report a latency interval if clock synchronization uncertainty is comparable to the forecast horizon.” |
| OF | Order flow and event models.md:13, Practical fit/evaluation checklist | “Check parameter stability across out-of-sample windows as well as chronological holdout calibration.” The preceding step restricts fitting to training windows. |

Files below are `Research/Records/Markets/<ID>.md`. Digests omit the common `sha256:` prefix. Each hypothesis's `uses` relation names the corresponding method ID and the full method digest shown.

| Scenario | Method ID and current digest | Hypothesis ID and current digest | Rejected historical method digest |
|---|---|---|---|
| EX | `method-d64beaec-5878-442e-bfd1-0e74d3a0022e` `90d6ef577067789a3a20d1aab1c31a5c2864f84d4506e8371756c3a47f39550d` | `hypothesis-f8f9d4a0-f91a-44f3-9fca-87b9139b74a5` `655d6ceb15056a3048c18d56cd8cfff34f34cd661f1284743122919374f4f7a1` | `d40c6a58a9358220d0f04e21cc0cef4221f4a22afe290bbd47b9033a97dc7af5` |
| MS | `method-895d8fe3-c5c5-4bf3-8133-3a7724e2410a` `6feffccda3c07fef954247d65679941248fc1f95294e5bab0b38ac7c53789927` | `hypothesis-ca0ba6f9-37ef-45c9-a4d5-110087114f29` `8dc06767076629fe0ea81f99ec161794b9409637ff58f29b4e8c73847e802aa9` | `41ddf8329acb5b9c2977ba597861bcb0b45854c6020f37fe5558e58876923785` |
| OB | `method-85316cff-ee43-44dc-af81-02b6474047be` `9490a90e21f3f12f532f0ce514fa0907de477eaea4fb2aa8ef3026e9f1c14a64` | `hypothesis-9ef8aaef-4b56-49e6-80b7-66c2e98630ed` `21ac21e9f69a386a0fa68042430ff7ff0b6d70cce2dba08077c21352d2fe1b8f` | `31d6c16e8778b58c0bf7c0a8e75ad716b481dbfb9488a0331dd9ca338d928405` |
| OF | `method-977e3a0f-673e-4752-b545-47f0de2bec3a` `9858bdf5cf24990302a027f239a9135f410994aafaaccd71cc6588fb87add1c8` | `hypothesis-6a3e07f5-41ea-40a8-8776-56f56b39a801` `a860d080b1a7be1f4d5de24dc44a0e4937ebef11afe27d46a0050db2c539d664` | `388fe3e407fb6d313fe0b7cac60890e5c91d8160e11786b376e5ca595c671ace` |

For each control, the probe changed only the method pin and the hypothesis's own recalculated revision in the in-memory input. Each separate native scan emitted exactly one finding: `relations: stale_revision: unresolved <method-ID>@sha256:<historical-digest>` at that hypothesis path. There was no self-digest finding.
