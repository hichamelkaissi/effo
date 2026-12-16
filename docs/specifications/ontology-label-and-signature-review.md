# EFFO: readable labels and property-signature review

## Findings and scope

The prior audit identified **38 case-insensitive shared-label groups**, not
38 duplicate class IRIs: 29 class/property groups and nine property/property
groups. Those are genuine human-facing discovery ambiguities, not automatically
OWL reasoning defects.

This repair gives the **49 properties** in those groups distinct, relationally
meaningful English `rdfs:label` values. The class and property IRIs, RDF
types, domains, ranges, subclasses, object-property hierarchies, and imports
remain unchanged. Historical labels need not be retained as competing
`rdfs:label` values; they are still recoverable from stable property IRIs.
Consumers that cache display labels should refresh them, but existing RDF
triples need no migration.

In particular, `SourceVersion` still denotes a class; `sourceVersion`
still relates a provenance record to its cited version. The two labels no
longer collapse under case-folded discovery.

## Same signature != same property

`transferFrom` and `transferTo` both relate a `ResourceTransfer` to an
`EconomicAgent`, but their respective source and destination roles differ.
They are **not inverses**. Inverse properties reverse subject and object.
Declaring these inverses would wrongly make the agent the subject of a
`ResourceTransfer`-domain property.

Likewise, `assessmentTarget` and `assessor` share the
`EvidenceAssessment` to `Entity` signature, but one identifies the
object of evaluation and the other the evaluating party.

An identical domain/range signature is recorded for **review only**; it is
not evidence supporting `owl:equivalentProperty`, `owl:inverseOf`, or
`rdfs:subPropertyOf`. A diagnostic enumerator must not silently rewrite
or collapse those relations.

## Context-dependent relationships

`io7AssessmentContext`, `ief4AssessmentContext` and
`ief5AssessmentContext` are **object properties**, not classes. Their
models and documentary scopes differ. Even where two have the same
domain/range, module-specific interpretation does not establish equivalent
property extensions. No shared core `AssessmentContext` class, global
equivalence or cross-domain typing bridge is introduced.

The same rule applies to the separately labelled clearing, trading,
pricing, learning, governance and liquidity relations.

## Deliberately broad FM8 ranges

`fm8AllocationWeight` and `fm8AllocationHorizon` retain the
`InformationContent` range: symbolic weight expressions, incomplete model
horizons and previously unknown encodings must remain representable.
Their comments explain that breadth. Neither property entails a realised
allocation, numeric scalar or completed transaction.

## Repeatable checks

```sh
python -m scripts.check_ontology_coherence --check --check-labels --json
python -m pytest -q tests/test_ontology_label_signature_governance.py
```

The scanner reports remaining case-folded labels and same-signature property
groups, but only the former are optionally actionable validation failures.
Identical signatures remain a review category, **never** an automatic reason
to merge terms.

This test suite establishes vocabulary hygiene and bounded structural
properties; full OWL satisfiability and unseen-paper scientific generalisation
are separate tests.

## Formal reference

- [W3C OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-semantics/) —
  inverse object properties reverse the ordered pair; equivalent object
  properties have the same extension; domains and ranges determine typing.
- [W3C OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/) —
  property-expression syntax and formal axiom structures.
