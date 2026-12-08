# Alpha 9 preliminary release-gate audit

Status: BLOCKED / not a release certification.

Baseline archive SHA-256: `6f79fe8f5e140abece7cbe582f50dd10c14b6f6cfe34e9db64873fcffbfdf5e5`
Specification snapshot SHA-256: `827e5fbb33d5269f08175aa84ef371fac66dafb0d97bc003df69b3e9eba6d706`

The exact distributed Alpha 9 archive was unpacked and tested; draft requirements and competency manifest were read from the earlier uploaded repository snapshot. Live GitHub was not checked. No ontology files modified. Scope approval remains pending in the source manifest.

## Gates

| Gate | Finding |
|---|---|
| G1 | Pass for tested Turtle parse/isomorphic round-trip and local import closure. |
| G2 | Blocked: no OWL 2 DL profile tool available. |
| G3 | Blocked: no OWL reasoner report. |
| G4 | Blocked: 16 SHACL cases skipped; installation attempt unsuccessful. |
| G5 | Incomplete: candidate traceability links are not executable CQ contracts. |
| G6 | Blocked: explicit triple absence is not logical non-entailment. |
| G7 | Partial: bounded mathematical and temporal tests pass; full acceptance review not done. |
| G8 | Incomplete: external mappings and interoperability not independently validated. |
| G9 | Partial: local regression reproduced; full pinned environment and external toolchain not reproduced. |
| G10 | Partial: registry tests pass; draft approval, migration and dependency/licence review remain. |

## Traceability

31 foundational requirements have candidate test links, 16 lack mapped evidence in this preliminary audit, and 22 remain later-stage. Candidate links are not a complete acceptance assessment; no requirement is certified by this audit. All 59 foundational or mixed competency questions require executable contracts; 24 are deferred by the draft scope.

## Priority remediation

1. Establish pinned SHACL and OWL API/profile checker plus DL reasoner toolchain; run positive and negative fixtures with no silent skips.
2. Review original scope decisions and approve the release profile; implement the required foundational child CQ contracts with explicit expected results and multiplicity.
3. Implement complete contextual recovery (CTX-07), multi-party occurrence and carrier/act separation acceptance fixtures (SEM-02/06/07), and explicit negation versus denial and absence tests (CTX-06).
4. Test consistency, named-class satisfiability, entailment and non-entailment on consistent fixtures; bounded signature regression (MOD-04).
5. Review standards mappings, dependency hashes/licences, version resolution and release documentation.

## Requirement ledger

| ID | Scope | Preliminary status | Candidate tests |
|---|---|---|---|
| CTX-01 | F | PARTIAL_EVIDENCE | test_foundation.py::test_context_retrieval, test_expressions.py::test_nested |
| CTX-02 | F | PARTIAL_EVIDENCE | test_foundation.py::test_context_retrieval |
| CTX-03 | F | PARTIAL_EVIDENCE | test_foundation.py::test_no_asserted_projection |
| CTX-04 | F | PARTIAL_EVIDENCE | test_temporal.py::test_unknown_and_unbounded |
| CTX-05 | F | PARTIAL_EVIDENCE | test_expressions.py::test_nested, test_expressions.py::test_reject |
| CTX-06 | F | PARTIAL_EVIDENCE | test_expressions.py::test_nested, test_foundation.py::test_context_retrieval |
| CTX-07 | F | EVIDENCE_NOT_MAPPED | - |
| EPI-01 | F | PARTIAL_EVIDENCE | test_science.py::test_science |
| EPI-02 | F | PARTIAL_EVIDENCE | test_provenance.py::test_independent_records, test_provenance.py::test_invalid |
| EPI-03 | F | PARTIAL_EVIDENCE | test_foundation.py::test_context_retrieval |
| MOD-01 | F | EVIDENCE_NOT_MAPPED | - |
| MOD-02 | F | PARTIAL_EVIDENCE | test_foundation.py::test_import_closure |
| MOD-04 | F | EVIDENCE_NOT_MAPPED | - |
| MOD-06 | F | EVIDENCE_NOT_MAPPED | - |
| PRV-01 | F | PARTIAL_EVIDENCE | test_provenance.py::test_missing, test_provenance.py::test_candidate_missing_anchor_allowed |
| PRV-02 | F | PARTIAL_EVIDENCE | test_provenance.py::test_independent_records |
| PRV-03 | F | PARTIAL_EVIDENCE | test_provenance.py::test_independent_records |
| PRV-04 | F | PARTIAL_EVIDENCE | test_provenance.py::test_original_attribution_independent_of_extraction, test_provenance.py::test_missing |
| PRV-05 | F | PARTIAL_EVIDENCE | test_provenance.py::test_same_projection_distinct_assessments |
| QA-01 | F | EVIDENCE_NOT_MAPPED | - |
| QA-02 | F | EVIDENCE_NOT_MAPPED | - |
| QA-03 | F | EVIDENCE_NOT_MAPPED | - |
| QA-04 | F | EVIDENCE_NOT_MAPPED | - |
| QA-05 | F | PARTIAL_EVIDENCE | test_foundation.py::test_registry |
| QA-06 | F | EVIDENCE_NOT_MAPPED | - |
| QA-07 | F | EVIDENCE_NOT_MAPPED | - |
| QA-08 | F | PARTIAL_EVIDENCE | test_foundation.py::test_parse_roundtrip |
| QA-09 | F | EVIDENCE_NOT_MAPPED | - |
| QA-10 | F | PARTIAL_EVIDENCE | test_provenance.py::test_missing, test_expressions.py::test_reject |
| QA-11 | F | EVIDENCE_NOT_MAPPED | - |
| RDF-01 | F | PARTIAL_EVIDENCE | test_foundation.py::test_parse_roundtrip |
| RDF-02 | F | EVIDENCE_NOT_MAPPED | - |
| RDF-04 | F | PARTIAL_EVIDENCE | test_expressions.py::test_modes, test_expressions.py::test_reject, test_expressions.py::test_digest |
| SCI-01 | F | PARTIAL_EVIDENCE | test_science.py::test_science |
| SCI-02 | F | PARTIAL_EVIDENCE | test_science.py::test_science, test_provenance.py::test_independent_records |
| SEM-01 | F | PARTIAL_EVIDENCE | test_foundation.py::test_no_asserted_projection |
| SEM-02 | F | EVIDENCE_NOT_MAPPED | - |
| SEM-03 | F | PARTIAL_EVIDENCE | test_foundation.py::test_registry |
| SEM-04 | F | PARTIAL_EVIDENCE | test_expressions.py::test_modes |
| SEM-05 | F | PARTIAL_EVIDENCE | test_temporal.py::test_unknown_and_unbounded |
| SEM-06 | F | EVIDENCE_NOT_MAPPED | - |
| SEM-07 | F | EVIDENCE_NOT_MAPPED | - |
| TMP-01 | F | PARTIAL_EVIDENCE | test_temporal.py::test_half_open |
| TMP-02 | F | PARTIAL_EVIDENCE | test_temporal.py::test_axes_separate, test_temporal.py::test_audience_snapshot |
| TMP-03 | F | PARTIAL_EVIDENCE | test_temporal.py::test_revision, test_temporal.py::test_branches_and_cycle |
| TMP-04 | F | PARTIAL_EVIDENCE | test_temporal.py::test_unknown_and_unbounded, test_temporal.py::test_imprecise_cutoff, test_temporal.py::test_offsets_and_precision |
| TMP-05 | F | PARTIAL_EVIDENCE | test_temporal.py::test_axes_separate |
| EPI-04 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| FIN-01 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| FIN-02 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| FIN-03 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| FIN-04 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| FIN-05 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| MAT-01 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| MAT-02 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| MAT-03 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| MAT-04 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| MAT-05 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| MAT-06 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| MAT-07 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| MOD-03 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| MOD-05 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| RDF-03 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| SCI-03 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| SCI-04 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| SCI-05 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| SCI-06 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| SCI-07 | L | DEFERRED_BY_DRAFT_SCOPE | - |
| SCI-08 | L | DEFERRED_BY_DRAFT_SCOPE | - |
