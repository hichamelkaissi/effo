# EFFO Phase 4.3a — Solow–Swan growth and epistemic transfer

## Sources and scope

Primary source: David Romer, *Advanced Macroeconomics*, fifth edition (2019), Chapter 1, especially §§1.2–1.4. This module represents *one formal version* of the baseline continuous-time model. It does **not** treat the assumptions, steady state, cross-country convergence, or particular saving policy as universal empirical truths. Related growth, welfare and institutional questions are deferred to later phases.

## Explicit model structure

The model uses output `Y(t)`, aggregate physical capital `K(t)`, labour `L(t)`, and labour effectiveness `A(t)`:

- `Y(t) = F(K(t), A(t)L(t))` (Romer §1.2, eq. 1.1).
- With constant returns to scale, `k(t)=K(t)/(A(t)L(t))` and `y(t)=f(k(t))` (eqs. 1.3–1.4).
- Labour and labour effectiveness grow exogenously at `n` and `g`; capital depreciates at `delta`; a fixed fraction `s` of output is invested.
- The intensive-form accumulation law is `dk/dt = s f(k) - (n + g + delta) k` (Romer §1.3, eq. 1.19).
- A candidate steady state satisfies `s f(k*) = (n+g+delta) k*`; existence, stability and comparative-static results require appropriate production and parameter restrictions. The model's no-optimisation saving rule is **not** a welfare or optimal policy prescription.

The ontology deliberately stores the mathematical expression as a *description*, not an automatically verified equation or a proof. A separate derivation assessment is necessary for a formally checked theorem.

## Model-indexing, provenance, and epistemic safeguards

`SolowSwanModel` subclasses `MacroeconomicModelCase`, so baseline Phase 4.2 model provenance and assumptions remain applicable. Production functions, dynamics, variables, parameters and balanced-growth candidates have explicit model links. Comparative-static claims subclass `MacroTheoreticalClaim` and must carry a source version, a model and a premise belonging to that model.

`SolowEmpiricalTransferAssessment` separates an in-model result from its application to actual economies. A supported transfer requires an identifiable `GuardianInferenceWarrant` and supporting `EvidenceItem`; the warrant must actually use the theoretical claim as a premise. This structural requirement does **not** verify empirical identification, source independence or causal adequacy. It merely prevents an unattributed claim of supported transfer from passing SHACL.

The synthetic positive example leaves convergence between observed countries **unresolved**, even while recording the precise theoretical claim. The sample saving-rate value is illustrative, not a Romer parameter estimate. No ranking based on citations, publication status or assumed institutional authority is permitted.

## Competency questions

1. Which model version, source, parameters, production function, assumptions and equation support a given theoretical claim?
2. Is `k` capital per effective labour or per worker, and what is the distinction?
3. Do a proposed balanced-growth candidate and a comparative-static claim belong to the same model?
4. Was a claim of cross-country empirical convergence warranted by independent evidence, or only derived from a stylised model?
5. What evidence, context and defeater would justify revising an empirical-transfer judgement?

## Validation and limits

The version-locked import profile adds one new OWL document to the 34-document Epistemic Guardian closure. `scripts/check_solow_swan_growth_profile.py` verifies immutable earlier modules, unique declarations, a closed import graph and the registry. SHACL requires provenance and cross-model consistency and blocks unsupported status escalation. Python regression tests include positive and adversarial synthetic cases. The full OWL 2 DL/HermiT and `pySHACL` checks must still be confirmed through GitHub Actions.

## Validation profile selection after architectural consolidation

The default domain SHACL document validates model-scoped provenance, coherence of supplied components, claim premises and relevant epistemic safeguards. It does **not** require every research variation to contain all equations and components of the canonical textbook example. To validate a faithful reference implementation, combine the default domain constraints with the **opt-in** `constraints/benchmarks/macroeconomics/solow-swan-benchmark.ttl` file. Existing reference tests explicitly select that profile and retain strict missing-component checks. New models, relaxed-assumption variants and hybrid theories need no changes to the OWL vocabulary merely to alter their mathematical specification. The published OWL module and its hash-locked version have not been changed.
