# EFFO philosophy of science and epistemology review

Status: proposed additive alpha extension; not a certification of the existing ontology.

## Sources examined

- Peter Godfrey-Smith, *Theory and Reality: An Introduction to the Philosophy of Science*, 2nd ed. (University of Chicago Press, 2021). Relevant: chapters 3–6 (confirmation, falsification, paradigms, research frameworks), 9–13 (observation, scientific realism, explanation, causality, Bayesian evidence, truth).
- Jennifer Nagel, *Knowledge: A Very Short Introduction* (Oxford University Press, 2014). Relevant: chapters 4–7 (Gettier problem, internalist/externalist justification, testimony, epistemic contextualism).

These books discuss competing philosophical positions. EFFO does not endorse any contested theory of knowledge as an OWL-global axiom. Textbook content is used for source-guided design analysis, not copied verbatim.

## Review findings against the existing repository

1. **Retain** foundational `Proposition`, `AssertionRecord`, `ScientificRoleAssignment` and `EvidenceAssessment`; they already distinguish content, assertion, role and assessment (`ontology/foundations/epistemology.ttl`).
2. **Retain** source-version provenance, `assessmentMethod`, `hasEvidence`, `assessmentConclusion` and the distinction between assessment and truth (`ontology/foundations/context.ttl`).
3. **Retain** model-scoped `AssumptionAssessment` and Phase 3.2b theorem applicability: their conditional semantics follow the right engineering direction.
4. **Add** explicit epistemic evaluation contexts: epistemic standards, query scope and model conditions may differ. *Do not conflate epistemic context with the economic model specification itself.*
5. **Add** source dependence representation: independent confirmation must not be inferred merely from the number of agreeing documents; sources may share reporting lineages.
6. **Add** defeater assessment: a plausible claim can be undercut by new evidence; recording a review as 'passed' must not entail knowledge.
7. **Add** method reliability *assessment* as context-specific, not a universal property of a parsing pipeline, reviewer, model, or information source.
8. **Avoid** automatic inferences `supported -> true`, `justified -> known`, `not falsified -> verified`, `prediction -> observation`, `model fit -> causal explanation`, or `multiple sources -> independent confirmation`.
9. **Defer** belief/knower agent psychology, formal Bayesian updating, causal theories of knowledge, competing research programmes and theory-change ontologies until there are explicit competency questions and datasets for them. These philosophical approaches must remain selectable theories, not constraints for all EFFO models.

## Proposed minimal ontology increment

`ontology/foundations/epistemic-evaluation.ttl` extends the existing `EvidenceAssessment` pattern with `EpistemicEvaluationContext`, `EvidenceBearingAssessment`, `MethodReliabilityAssessment`, `EvidenceDependenceRecord`, and `DefeaterAssessment`. It does not modify the canonical core or relabel economic theories as true/false. New SHACL constraints are bounded *record-completeness* tests, not philosophical truth tests.

## Representative competency questions

- Is this proposition an assertion in a paper, a theorem under assumptions, or an empirical observation?
- Which particular evidence and versioned source support or challenge it?
- Are ostensibly separate sources dependent on the same original report?
- Does support persist when a relevant methodological limitation or defeater is considered?
- Which question, model, assessment method and evidence standard determine the present support judgment?
- Can two justified but different assessments coexist without asserting a global contradiction?
- Does success on simulated examples justify claims about external validity? (No, not by itself.)

## Safeguards and follow-up

- Treat all new classes as optional until approved for core integration; do not add imports to the root ontology without running OWL consistency and existing validation suites.
- Ensure source lineage is recorded where possible; otherwise mark independence as unassessed rather than false.
- Scope `EvidenceAssessment` assertions by assessment question and provenance; distinguish a human's knowledge from a system's assessed claim.
- Maintain machine-checkable positive and negative fixtures.
- The use of `rdfs:domain` or `rdfs:range` is entailment-oriented, not closed-world data validation: SHACL handles record completeness separately.
- For Phase 3.2c, separate formal mathematical propositions, conditional theorem applications, simulated validation and empirical validation.

## Acceptance criteria before canonical promotion

1. OWL parsing and module import resolution, complete closure checked.
2. Full SHACL positive and negative fixtures.
3. No unintended unsatisfiable classes after HermiT/other appropriate OWL 2 DL validation.
4. Existing Phase 1–3.2b tests and acceptance evidence unchanged or explicitly migrated.
5. No source-citation claims in the ontology without traceable book/work/chapter identification.
6. Repository owners review whether new nodes belong in foundations or in a later scientific-methods domain.

This increment is *not* a claim that philosophy yields a single settled definition of knowledge, or that EFFO can automatically determine truth.
