# G4 — Contextually warranted composition across domains (experimental acceptance)

## Baseline and purpose

G4 builds on G1's `derive_model_results_with_trace`, G2's source-preserving generalisation pilot, and G3's Guardian distinction between an *assessment* and truth. G4 does not rewrite those components. It composes **distinct model-scoped deductions** through **explicitly adopted, target-specific transfer warrants**, even where the source and target models have different contexts. It works on unknown subject domains because it operates over abstract roles: source conclusion, destination premise, scope, model, warrant and evidence. No domain-specific transfer code is required.

Central philosophical safeguards: Nagel, *Knowledge: A Very Short Introduction*: testimony, justification and defeaters do not collapse into knowledge; Godfrey-Smith, *Theory and Reality*: models, evidence, underdetermination and explanation do not establish automatic generality beyond assumptions. "Once you see the way, you see it everywhere" is a **research aspiration**, not a logical axiom licensing untested analogies.

## Exact bridge contract (opt-in experimental namespace)

Each `urn:effo:g4:ContextualTransferBridge` record must have **exactly one** IRI for each of: `sourceApplication`, `sourceProposition`, `targetApplication`, `targetPremise`, `sourceContext`, `targetContext`, `warrant`, plus exactly `status "adopted"`. Source and target applications must have unique `e:usesSpecification` and `e:applicationContext` values and match their bridge contexts. A bridge targets a premise of an expressly nominated target `e:ScopedInferenceRule`, itself in that target model/context. The source proposition must be a **derived** `e:ScientificResult` in the **named source application**, not just a quoted source statement or any globally entailed type.

The referenced `e:GuardianInferenceWarrant` must be expressly `"supported"`, identify the **source proposition as its premise**, identify the **target premise as its conclusion**, have one evaluation context, at least one evidence item, and have **no recorded Guardian challenge**. These conditions are a conservative **release gate**, not a universal theory of epistemic warrant. Relevance, evidential dependence, identity of substantive mechanisms and scientific truth remain matters for external appraisal. No correspondence is generated merely because labels are similar.

The evaluator computes G1 consequences on a copy of the input and adds licensed **application-local premises to that copy only**, reaching a finite fixed point; returns the additional application-qualified consequences with bridge provenance and source result witnesses. It leaves the input and all EFFO ontology files unchanged, does not assert scientific truth, and does not equate model assumptions, contexts, source versions or entities.

## Why G4 is staged outside `ontology/`

The present G2 workflow pins its ontology TBox to an earlier commit. Adding a production `ontology/` module now would make G2's frozen baseline gate fail. The G4 bridge vocabulary is therefore **experimental** and used only in disposable evaluation graphs; no canonical vocabulary terms are promoted. A later separately versioned ontology release can promote a justified and verified shared transfer structure without rewriting G2's benchmark history.

## Test coverage and remaining limits

`python -m pytest -q tests/test_g4_contextual_transfer.py`

`python -m scripts.g4_contextual_transfer --input tests/fixtures/evaluation/g4_transfer_cases.ttl --output validation-results/g4-transfer.json`

Synthetic cases demonstrate multi-hop 3-model composition, absent antecedents, wrong contexts, absent/wrong warrants, undisclosed evidence, challenges, non-activation of attributed claims, and no original-graph mutation. CI must run against real G1 and G3 components with dependency installation; no blanket claim of independent new-paper competence follows. **Independent blinded external-paper semantic fidelity, bridge validity judgments, scalability and full HermiT closure remain unassessed.** Actual KG-building consumes the ontology and outputs distinct, provenance-preserving application graphs. This pilot is not a populated EFFO KG.
