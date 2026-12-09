# EFFO Phase 3.2b — Microeconomic theory and mathematical semantics

Status: **alpha / bounded acceptance**, not a certified OWL 2 DL reasoner pass.

## Engineering contract

This increment extends, and does not replace, Phase 3.2a. Keep `ontology/domains/microeconomics/microeconomics.ttl` and its SHACL file unchanged. New module `microeconomics-theory.ttl` imports the Phase 3.2a module. Ontology terms distinguish theoretical descriptions from observations. A preference record neither entails rationality axioms nor automatically guarantees a utility function. Equations and theorem conclusions are represented as model-indexed *propositions*, not universally asserted RDF facts.

### Primary references used for conceptual alignment

- Mas-Colell, Whinston and Green (1995), *Microeconomic Theory*: consumer preference and choice; maximisation, duality and welfare; check against preferred model hypotheses. Digital copy supplied in DJVU.
- Jehle and Reny (2011), *Advanced Microeconomic Theory*, 3rd ed., Chapter 1 §§1.1–1.5 (choice primitives, preferences, utility, indirect utility/expenditure and demand); Chapter 2 §§2.1–2.4 (duality, integrability, revealed preference, uncertainty); Mathematical Appendix A2 (constrained optimisation). Source page numbers differ from PDF viewer page numbers.
- Varian (1992), *Microeconomic Analysis*, 3rd ed., Chapters 7–9 (utility/choice/demand), Chapter 6 (duality), Chapters 26–27 (mathematics and optimisation). Source page numbers refer to printed book.

Textbook *definitions, equations and conclusions* are not inserted verbatim. Source notes identify topics and locations; no book is shipped in the repository package.

## Interpretive rules

1. `PreferenceAxiomProfile` is a collection of model-scoped `AssumptionAssessment` records. Missing axiom assessments are *unknown*, not false.
2. `UtilityRepresentationDescription` documents a representation under a named model, without globally claiming existence, continuity or cardinal utility.
3. `OptimisationProblemDescription` specifies a feasible set, objective and proposition without claiming a maximiser exists or is unique.
4. `OptimalityConditionDescription` labels a condition *necessary*, *sufficient* or *necessary-and-sufficient* only in the relevant mathematical scope; its mathematical validity still needs independent proof.
5. `DemandDualityDescription` links two optimisation problems in **the same** model; a duality assertion needs its own premises, not universal axioms.
6. A `ConditionalTheoremApplication` links an existing `MicroeconomicResult`, one or more assessed premises, a conclusion and a separate `TheoryApplicabilityAssessment`. A *supported* status requires all cited premises to be explicitly **adopted**; this is a necessary data gate, **not a mathematical proof** that all theorem hypotheses were captured.
7. A `refuted` or `undetermined` applicability is an acceptable representation, not an ontology inconsistency. This supports subsequent relaxed, behavioural, incomplete-preference, nonconvex or nonstandard models.

## Scope limits

No general utility-representation existence theorem, Slutsky matrix properties, Shephard/Roy identities, Kuhn–Tucker regularity conditions, convexity or Nash/Walras existence result is asserted unconditionally. Computational and theorem-specific assumption registries remain future extensions. In particular, this milestone does not encode a full symbolic theorem prover or numerical demand solver.

## Validation and installation

Extract this ZIP at repository root **after Phase 3.2a** (its files must already exist). Run:

```bash
python -m pytest -q tests/test_domain_microeconomics_theory.py
python -m pytest -q tests/test_domain_microeconomics.py
```

Full pySHACL Advanced, OWL reasoner and complete CI validation should run in the configured repository/CI environment; their outcomes must not be inferred from bounded local checks.

Commit message:

```text
feat: add Phase 3.2b model-scoped microeconomic theory semantics
```
