# Integrated epistemic and microeconomic profile (alpha)

## Status and identity

This is a **canonical development profile**, not a retroactive change to the immutable Alpha 11 foundation release. Entry point:

`ontology/profiles/effo-integrated-epistemic.ttl`

The profile imports both `ontology/domains/microeconomics/microeconomics-theory.ttl` and `ontology/extensions/epistemology/epistemic-evaluation.ttl`, transitively including all eighteen locally pinned ontology modules. Its import closure is recorded in `docs/validation/integrated-epistemic-profile-lock.json`. The thirteen terms introduced by the epistemic module are inventoried in `registry/extensions/epistemology/epistemic-evaluation.json` (distinct from the historically pinned foundation registry).

## Formal interpretation

An assessment can be *supporting*, *undermining*, or *inconclusive* without entailing that a proposition is true or false. A model-specific theorem application is not an unconditional law. An omitted premise, an unknown applicability judgement, and a negative applicability judgement are distinct. Evidence independence is an **explicitly documented claim**, not inferred from the number of reports. A defeater is about the warrant for a claim or assessment; it is not automatically a logical negation of the claim.

- `EpistemicEvaluationContext` states the question and may link to a `ModelSpecification` via `evaluationModel`.
- `EvidenceBearingAssessment` identifies a target proposition and actual evidence in an evaluation context.
- `EvidenceDependenceRecord` identifies possibly shared sources of evidence.
- `DefeaterAssessment` can challenge an assessment without asserting the opposite proposition.
- `MethodReliabilityAssessment` is about a method under a specified evaluation context, not a global reliability ranking.

We intentionally **do not** axiomatise that a supported theory is knowledge, that a proof transfers to empirical reality, or that all microeconomic models must assume continuity, monotonicity, completeness, convexity or rationality.

## Integration / validation commands

```bash
python -m pytest -q tests/test_integrated_epistemic_profile.py tests/test_epistemic_evaluation_extension.py
python scripts/run_strict_validation.py
```

The second command requires Python 3.12 and exact dependencies from `requirements-dev.txt`. Existing GitHub Actions `foundation-validation.yml` runs it and also runs the independent OWL checker and unified-evidence aggregation. The existing OWL checker verifies the historical foundation and integrated core, **not a complete independent HermiT certification of this new eighteen-module profile**. Such a certification remains a distinct promotion gate.

## Why the foundation was not rewritten

The Alpha 11 foundation has a published five-module byte-pinned import lock. Historical acceptance tests correctly prohibit changing its module count or bytes under the same version. Promoting new foundational assertions requires a new foundation version and migration audit. The integrated development profile is directly consumable and fully reachable, while old identifiers, inventories, tests and clients remain stable.

## Source grounding

The design was motivated by *Theory and Reality*, 2nd ed. (Peter Godfrey-Smith), and *Knowledge: A Very Short Introduction* (Jennifer Nagel), with model-conditional microeconomic material from Mas-Colell, Whinston & Green, Jehle & Reny and Varian. The canonical TTL uses independently phrased definitions and does not reproduce textbook passages. Philosophical positions remain represented as possible contexts, not imposed universally.
