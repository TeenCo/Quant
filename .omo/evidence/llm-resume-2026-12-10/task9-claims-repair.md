# Task 9 claims repair — st_01a261c4

The exact comparison formerly at `Research/Machine Learning/Machine learning.md:3` is preserved verbatim at line 5, labeled **Unverified lead (not a finding)**. The overview linked validation guidance, not comparative evidence for the three dataset properties.

Additional scoped edits: `Mathematics/Probability.md` (frequency of iid-Gaussian violations, no claim-specific support); `Machine Learning/Unsupervised learning and regimes.md` (frequency of full-sample centroid use, no survey or supporting citation; the separate look-ahead explanation remains); `Econometrics/Volatility models.md` (volatility clustering and spread/impact dependence on volatility; linked forecast methods and portfolio risk-scaling discussion do not document these broad assertions at the point of use). No similarly clear candidate was identified by the focused wording scan in Economics. No theorem was changed or evidence added.

The scan was bounded, not a complete evidence audit. Further candidates surfaced in `Statistics.md:3` (typical data properties), `Calculus and optimization.md:40` (relative dominance of estimation error), `Causal inference.md:22` (frequency of announcement anticipation; linked Athey–Imbens note discusses design, not frequency), and `Reinforcement learning.md:30` (usual market simulation practice). These were not repaired in this pass.

Observed CLI results from the remediation worktree (`python -B -X utf8 ../../quant/.omo/evidence/llm-resume-2026-12-10/task9-claims-run.py`):

- PRESERVED: Machine learning (8 original links), Probability (10), Unsupervised learning and regimes (4), Volatility models (9); comparison against HEAD plus inherited migration additions confirmed the expected wording deltas. The initial Git diff independently showed only movement and labeling of the exact ML sentence.
- NAVIGATION: 39 overviews and 58 typed notes statically reachable from `index.md`; 58 inventory-allocated bidirectional routes.
- NEGATIVE CONTROL: in-memory removal of the return from `Records/Econometrics/concept-0eed3a15-af55-455e-b179-688f66c06985.md` to `Econometrics/Break alarms and real-time adaptation.md` was detected with the original forward link intact.
- NATIVE STRICT: exit 1, `valid: false`, zero returned records; the fresh `task9-claims-validation.json` reports global inventory diagnostics (folder fields and missing Markets rows), not the historic NameError. A clean global inventory is the missing prerequisite for this run. No live Obsidian, staging, commits, or edits to Records, CSV, or product code.
