# Phase 4.3c — Diamond overlapping-generations growth and model extensibility

**Primary source:** David Romer, *Advanced Macroeconomics*, fifth edition (2019), Chapter 2 Part B, sections 2.8–2.11. This module represents a **particular discrete-time two-period Diamond benchmark**; overlapping-generations theory is not limited to two-period lifetimes, competitive markets, CRRA preferences or absence of depreciation.

## Source-grounded benchmark

- Individuals live for two periods; young cohorts supply labour and save, while old cohorts consume wealth and accrued returns.
- Population: `L_t = (1+n)L_(t-1)`. Technology and production: `Y_t = F(K_t,A_t L_t)`; this benchmark assumes competitive factor markets and no depreciation.
- Cohort budget: `C_1,t + C_2,t+1/(1+r_t+1) = A_t w_t` (Romer eq. 2.46).
- CRRA first-order condition: `C_2,t+1/C_1,t = ((1+r_t+1)/(1+rho))^(1/theta)` (eq. 2.49). This equation by itself is not a general proof of optimality or an observation.
- Capital accumulation: `K_t+1 = (A_t w_t - C_1,t)L_t` (eq. 2.44).
- A Diamond equilibrium **may** be dynamically inefficient under specified conditions. The outcome is not universally guaranteed; multiple equilibria, instability or indeterminacy can occur with other saving and production assumptions (sections 2.10–2.11).

## Model lineage and openness

`macroeconomic-model-evolution.ttl` introduces a permanent, open-ended relation between model **specifications**, their **sources**, and **assumption/equation change records**. `EconomicModelRevision` is neither `owl:equivalentClass` nor an axiom asserting inheritance of all parent assumptions. New models can be registered directly as `ModelSpecification` or `MacroeconomicModelCase` without subclassing `SolowSwanModel`, `RamseyCassKoopmansModel` or `DiamondOverlappingGenerationsModel`. Novel family labels are permitted as new individuals of `MacroeconomicModelFamily` rather than through a closed enumeration.

The previous arbitrary `sh:maxCount 2` family restriction is removed from the Phase 4.2 SHACL shape; OWL domain modules remain byte-for-byte unchanged. Assumption operations explicitly distinguish `add`, `remove`, `relax`, `strengthen`, `replace` and `retain`, with before/after representations. Claims from the source model must be re-evaluated; they are **not** automatically valid in its descendant.

## Validation and epistemic boundaries

The 37- and 38-document additive import profiles preserve the 36 historical modules' hashes. SHACL checks source provenance, model ownership, necessary structural components for the *benchmark* Diamond subtype, and admissible statuses. Novel or relaxed variants are not forced into the benchmark subtype. Fixtures include an original model assigned to three families and an example where a benchmark assumption is relaxed; the older theorem's status remains unresolved.

Validation checks structural eligibility and consistency, **not theorem proof, empirical truth or source reliability**. Full OWL 2 DL/HermiT and pySHACL CI acceptance must be established by GitHub Actions.

## Validation profile selection after architectural consolidation

The default domain SHACL document validates model-scoped provenance, coherence of supplied components, claim premises and relevant epistemic safeguards. It does **not** require every research variation to contain all equations and components of the canonical textbook example. To validate a faithful reference implementation, combine the default domain constraints with the **opt-in** `constraints/benchmarks/macroeconomics/diamond-olg-benchmark.ttl` file. Existing reference tests explicitly select that profile and retain strict missing-component checks. New models, relaxed-assumption variants and hybrid theories need no changes to the OWL vocabulary merely to alter their mathematical specification. The published OWL module and its hash-locked version have not been changed.
