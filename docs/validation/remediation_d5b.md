# D5b: identity and epistemic boundaries

Baseline: latest uploaded repository plus subsequent packages through D5a; ontology alpha.10 unchanged. Original draft scope and acceptance conditions unchanged.

## Defect and fix

`validate_expressions.validate` formerly discovered propositions solely by explicit type. A subject with `hasExpression` and no Proposition type escaped proposition checks, including cardinality and expression traversal. Discovery now includes subjects of that property and requires explicit Proposition type. This is an explicit-record constraint, not a new OWL disjointness axiom. Three negative controls cover deletion and disconnected records with existing or missing expressions.

## Acceptance evidence

- CQ-72 / CTX-03, CTX-06, QA-11: `test_four_record_cases` checks positive affirmation, denial of positive content, affirmation of explicit NotExpression with an ordered RDF operand list, and an unrelated empty lookup. Graph stays unchanged; no positive or negative base fact is materialised. This is not an OWL entailment test.
- CQ-22 / SEM-03: `test_same_label_does_not_merge_explicit_records` preserves both named nodes with identical labels. Different IRIs alone do not establish semantic inequality.
- CQ-21 / SEM-01, SEM-02: new formal probes check carrier/event non-identity entailment and permitted Event/Process overlap. These do not supply full identity/dependency criteria or loan semantics.
- `EpistemicBoundaries.java`, invoked by `Validate.java`, imports the actual production closure into an isolated fixture. It checks profile and consistency, positive record links, absence of positive and negative rating entailments, no automatic equality or inequality of same-label entities, no automatic equality of carrier/event or positive/negative propositions, no automatic redirection of denial to negative proposition, and satisfiability of Event/Process intersection. The OWL fixture represents a typed NotExpression but does not encode its RDF operand list; the Python fixture tests that syntax. No proof of general non-entailment is claimed.

## Execution

Local `python -m pytest -q`: 303 passed, 35 skipped, 627 warnings in 2.63s. Five additional passing tests. The skipped SHACL tests require the CI environment. Java checks were not compiled or executed locally (Maven unavailable). No claim of CI success or full requirement certification. No ontology axioms changed. No new reference books used.

## Residual work

Full identity criteria, verified external identifier reconciliation, approved-record SHACL execution, and formal testing of complete expression encoding remain open. No automatic equality, inequality, fact projection, or closed-world truth assignment is introduced. Review and execute both CI jobs before release.
