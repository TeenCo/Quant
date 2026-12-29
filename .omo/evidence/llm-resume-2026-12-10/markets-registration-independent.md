# Independent Markets registration QA — st_01a26232

**Registration PASS. Exact standalone caveat transfer FAIL.** Read the prior `st_01a26228-manual-qa.md` and rechecked the live worktree. It described a pre-registration state; its missing-row failure is superseded by the live CSV check, not by a new strict-validator result.

## Live CSV evidence

The probe removed only physical lines 159–170 in memory, immediately following `Records/Sources/evidence_assessment-578fca2a-5426-4949-a4e8-406c108512af.md`. The remaining bytes hashed to `d2b22f56fcfad9b2f32db44625e4dec99594b5c2b0ed7235d4997364fd9b6935`, exactly the supplied baseline. Live SHA-256: `7acfed33183ef3df0ff1e73713df92008f9bedead3ee34570964c34335694b99`. All 22 original `Markets/` rows (18 workspace, four shared) were and remain `pending`. The 420 inventory paths have no exact or case-folded duplicates. Cached diff and unmerged lists were empty.

All paths below are `Records/Markets/<ID>.md`, all 12 assigned to `Records/Markets` and `pending`. Each ID matched live frontmatter and its owner's reservation; each title matched live frontmatter, and each owner-to-record and record-to-owner wiki path was present.

| Owner under `Markets/` | Exact ID | Exact title |
|---|---|---|
| Execution costs and market impact.md | `concept-3247a960-19a3-47b3-abe5-34c2fdf3e512` | Implementation shortfall and capacity |
| Same | `method-d64beaec-5878-442e-bfd1-0e74d3a0022e` | Point-in-time shortfall and capacity audit |
| Same | `hypothesis-f8f9d4a0-f91a-44f3-9fca-87b9139b74a5` | Proposed impact curve holdout comparison |
| Market microstructure.md | `concept-a97eb6b3-fba7-4244-9e34-ff267ca00dd8` | Price formation and executable liquidity |
| Same | `method-895d8fe3-c5c5-4bf3-8133-3a7724e2410a` | Queue and executable fill audit |
| Same | `hypothesis-ca0ba6f9-37ef-45c9-a4d5-110087114f29` | Proposed imbalance and executable value test |
| Order book data and event-time reconstruction.md | `concept-fe2f62c6-6cde-43d3-920e-bf39a4bb582f` | Order-book feeds and observable state |
| Same | `method-85316cff-ee43-44dc-af81-02b6474047be` | Sequence recovery and decision-clock audit |
| Same | `hypothesis-9ef8aaef-4b56-49e6-80b7-66c2e98630ed` | Proposed depth imbalance robustness test |
| Order flow and event models.md | `concept-2238e123-edfb-4e35-b23e-6042c335eba5` | Order flow and conditional event intensity |
| Same | `method-977e3a0f-673e-4752-b545-47f0de2bec3a` | Chronological event intensity evaluation |
| Same | `hypothesis-6a3e07f5-41ea-40a8-8776-56f56b39a801` | Proposed Hawkes incremental forecast test |

## Live caveat comparison

The original notes still contain the exact caveats and are reachable from every typed record. The typed chains preserve the main guardrails but do not independently carry every qualification. Keep migration acceptance pending.

| Shared chain | Preserved in typed records | Specific detail still in the original |
|---|---|---|
| Execution costs | Concept `definition` preserves signed filled/unfilled cost, fees, FX/multiplier normalization; method `steps` freeze benchmark and mark, constrain quote readiness, and separate filled and unfilled cost. Hypothesis `cost_capacity` rejects small-size extrapolation. | Original **Impact curve and capacity sensitivity** explicitly names linear, square-root and transient forms as hypotheses, and requires crowding and changed market response in extrapolation stress. The typed chain narrows this to nonlinear-vs-linear comparison and size/state sensitivity. |
| Microstructure | Concept `exclusions` rejects touch-as-fill and displayed-as-global/hidden depth; method `steps` separate fill probability and conditional markout, and cover priority, cancels and partial fills. Hypothesis separates midpoint forecast value from executable value. | Original **Queue and adverse-selection tradeoff** explicitly says a passive order may be most likely to fill when the market moves against it. The typed notes say fills can be selective and require adverse-selection modeling, but do not state that direction explicitly. |
| Order-book reconstruction | Method `steps` invalidate post-gap state until valid recovery, separate clocks, check invariants and perturb alignment; concept rejects one-feed NBBO; hypothesis excludes invalid state instead of imputing it. | Original **Latency alignment** explicitly asks for a latency interval when synchronization uncertainty is comparable to forecast horizon. Typed notes require measured bounds and conservative perturbation, but do not give that reporting trigger. |
| Order flow | Concept distinguishes conditional excitation from causation; method `steps` cover news/seasonality, training-only fits, stability, identifiability and time-rescaled residuals. Hypothesis names Poisson/self-exciting baselines and disclaims executable value. | Original **Practical fit/evaluation checklist** explicitly calls for out-of-sample parameter stability. The typed method checks stability and chronological holdout calibration but does not explicitly require checking parameter stability across out-of-sample windows. |

All methods separate acquisition, retention, analysis and redistribution rights and account for historical exits or coverage gaps. All hypotheses block unknown rights or timing, stop for missing prerequisites, and are proposed, not empirical findings. No product files edited, no patch reapplied, no staging, and no raw/provider data read. No new whole-vault strict result is claimed; the CSV hash proves the inventory delta, not the history of other files.
