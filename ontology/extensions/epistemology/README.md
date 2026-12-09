# Epistemic evaluation — cross-domain extension

The epistemic evaluation extension is a **permanent component of EFFO's integrated development architecture**. It provides an explicit vocabulary for evaluating evidence and claims in context across economic and financial disciplines. It is not a separate philosophical theory imposed on every model, and it is not part of the immutable historical Alpha 11 foundation import chain.

## Scope and relationship to the foundation

EFFO's foundational [`epistemology.ttl`](../../foundations/epistemology.ttl) establishes shared epistemic concepts. This extension's [`epistemic-evaluation.ttl`](epistemic-evaluation.ttl) imports that foundation module and adds contextual evaluation concepts without changing its published ontology identity or pinned bytes.

The [integrated epistemic profile](../../profiles/effo-integrated-epistemic.ttl) imports the extension together with specialised microeconomic theory. Its local dependencies and acceptance boundaries are documented in the [integrated profile specification](../../../docs/validation/integrated-epistemic-profile.md).

## Representation commitments

- **Context-specific evaluation:** `EpistemicEvaluationContext` describes the evaluation question and may identify a `ModelSpecification`. An economic model's assumptions and the standards applied to its evidence remain distinct.
- **Evidence-bearing assessment:** `EvidenceBearingAssessment` records how particular evidence bears on a proposition in context, without turning support into truth or knowledge.
- **Evidential dependence:** `EvidenceDependenceRecord` makes possible shared sourcing explicit. Multiple reports need not represent independent confirmation.
- **Defeaters:** `DefeaterAssessment` records information that may undermine an assessment without automatically asserting the negation of its target.
- **Method reliability:** `MethodReliabilityAssessment` concerns a method in a specified task or environment, not a universal guarantee of reliability.

These terms are intended to represent **conditional theories and claims** responsibly. The applicability of a mathematical proposition depends on its registered assumptions and model-specific assessments. Satisfaction of those assumptions does not, by itself, prove the mathematical result or empirically validate the model. A claim can be logically entailed within a model, evidentially supported, disputed or untested without those statuses being conflated.

## Ontology, constraints and registry

| Resource | Role |
|---|---|
| [`epistemic-evaluation.ttl`](epistemic-evaluation.ttl) | OWL vocabulary for contextual epistemic assessment |
| [SHACL constraints](../../../constraints/extensions/epistemology/epistemic-evaluation.ttl) | Bounded record-level validation; not a test of philosophical truth |
| [Term registry](../../../registry/extensions/epistemology/epistemic-evaluation.json) | Inventory of extension vocabulary |
| [Integrated profile documentation](../../../docs/validation/integrated-epistemic-profile.md) | Versioned imports, local closure and validation limitations |
| [Philosophy and epistemology review](../../../docs/reviews/2026-12-09-philosophy-epistemology-review.md) | Original design rationale and unresolved questions |

## Boundaries

This component is an ontology for describing claims and evaluations, not a mechanism that automatically determines what is true or known. It does not make completeness, convexity, differentiability, rationality or equilibrium universal economic assumptions. The integrated development profile is not equivalent to independent, release-level OWL reasoner certification, and the historical foundation remains independently usable.
