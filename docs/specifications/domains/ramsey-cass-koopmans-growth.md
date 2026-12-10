# EFFO Phase 4.3b — Ramsey–Cass–Koopmans growth

## Source and scope

David Romer, *Advanced Macroeconomics*, fifth edition (2019), Chapter 2, Part A, §§2.1–2.4. Baseline version is infinitely-lived households, competitive firms, exogenous labour and labour-augmenting technical growth, CRRA utility, no depreciation in this particular textbook benchmark. Not every Ramsey variant has zero depreciation.

## Conditions and epistemic interpretation

Romer’s model assumes `Y=F(K,AL)`, competitive factor pricing `r=f'(k)`, and the resource law `kdot=f(k)-c-(n+g)k`. `c` here is consumption **per effective labour**, not per person. The consumption Euler equation (2.21) is `cdot/c=(r-rho-theta*g)/theta`. The corresponding per-worker consumption growth is `(r-rho)/theta` (2.22). `theta` is CRRA curvature and `1/theta` the intertemporal elasticity of substitution for this specification; `rho-n-(1-theta)g>0` is imposed for well-defined lifetime utility in the source's setting.

The Euler equation is a *necessary* first-order optimality condition, not proof that any candidate trajectory is feasible, optimal, stable, or transversality-satisfying. A full assessment requires resource feasibility, an appropriate transversality condition and verification of relevant sufficiency assumptions. The ontology stores equation descriptions and checks *record completeness*, not symbolic calculus.

The model is deliberately distinct from Solow’s exogenous saving rule. A model family's relative explanatory power or empirical applicability cannot be inferred from publication, citation counts, mathematical elegance or asserted optimality.

## Competency questions

1. Which source/version and assumptions support a candidate Ramsey model?
2. What differs between consumption per effective worker and per worker in the Euler equation?
3. Has a model recorded feasibility and transversality, rather than only a first-order condition?
4. Is a claimed optimum actually independently checked or merely reported?
5. Can a particular theorem be transferred to observed economies without external evidence and a guardian warrant?
6. Are the dynamic equations, candidate equilibria and optimality conditions scoped to the **same model**?

## Validation

The 36-ontology profile lock preserves all prior 35 documents, checks their bytes, import closure and unique declarations; SHACL checks required source attribution, model ownership, epistemic statuses, and explicit empirical warrant. Synthetic adversarial tests challenge missing and cross-model evidence. Full `pySHACL` and Java/HermiT verification belongs to GitHub Actions.

## Validation profile selection after architectural consolidation

The default domain SHACL document validates model-scoped provenance, coherence of supplied components, claim premises and relevant epistemic safeguards. It does **not** require every research variation to contain all equations and components of the canonical textbook example. To validate a faithful reference implementation, combine the default domain constraints with the **opt-in** `constraints/benchmarks/macroeconomics/ramsey-cass-koopmans-benchmark.ttl` file. Existing reference tests explicitly select that profile and retain strict missing-component checks. New models, relaxed-assumption variants and hybrid theories need no changes to the OWL vocabulary merely to alter their mathematical specification. The published OWL module and its hash-locked version have not been changed.
