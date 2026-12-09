# E4b: Scientific components, contextual roles and applicability integrity

Baseline: Alpha 10 through E4a. Production ontology, SHACL, predicate registry and OWL control inventory unchanged. Scope: additional partial evidence for SCI-01, SCI-02 and CTX-03; no scope reclassification or release approval.

## Changes

- E4B-01: a specification component previously needed only a named IRI. Require explicit typing as InformationContent or a subclass found via the shipped ontology's named subclass graph. Do not trust subclass declarations supplied by instance data. This is a bounded explicit record profile, not arbitrary OWL class reasoning or mathematical type checking. External classes require a future trusted extension mechanism. MathematicalExpressionRecord and other existing content subclasses remain supported.
- E4B-02: add contextual_roles(g, context, role), returning an immutable set of explicit (role assignment, proposition) pairs in a validated scientific graph. Do not inherit roles across specifications or from a specification to a result. Necessary and sufficient conditions are distinct record roles, not independently verified logical properties. Empty retrieval means no matching record, not proof of no assumptions. No truth or proof projection; graph unchanged.
- E4B-03: validate every explicitly supplied applicability context, whether linked to an approved assertion, provisional proposition or detached typed context. Require named explicitly typed proposition and context, a single supplied context and exactly one permitted qualification state. Missing applicability on provisional propositions remains permitted. Specified, Unknown and NotApplicable remain distinct; this does not decide if any real situation satisfies a condition.

## Evidence

Local baseline: 350 passed, 35 skipped. After changes and 24 new regression cases: 374 passed, 35 skipped, 627 warnings, 4.54 s, from `python -m pytest -q --disable-warnings --junitxml=/tmp/e4b-results.xml`. Controls cover valid content subclasses, missing/wrong/forged types, literal and blank-node identities, context-local assumption/hypothesis retrieval, separate result conditions, invalid retrieval inputs, valid applicability states and seven malformed qualification cases. The requirement audit is rerun against this JUnit after the ledger update. PySHACL and HermiT not executed locally. Expected CI count 409 Python/SHACL cases and unchanged 66 OWL PASS entries; verify actual execution.

## Residual scope

No dedicated proof artefact or theorem dependency graph is added, and no applicability calculus, theorem prover, scientific equivalence or empirical validation is implemented. SCI-02 still requires full review of component and proof/method linkage; SCI-04/05 retain their original later-stage scope. Explicit applicability profile checks are procedural only in this increment; no new SHACL shape coverage is claimed. Source schema class closure is cached per process and not intended for hot-reloading schemas. Complete requirement certification remains outstanding.
