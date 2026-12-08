# Phase 1.2c.6 — Final initial competency-question batch

Baseline: user-uploaded `effo-main (1)(1).zip` with the distributed Batch V package overlaid. Reproduced 207 passed, 19 skipped, 623 warnings. No fresh live CI results were inspected. The Traceability Auditor guidance was used for the distinction between question links and executed acceptance evidence, not as a replacement for EFFO specifications.

## Implemented

- CQ-01: role retrieval independent of stance, using synthetic identifiers; loan creation and debt semantics are not implemented by this fixture.
- CQ-15: temporal exclusion of an expired proposition; not a regulatory applicability engine.
- CQ-17: one shared resource IRI with independent contextual assignments; not actual cross-domain alignment.
- CQ-47: one proposition used as assumption and hypothesis in distinct contexts; not all required epistemic categories.
- CQ-59: temporal prerequisite only; no eligibility, jurisdiction or exception evaluation.
- CQ-63: reject imports outside the local module inventory. This deliberately restricted foundation policy is not a licence or mapping review for future external imports.
- CQ-68: exact scope and requirement-question mapping integrity, with a corrupted mapping negative control. The new requirement-question inventory covers 69 requirements, including 47 foundational requirements linked to at least one partially addressed question. These are not test-level requirement coverage or passing requirement evidence.
- CQ-69: baseline module byte hashes, version IRIs and imports; reject changed bytes under unchanged version in a comparison. The Alpha 9 inventory regression intentionally binds the current module baseline. For a later approved version, retain this historical inventory and introduce a new version-specific comparison; do not silently overwrite it. Byte inequality is not proof of semantic inequality. Full version migration, changelog and environment replay remain open.
- CQ-83: `scripts/atomic_interface.py` validates the bounded ground expression profile and returns an explicit `UnsupportedAtomicView` for compound content, retaining assertion, proposition and expression identifiers. It does not fabricate an atomic triple, mutate the input graph or materialise quoted facts. The positive control returns surface subject/object, denoted predicate IRI, designator, registry version and direction, plus context references and stance/review. This is not full linked contextual recovery or an approved-record validator. The independent lossless graph export preserves the nested implication in the tested case.

CQ-35 remains OPEN. Explicit descriptive/normative classification and a welfare objective representation are absent. SCI-06 is later-scope under the draft; the foundational EPI-01 portion still needs an applicable contract. No synthetic type labels have been counted as an implementation. No scope or production ontology axioms have been changed.

## Evidence

Local `python -m pytest -q --disable-warnings`: 219 passed, 19 skipped, 623 warnings (2.00 s), up from 207 passed. All twelve new tests executed. The skipped tests require pyshacl; Maven/HermiT also cannot be executed in this local environment. No latest CI success is claimed. Ledger: 58 PARTIAL_CONTRACT, 1 OPEN, 24 DEFERRED_BY_DRAFT_SCOPE. The 26 mixed-scope child plans remain draft; parent-level partial contracts do not certify those children. G5 remains incomplete; no release gate is promoted.

## Next actions

Phase 1.2d should remediate incomplete foundational semantics and acceptance conditions, including CQ-35, explicit epistemic categories, provenance/claim non-entailment, linked context recovery and RDF ingestion fidelity. Domain-specific FIN/SCI/MOD requirements retain their original scope. Complete test-level requirement mapping and verify actual SHACL and reasoner reports before the release decision. No further books required for this batch.
