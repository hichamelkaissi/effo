# EFFO — Formal Contextual Knowledge Representation

**Identifier:** EFFO-CKR-001  
**Version:** 0.1.0-draft  
**Status:** Proposed specification; not approved or formally validated  
**Dependencies:** [Requirements](requirements.md), [Competency questions](competency_questions.md), [Standards reuse](standards_reuse.md), [Ontological commitments](ontological_commitments.md)

## 1. Purpose and normative language

This specification selects a candidate canonical RDF 1.1 encoding for the contextual interface established in the ORS and OC-09–OC-14. MUST, SHOULD and MAY specify proposed normative requirements, not claims of implementation. EFFO remains independent of graph storage and of any language model. The example namespace `https://example.org/effo/` is temporary; persistent identifiers will be selected in Step 0.6.

## 2. Abstract representation

`F = (s, p, o, tau, pi, kappa, epsilon)` is a recoverable view of a contextual assertion, not a new RDF syntax. For atomic content, s is an identified resource, p is a relation designation and o is either an identified resource or a typed/language-tagged RDF literal. The remaining components are structured resources or explicitly qualified absence states.

Define `Atom = (s,p,o)`; `QualifiedContent = (Atom, validity, applicability, logical structure)`; and `Assertion = (id, QualifiedContent, stance, attribution, recording metadata, assessments)`. The seven-slot view traverses these layers. It is not a unique key: two assertion records can have identical slot values and distinct identities. A shared atom is not necessarily a shared fully qualified proposition: changing truth-relevant scope or polarity may change content. Provenance and extraction confidence do not by themselves change content.

| Component | Authoritative location | Cardinality in atomic profile |
| --- | --- | --- |
| s | AtomicContent.subjectResource | exactly 1 |
| p | AtomicContent.predicateDesignator | exactly 1 |
| o | AtomicContent.objectResource OR objectLiteral | exactly 1 across alternatives |
| tau | QualifiedContent validity; observation, publication, availability, recording and revision records | role-dependent |
| pi | AssertionRecord provenance and linked source/version/contribution records | at least one provenance record for material claims, possibly explicitly unknown |
| kappa | QualifiedContent applicability | one scope record, possibly unknown or not applicable |
| epsilon | Content claim kind; assertion stance and assessments | kind and stance required for approved assertions; other assessments optional |

The general proposition profile also supports expressions beyond atoms. For these, the atomic view is not a total representation; an explicit structured-expression reference is required instead. No invented predicate/object pair may be substituted for logical content.

## 3. Encoding decision and semantic safety

Use typed resources for atomic content, qualified content, assertion records, provenance and assessments. Keep conventional RDF reification as an interchange option, not the canonical OWL DL schema. Named graphs can group sources or snapshots but do not supply assertion identity or truth conditions by themselves. RDF 1.2 adapters may be evaluated separately. Genuine multi-party relations use a relation occurrence with participant-role assignments; these are not merely metadata about an arbitrary binary triple.

Use separate OWL object properties `subjectResource`, `predicateDesignator`, `objectResource` and datatype property `objectLiteral`. Relation designators are individuals, each mapped via a datatype property `predicateIRI` (xsd:anyURI) to a registered RDF property IRI. This avoids using an arbitrary OWL property as an individual by default and avoids using one object/data property for both resource and literal values. The mapping registry MUST check predicate kind, target declaration, direction, domain/range and literal datatype; the designator does not inherit the mapped property's logical characteristics. Class membership atoms, if supported, require a dedicated mapping policy. Canonical resource positions use IRIs, not blank nodes; import adapters may assign documented local identifiers without assuming global identity.

An atom's interpretation is a quotation of an RDF-compatible pattern. No OWL axiom, rule or ETL process may unquote it merely because an assertion exists. In particular, affirming a scoped proposition is not evidence for the unqualified triple. Explicit negative propositions and denial of a proposition are distinct from missing information. A denial does not automatically create an OWL NegativePropertyAssertion. Any projection of accepted facts must be separately governed, context-specific, reversible where feasible, and provenance-bearing.

## 4. Identity and versioning

Assign immutable IRIs to content, assertions, sources, source versions, evidence records and assessment records. Identical labels do not imply identity. Atomic deduplication MAY use a deterministic key of the three RDF terms, preserving literal lexical form, datatype and language tag; literal value equivalence is a separate decision. Scope-aware proposition deduplication requires structural comparison and review; do not assume logically equivalent formulas have identical syntax. Assertions from different sources, acts or extraction runs retain distinct identities. Corrected assertions link to predecessors via explicit supersession; never silently replace the historical record. No automatic owl:sameAs from similarity or matching labels.

## 5. Temporal semantics

| Role | Meaning | Typical owner |
| --- | --- | --- |
| Valid time | When the qualified relationship holds | QualifiedContent |
| Observation/reference time | When measured or period measured | Observation |
| Publication time | When a version was published | SourceVersion |
| Public availability time | When information became available to the relevant audience | AvailabilityRecord |
| Recording time | When assertion entered the knowledge base | AssertionRecord |
| Revision time | When a correction or supersession occurred | RevisionActivity |

A temporal qualifier has a state: Specified, Unknown, NotApplicable; an explicitly unbounded endpoint is a separate endpoint state, not Unknown. Ongoing is a status as of a specified observation time, not an assertion of infinite future validity. A missing record is incomplete where a profile requires explicit qualification. Use half-open [start,end) for exact date intervals, requiring start < end; instants use equality rather than zero-length intervals. An exact end is excluded. Date-only values refer to calendar dates in a declared calendar and comparison scope; date-time values for instant comparison require an offset and normalisation to UTC while preserving source precision. Do not coerce a year/month to an exact day or treat an unknown offset as UTC. Imprecise dates carry granularity and possible bounds; comparisons return definite, possible or indeterminate rather than fabricated precision. Unbounded endpoints use explicit states and dedicated query logic; unknown endpoints must not pass a definite containment query. Atemporal mathematics has validity NotApplicable even when publication and recording dates are known.

For historical queries distinguish (a) validity at t, (b) information publicly available by t, (c) information recorded locally by t. Availability requires positive evidence and the appropriate audience; publication alone is not sufficient. Revision-aware queries select records known at the cutoff and retain the original reported value. Real-world changes and corrections are separate events. OWL-Time alignment and exact interval mapping remain to be tested.

## 6. Provenance and epistemic semantics

SourceVersion identifies a publication version or other source, links to the publication identity, contributor-role assignments, date/year, identifier and available passage anchors. Authorship of a paper does not imply invention of every model in it. Contribution claims may be independently attributed and contested. Record source location, extraction or derivation activity, input assertions, method and version. PROV-O mapping is planned; record generation is not necessarily the original assertion act. EvidenceItem and EvidenceAssessment remain independent resources; an assessment may support, challenge or be inconclusive about qualified content. Multiple assessments and independent/dependent sources remain distinguishable.

Claim kind (assumption, observation, definition, hypothesis, theoretical result, forecast, regulatory statement, counterfactual, etc.) is separate from stance (Affirmed, Denied, Questioned, Reported), review status and acceptance policy. An assumption is not an observation. Statistical uncertainty, model uncertainty, source reliability and extraction confidence are separate typed assessments with method, scale, target and assessor. Numeric scores require documented interpretation; they are not automatically probabilities of truth. Never combine heterogeneous scores without a specified method. Unknown is not zero or false.

## 7. Applicability and scientific relations

Scope records may reference model specification, assumptions, scenario, jurisdiction, population, instrument, measurement basis, dataset, parameter domain and exceptions. Conditions are typed as necessary, sufficient, necessary-and-sufficient or unspecified; conjunction/disjunction/negation require explicit expression structure. A collection of assumptions is not automatically a conjunction unless declared as such. A theorem links to its premises, proof and expression; a scientific model family links to specifications, not an indiscriminate union of their assumptions. Applications identify actual use separately from intended use. Generalisation, extension, special case, alternative formulation, relaxation and conditional equivalence are distinct relationships; no default transitivity or symmetry. Causal assertions retain scope and identification assumptions; association does not imply causation.

For complex content, define a future Expression profile with typed operators and ordered operands, symbol binding and quantifier scope; use an agreed mathematical representation for expressions. Until that profile is implemented, preserve source expression and mark semantic interpretation pending. Do not claim arbitrary logical or mathematical inference in OWL. For a loan with lender, borrower, amount and maturity, use a loan/contract node with participant assignments and contextual assertions about it; do not infer the full contract from disconnected binary edges.

## 8. Illustrative RDF fixture

All data below are synthetic. Local vocabulary names are proposed, not approved. The same atom is cited by two assertions, one affirmed and one denied, with separate sources. A second atom uses a literal. Scope records explicitly indicate not applicable. Publication and availability are distinct even where dates coincide.

```turtle
@prefix e: <https://example.org/effo/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

e:hasRating a owl:ObjectProperty .
e:reportedAmount a owl:DatatypeProperty .
e:ratingDesignator a e:RelationDesignator ;
  e:predicateIRI "https://example.org/effo/hasRating"^^xsd:anyURI .
e:amountDesignator a e:RelationDesignator ;
  e:predicateIRI "https://example.org/effo/reportedAmount"^^xsd:anyURI .
e:atom1 a e:AtomicContent ; e:subjectResource e:BankA ;
  e:predicateDesignator e:ratingDesignator ; e:objectResource e:AAA .
e:atom2 a e:AtomicContent ; e:subjectResource e:Observation1 ;
  e:predicateDesignator e:amountDesignator ; e:objectLiteral "100.00"^^xsd:decimal .
e:scopeNA a e:ApplicabilityContext ; e:qualificationState e:NotApplicable .
e:time1 a e:TemporalContext ; e:qualificationState e:Specified ;
  e:validFrom "2024-01-01"^^xsd:date ; e:validUntil "2025-01-01"^^xsd:date .
e:content1 a e:QualifiedContent ; e:hasAtom e:atom1 ;
  e:hasValidity e:time1 ; e:hasApplicability e:scopeNA ; e:claimKind e:ReportedClaim .
e:source1 a e:SourceVersion ; e:publicationDate "2024-02-01"^^xsd:date ;
  e:availableFrom "2024-02-03"^^xsd:date .
e:source2 a e:SourceVersion ; e:publicationDate "2024-03-01"^^xsd:date ;
  e:availableFrom "2024-03-01"^^xsd:date .
e:prov1 a e:ProvenanceRecord ; e:sourceVersion e:source1 ; e:sourceLocator "p. 4" .
e:prov2 a e:ProvenanceRecord ; e:sourceVersion e:source2 ; e:sourceLocator "p. 2" .
e:assertion1 a e:AssertionRecord ; e:assertsContent e:content1 ;
  e:stance e:Affirmed ; e:hasProvenance e:prov1 ; e:recordedAt "2024-02-04"^^xsd:date .
e:assertion2 a e:AssertionRecord ; e:assertsContent e:content1 ;
  e:stance e:Denied ; e:hasProvenance e:prov2 ; e:recordedAt "2024-03-02"^^xsd:date .
```

No `e:BankA e:hasRating e:AAA` triple is asserted. The literal fixture is an atom fragment, not a complete financial observation: currency/unit, observation period, provenance and scope would be required in a relevant domain profile.

## 9. Query and recovery contract

The following narrow SPARQL query recovers the seven components for the synthetic exact-date resource-object or literal-object profile. Multiple provenance records produce multiple rows; consumers must group by assertion identifier without flattening independent contexts. Broader temporal profiles require additional query branches. The predicate string must be validated before IRI conversion.

```sparql
PREFIX e: <https://example.org/effo/>
SELECT ?assertion ?s ?p ?o ?tau ?pi ?kappa ?kind ?stance WHERE {
  ?assertion a e:AssertionRecord ; e:assertsContent ?content ;
    e:hasProvenance ?pi ; e:stance ?stance .
  ?content e:hasAtom ?atom ; e:hasValidity ?tau ;
    e:hasApplicability ?kappa ; e:claimKind ?kind .
  ?atom e:subjectResource ?s ; e:predicateDesignator/e:predicateIRI ?piri .
  { ?atom e:objectResource ?o } UNION { ?atom e:objectLiteral ?o }
  BIND(IRI(STR(?piri)) AS ?p)
}
```

A definite as-of query for exact bounded date intervals adds `?tau e:validFrom ?start ; e:validUntil ?end` and `FILTER(?start <= ?date && ?date < ?end)` with a bound date of matching datatype. A public-information cutoff additionally joins provenance to source availability and filters availability <= cutoff; a local cutoff instead filters recording time. These queries return attributed claims, not an adjudicated truth. Source-specific availability in this fixture is simplified to one audience; the full profile needs explicit audience records. Do not silently treat excluded unknown dates as false.

## 10. Candidate SHACL constraints

Shapes are separate from OWL axioms. Validate explicit records without entailment initially. This minimal shape checks atomic positions and mutually exclusive resource/literal objects; domain constraints and full assertion profiles are deferred.

```turtle
@prefix e: <https://example.org/effo/> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
e:AtomicShape a sh:NodeShape ; sh:targetClass e:AtomicContent ;
  sh:property [ sh:path e:subjectResource ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI ] ;
  sh:property [ sh:path e:predicateDesignator ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI ; sh:class e:RelationDesignator ] ;
  sh:xone (
    [ sh:property [ sh:path e:objectResource ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI ] ;
      sh:property [ sh:path e:objectLiteral ; sh:maxCount 0 ] ]
    [ sh:property [ sh:path e:objectLiteral ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:Literal ] ;
      sh:property [ sh:path e:objectResource ; sh:maxCount 0 ] ]
  ) .
e:DesignatorShape a sh:NodeShape ; sh:targetClass e:RelationDesignator ;
  sh:property [ sh:path e:predicateIRI ; sh:minCount 1 ; sh:maxCount 1 ; sh:datatype xsd:anyURI ] .
```

Additional required checks: absolute registered IRI and correct predicate kind; assertion identity and content link; qualification-state/value consistency; temporal ordering and precision; source anchoring; provenance derivation links; scope typing; condition expression integrity; datatype and unit compatibility. OWL profile conformance, consistency and non-entailment are separate release gates. Shapes do not prove claims true. A missing explicit field may violate SHACL without making OWL inconsistent.

## 11. Traceability and acceptance tests

| Requirement | Competency questions | Acceptance test |
| --- | --- | --- |
| TMP-01–05 | CQ-02–04, CQ-26–28 | Boundary, availability, revision, unknown and atemporal fixtures |
| SCI-01–08 | CQ-05–10, CQ-29–37 | Specification-specific assumptions, lineage, intended/actual use, scoped equivalence |
| PRV-01–04 | CQ-10, CQ-19, CQ-43–45 | Independent source records, version and derivation recovery |
| EPI-01–04 | CQ-13–14, CQ-18, CQ-35, CQ-46–49 | Distinct kinds, assessments, competing claims and non-causality |
| CTX-01–04 | CQ-48–50 | Recover seven components and identity; no global promotion; qualification states |
| RDF-01–03 | CQ-51–53 | Parse, round trip, logical profile, projection recovery |
| SEM-04–06, FIN-01 | CQ-01, CQ-24–25 | Role assignments and relationship direction |
| MAT-01–06 | CQ-11–12, CQ-30, CQ-38–42 | Preserve expression, bindings, units; external mathematical checks |

Positive fixtures must include resource and literal atoms, two assertions of the same content, scoped variants, multi-source evidence and an atemporal theorem. Negative fixtures must include both object alternatives, absent required fields, reversed exact interval, invalid designator, incorrect unit and unsupported promotion. For non-entailment, use consistent fixtures and test the full import closure; absence of a stored triple alone is not a logical proof of non-entailment. Round trips must preserve RDF graph isomorphism, identity, datatypes and language tags (including a documented lexical normalisation policy). Neo4j projection must preserve assertion nodes, provenance, qualifier roles and explicit absence states; no silent conversion to unconditional edges.

## 12. Release status and open decisions

This draft chooses the typed-resource pattern, separate literal/resource fields, designator registry and date interval convention. Exact persistent IRIs, full OWL axioms, expression grammar, source availability audiences, policy for accepted assertions, external vocabulary imports and full SHACL shapes remain open. Implementation and acceptance tests belong to Phase 1. The embedded examples are prototypes, not a released ontology. Step 0.6 establishes naming, dependency, governance and release rules.

## References

- W3C, RDF 1.1 Concepts: https://www.w3.org/TR/rdf11-concepts/
- W3C, RDF 1.1 Semantics: https://www.w3.org/TR/rdf11-mt/
- W3C, OWL 2 Structural Specification: https://www.w3.org/TR/owl2-syntax/
- W3C, SPARQL 1.1 Query: https://www.w3.org/TR/sparql11-query/
- W3C, SHACL: https://www.w3.org/TR/shacl/
- W3C, OWL-Time: https://www.w3.org/TR/owl-time/
- W3C, PROV-O: https://www.w3.org/TR/prov-o/
