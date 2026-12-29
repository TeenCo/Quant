---
schema_version: "1"
record_id: "concept-a871a62f-4f22-4bf4-9c3d-8da79efba6d2"
record_type: "concept"
revision_id: "sha256:c3055db98261b87624618155b6e5b0daaaa8f4f88971284a5afccc10a6fbaa1d"
title: "Convexity and constrained optimality"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "Research library curator"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesized educational content; no source text reproduced."
scope: "Convex sets and functions, second-order convexity conditions, and the scope of KKT optimality for constrained quantitative objectives."
limitations: ["Mathematical optimality conditional on the stated objective and feasible set does not establish that estimated inputs are reliable or a decision profitable."]
unknowns: []
relations: []
definition: "A set C is convex when every segment joining any two points in C lies in C. A function f on a convex domain is convex when f(tx+(1-t)y) <= t f(x)+(1-t)f(y) for all domain points x,y and t in [0,1]. For a twice continuously differentiable function on an open convex domain, a positive-semidefinite Hessian throughout the domain is sufficient for convexity; positive definiteness throughout is sufficient for strict convexity. Convexity of an objective and feasible set makes every local minimum global, while strict convexity gives at most one minimizer when a minimizer exists."
assumptions: ["The Hessian test is applied on a convex domain where the required second derivatives exist; it is a sufficient global test, not a pointwise test at one candidate.", "A convex optimization problem has a convex objective for minimization and a convex feasible region; affine equalities and convex inequalities g_i(x) <= 0 preserve convex feasibility.", "KKT sufficiency applies to a convex problem with differentiable objective and constraints under an appropriate constraint qualification; Slater's condition is a common sufficient qualification for convex inequalities with affine equalities."]
exclusions: ["KKT stationarity alone does not establish global optimality for a nonconvex problem, and KKT necessity can fail without a suitable constraint qualification.", "Nonsmooth convex objectives require subgradient or other generalized optimality conditions rather than ordinary differentiable stationarity.", "Floating-point PSD checks, solver tolerances, and an apparently successful status do not prove exact feasibility or mathematical assumptions."]
---
# Convexity and constrained optimality

For a twice differentiable scalar objective, the Hessian describes local curvature. A covariance quadratic objective \(w^T\Sigma w/2\) is convex when \(\Sigma\) is positive semidefinite and strictly convex when it is positive definite. Estimated covariance matrices can be indefinite because of sampling noise or numerical construction; symmetrization, eigenvalue diagnostics, and any regularization must be documented because they alter the input problem.

For differentiable convex optimization, KKT conditions combine primal feasibility, nonnegative inequality multipliers, stationarity, and complementary slackness. Under a suitable constraint qualification such as Slater's condition, these conditions characterize global solutions. Slater requires a strictly feasible point for the inequality constraints (with equalities satisfied); it is a sufficient qualification in the standard convex setting, not an assertion that every feasible problem has such a point. At boundaries where differentiability fails, use a valid subgradient formulation and check its assumptions.

Numerical caution: PSD tolerances, scaling, ill-conditioning, and solver feasibility tolerances matter. Independently recompute objective values, constraint residuals, and relevant KKT residuals; do not infer uniqueness, feasibility, or a net market edge from solver status or rounded weights.

Original overview: [[Mathematics/Convexity and constrained optimization]]
