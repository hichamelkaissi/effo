# Phase 3.2a — Microeconomics ontology alpha

Status: **new scoped profile / NOT a stable release**. Does not change Phase 2 canonical sources, module locks, root imports or past acceptance evidence.

## Model-dependence is a hard invariant

A theorem, behaviour, equilibrium, or demand construction is never a universal claim. Every microeconomic problem, correspondence, production technology, cost mapping, equilibrium condition, prediction and theoretical result explicitly identifies its `ModelSpecification`. An `AssumptionAssessment` identifies the *model*, *proposition*, *source version* and *disposition* (`adopted`, `rejected`, `undecided`). A single proposition may be adopted in one model and rejected in another: **this is not an ontology inconsistency**. An assessment is not a statement that an agent actually follows the axiom. Missing assessments are not automatically treated as rejected. The three-valued disposition records editorial model inclusion, not Kleene logical truth.

The core `PreferenceRelationRecord`, `UtilityRepresentation`, `DecisionSituation`, `ObservedChoiceRecord`, `ScientificRoleAssignment`, and `ModelSpecification` retain their identities; no duplicate specialised equivalents are created. `DemandCorrespondenceDescription` is not `ObservedChoiceRecord`. Utility is not compulsory, and a demand relation need not be single-valued. Neither consumer rationality, maximisation, budget linearity, perfect competition, convexity, monotonicity nor equilibrium existence are asserted as universally applicable.

SHACL validates *records supplied as complete for this profile*. OWL open-world semantics cannot infer falsehood from absence. Higher-order statements (completeness, transitivity, convexity across arbitrary bundle sets, optimisation, correspondence value computation, existence) require an external solver/theorem checker and explicit applicability assumptions, not OWL or SHACL alone. In particular, `sh:sparql` checks assume SHACL Advanced Features support. Keep the OWL schema authoritative, even if projecting to Neo4j.

## Direct source anchors

- Mas-Colell, Whinston & Green (1995), *Microeconomic Theory*: graduate foundations of preferences, choices and demand. The uploaded DJVU will need page/section verification before any exact theorem claims are certified.
- Jehle & Reny (2011), *Advanced Microeconomic Theory*, 3rd ed., Chapter 1 §§1.1–1.4 (consumption set, feasibility, preferences, utility, duality); Chapter 3 (technology and cost); Chapters 4–5 (partial/general equilibrium); especially §1.2 for completeness, transitivity, continuity, non-satiation and convexity as separately imposed assumptions.
- Varian (1992), *Microeconomic Analysis*, 3rd ed., Chapters 1–6 (technology, profit, cost and duality); 7–9 (consumer theory and demand); 13 and 17–18 (market/general equilibrium).

These books are reference materials, not redistribution assets. The package does **not** include them or extract extensive copyrighted content.

## Coverage status

- DOM-01-R01: scoped choice and demand *representation* with adversarial checks implemented; numerical optimisation deferred.
- DOM-01-R02: production-set and cost mapping representation implemented; computational economics deferred.
- DOM-01-R03: scoped equilibrium description implemented; existence, uniqueness, welfare theorems and numeric clearing deferred.

## Acceptance / limits

New ontology remains an **opt-in, standalone specialist module** until independent review and a separately approved root/import update. Its local tests are an alpha acceptance profile, not proof of logical conservativity, correct theorem modelling, complete OWL 2 DL compliance, or a rerun of OWL reasoner controls. Requires advanced SHACL evaluation and full GitHub Actions integration for certification. Do not change Phase 2 baselines or inflate Phase 2 pass counts.
