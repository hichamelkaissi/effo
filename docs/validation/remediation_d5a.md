# Phase 1.2d.5a — Explicit assertion and linked-record integrity

Baseline: reconstructed Alpha 10 repository through D4. No production OWL axioms, version IRIs, release scopes or approval status changed. Requirements source: `docs/specifications/requirements.md` (0.2.0-draft). This is targeted remediation, not a full review of all 47 foundational requirements.

## Findings and repairs

| Finding | Reproducible counterexample | Repair and evidence | Residual limitation |
|---|---|---|---|
| D5A-01 | Candidate assertion with invalid stance, dangling content/recording-time reference or duplicate stance passed the provenance validator. | Check supplied fields for every discovered assertion; optional fields remain optional until approval. `test_candidate_supplied_invalid_field`, `test_candidate_multiple_stances`, `test_incomplete_candidate_not_promoted`. | Full expression grammar and predicate registration still require the separate expression validator with schema and registry. |
| D5A-02 | Untyped records bearing only stance, candidate review status, source locator or assessment kind could escape discovery. | Discover assertions, provenance, source versions, contributors, roles, methods, evidence, scales and assessments from their class or domain-specific fields. `test_untyped_assertion_discovered`, `test_untyped_linked_record_discovered`. | Generic properties without unique domain, including activityMethod on otherwise untyped records, do not determine a record class. |
| D5A-03 | Explicit but disconnected, malformed contributor, evidence, act, method, scale and activity records could be overlooked. | Validate their local required fields even if no assertion points to them. `test_disconnected_malformed_provenance_record`. | Valid independent provenance records remain allowed; no blanket orphan restriction. |
| D5A-04 | Typed or untyped causal edge and assignment disconnected from any graph/query were silently ignored. | Complete causal-record validation requires at least one graph/query owner. A shared record remains permitted; ownership is not unique. `test_orphan_causal_record`, `test_shared_causal_assignment_permitted`. | Arbitrary RDF fragments are not the complete causal-record validation profile. Graph/query validators still perform membership, mode, and assignment checks; this is not causal identification. |

## Acceptance linkage (partial)

- PRV-01 / CQ-79: preserve incomplete candidate records while rejecting invalid supplied fields and blocking incomplete approval.
- PRV-03 / PRV-05 / EPI-02 / CQ-45, CQ-46: detect malformed independent evidence and quantitative assessment records; no new aggregation or inference.
- PRV-04: independently check original assertion acts, methods and derivation/extraction records. This does not validate derivation truth.
- QA-03 / QA-10 / RDF-02 / RDF-04 / CQ-67: additional invalid explicit record counterexamples. Causal anchor policy is a bounded implementation decision, not a new ontological axiom.
- EPI-04: graph-local causal record integrity strengthened; no new formal non-entailment evidence.

## Validation

The existing suite reproduced 268 passed, 28 skipped. After repairs, the full local pytest suite executed with 298 passed, 35 skipped, no failures, 625 warnings. Thirty additional Python tests executed; seven additional SHACL tests are present but skipped locally because pyshacl is unavailable. See `tests/test_remediation_d5a.py`. The Turtle shapes parse as RDF; SHACL runtime behaviour and HermiT remain to be confirmed on GitHub Actions. Shape checks use SHACL class membership; the Python explicit-type check remains the stricter explicit record requirement if inference is enabled. No new formal execution evidence or release certification is claimed. The next remediation increment should address CTX-06 (negation, denial, non-entailment, absence) and identity boundaries.
