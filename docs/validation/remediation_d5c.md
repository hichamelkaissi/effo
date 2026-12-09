# Phase 1.2d.5c — Temporal and scientific record integrity

Baseline: reconstructed Alpha 10 through D5b; 303 passed, 35 skipped. Final: 320 passed, 35 skipped, 627 warnings (2.76 s), Python module invocation of pytest. SHACL and Java reasoning not executed locally. No ontology axioms or scope classifications changed.

## Findings and fixes

- D5C-01: Standalone temporal endpoints and untyped subjects of endpoint-specific or extent-specific properties escaped discovery. Validate all discovered endpoints, including lexical forms and consistent datatype domains, and all discovered extents. Detached valid endpoints remain permitted. Unknown/unbounded standalone endpoints have no inferred actual comparison domain; the date domain is used only for field validation where no literal exists.
- D5C-02: Availability records could escape complete graph validation. Discover explicit records, property subjects and linked targets. Require named audience, valid instant or unqualified time, named evidence and explicitly typed source versions for linked records. Query mode preserves Indeterminate for missing evidence; malformed supplied values are rejected. Validate cutoff lexical form even with no matching records. Validate linked records before audience filtering.
- D5C-03: Scientific role validation could skip malformed legacy or untyped records outside the specialised role profile. Discover all role-specific property subjects and enforce basic type, content, role and context structure before specialised checks. Existing legacy role IRIs remain allowed in the basic profile; no new role semantics are inferred.

## Acceptance evidence

17 new Python cases in tests/test_remediation_d5c.py; full regression suite passed for executable tests. See competency-ledger.json for CQ-03, CQ-05, CQ-26, CQ-71 and CQ-75 mappings. Relevant original requirements TMP-01, TMP-02, TMP-04, SCI-02 and QA-03; partial evidence only. Source: docs/specifications/requirements.md and architecture_decisions.md (ADR-04), existing validators and fixtures.

## Remaining work

Historical revision selection algorithm unchanged; full correction-chain validation, cross-domain time comparisons, full proof artefacts, model applicability and mathematical acceptance conditions remain outstanding. No requirement certification, formal CI confirmation or release approval claimed. No additional books used. No new SHACL constraints; complete CI still required. The initial bare pytest invocation failed collection because of environment import-path differences; python -m pytest reproduced the baseline and final results.
