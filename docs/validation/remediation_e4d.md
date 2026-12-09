# E4d: Interoperability and identifier integrity

Baseline: Alpha 10 through E4c. No production OWL axioms, import lock or registry bytes changed.

## Findings and acceptance evidence

- E4D-01: the shared IRI predicate accepted certain controls and malformed percent escapes, and could raise a URL parsing exception instead of returning false. It now checks scheme syntax, controls, surrogates and percent escapes, and handles URL parsing errors. This is a bounded conservative syntax policy, not full RFC 3987 conformance or identifier resolution. The strict N-Triples reader inherits the checks. CQ-51/67, RDF-01/04, QA-03.
- E4D-02: inventory conversion to strings discarded RDF term types before checking identity. A literal with the spelling of an ontology version or import IRI could be accepted as an identifier. The inventory now requires named valid IRI terms for ontology, version and import declarations before string conversion. CQ-60/63/69, MOD-02/06, QA-06/07.
- E4D-03: add a round-trip control for a SKOS exactMatch correspondence between distinct identifiers with equal labels. No OWL sameAs or differentFrom triple is introduced by export/import. This is a graph fidelity control, not a reasoner test of the external SKOS ontology. CQ-51/63.

## Evidence and limits

20 new Python cases; full local suite 420 passed, 35 skipped. No external ontology has been imported or approved. Actual external artefact comparisons, version-specific licence reviews, URI resolution, full IRI grammar validation, projection adapters and latest formal CI execution remain outstanding. The original release scope and certification status are unchanged.
