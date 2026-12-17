# Ontology presentation labels and property-signature governance

## Why the original edits failed

The initial PR #12 directly edited `rdfs:label` statements in 27 ontology
modules. EFFO's core, foundations, and accounting release profiles use
**immutable SHA-256 byte locks**. Even label-only edits caused cascading CI
failures. Updating historical checksums would undermine the very integrity
guarantee those profiles provide.

**Repair:** restore all 27 ontology files byte-for-byte from `main`.
There are no changes to the published RDF graph, OWL imports, class/property
identifiers, domains, ranges, or entailment axioms. The remaining **38
case-folded raw `rdfs:label` collision groups stay in the historical sources**
and remain visible in diagnostic reports.

The 49 clearer strings previously proposed now live in
`registry/ontology-display-labels.json`. This is a **presentation-only
registry** keyed by stable local IRI names. It supports human-readable
knowledge-graph browsers and LLM term discovery without modifying historical
ontology releases or conflating distinct properties. Consumers must opt in to
the registry to obtain disambiguated labels.

## Interpreting same-signature properties

A pair of properties with the same domain and range is a **review candidate**,
not proof of identity or redundancy.

- `transferFrom` and `transferTo` both attach an `EconomicAgent` to a
  `ResourceTransfer` but denote source and destination roles. They are **not
  inverses**; an inverse would reverse the subject/object direction.
- `assessmentTarget` and `assessor` share an `EvidenceAssessment` →
  `Entity` signature but represent the object and agent of assessment.
- `io7AssessmentContext`, `ief4AssessmentContext` and
  `ief5AssessmentContext` are *object properties*, not classes. Equal labels
  do not justify `owl:equivalentClass` or `owl:equivalentProperty`.
- `fm8AllocationWeight` and `fm8AllocationHorizon` deliberately permit
  `InformationContent` representations, including symbolic, conditional,
  hypothetical and incomplete descriptions. No new numeric range is imposed.

## Validation

```bash
python -m scripts.check_ontology_coherence --check --check-labels --json
python -m pytest -q tests/test_ontology_label_signature_governance.py
```

The audit distinguishes:

- `shared_labels_review`: original duplicate `rdfs:label` literals,
  retained for transparent historical reporting;
- `display_label_collisions_review`: ambiguities **after applying** the
  optional presentation-label registry;
- `display_label_override_errors`: invalid or unresolvable overrides;
- `same_signature_review`: properties with an identical kind, unique domain,
  and unique range, strictly **review-only**.

Do not silently promote a display label into an ontology axiom, update
historical lock hashes, or make an asserted equivalence/inverse relationship
solely from text similarity.

## References

- W3C OWL 2 Direct Semantics:
  https://www.w3.org/TR/owl2-semantics/
- W3C OWL 2 Structural Specification:
  https://www.w3.org/TR/owl2-syntax/
