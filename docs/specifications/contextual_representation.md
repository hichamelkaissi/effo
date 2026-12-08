# EFFO — Formal Contextual Knowledge Representation

**Identifier:** EFFO-CKR-001  
**Version:** 0.2.0-draft  
**Status:** Proposed specification; not approved or formally validated  
**Dependencies:** [Requirements](requirements.md), [Competency questions](competency_questions.md), [Standards reuse](standards_reuse.md), [Ontological commitments](ontological_commitments.md)

## 1. Purpose and normative language

This specification selects a candidate canonical RDF 1.1 encoding for the contextual interface established in the ORS and OC-09–OC-14. MUST, SHOULD and MAY specify proposed normative requirements, not claims of implementation. EFFO remains independent of graph storage and of any language model. The example namespace `https://example.org/effo/` is temporary. The proposed production namespace remains unregistered. This revision follows AUD-01–04, AUD-06–07 and AUD-09–14; acceptance evidence remains pending unless explicitly reported.

## 2. Abstract representation and identity

`F = (s,p,o,tau,pi,kappa,epsilon)` is the atomic assertion interface, not an RDF extension or a universal proposition grammar. Define:

- `Atom = (s,d,o)` where d is an immutable registry designator; p is its denoted IRI.
- `Expression = Atom | Not(Expression) | And(Expression,Expression,...) | Or(Expression,Expression,...) | Implies(Expression,Expression)`.
- `QualifiedContent = (expression, validity, applicability)` with a separately identifiable proposition resource; validity and applicability specify the truth-relevant interpretation scope, not the reporting history.
- `AssertionRecord = (id, qualifiedContent, stance, provenance, recording, reviewStatus)`.
- `ScientificRoleAssignment = (id, proposition, role, modelSpecificationOrInvestigation)`.
- `EvidenceAssessment = (id, target, assessor, method, conclusion, evidence, optionalScaleAndValue)`.

The expression is syntactic content; the qualified proposition is truth-evaluable under its declared interpretation. Neither is an asserted base fact. The same atom with different truth-relevant scopes identifies distinct qualified contents. Multiple records can advance the same proposition; distinct source assertions or extraction runs retain identity. Structural equality is not logical equivalence. Do not automatically merge unknown scopes. A scope marked not applicable is not the same as an unknown scope.

| Component | Canonical source |
| --- | --- |
| s,p,o | AtomicContent positions; exactly one subject, designator and resource XOR literal object |
| tau | Validity plus separately identified reference, observation, publication, availability, recording and revision records |
| pi | ProvenanceRecord links to SourceVersion, contributors, source anchor, assertion act and derivation activity as applicable |
| kappa | ApplicabilityContext and linked conditions, model specification and other scope descriptors |
| epsilon | Structural expression type, assertion stance, review status, scientific role assignments and assessments |

All approved atomic assertions MUST provide one qualified proposition, one explicit validity context, one explicit applicability context, one stance, one review status and recording time; provenance requirements depend on source profile. Unknown and NotApplicable are explicit states, not null values. Compound propositions MUST retain an expression reference; the atomic export returns UnsupportedAtomicView, not fabricated positions. Full export retains the compound expression.

### 2.1 Foundational logical grammar

Use the constructors above as an abstract syntax tree (AST). Atomic leaves are identified RDF resources. NOT has exactly one operand; AND and OR have at least two; IMPLIES has exactly two, antecedent then consequent. RDF lists encode ordered operands, even for commutative operators. Each list is finite, terminates at rdf:nil, has exactly one first/rest at each cell, and has no cycles or shared mutable tails. Expression edges form a finite directed acyclic graph; reuse immutable subexpressions is permitted. Exactly one constructor is permitted per expression node. Atoms have no operands. Operators have no atomic argument fields. No implicit precedence: the tree determines scope. Reject unregistered constructors, malformed lists and cycles. No free variables or quantifiers in this profile; later mathematical/binding/modal profiles require separate versioned syntax and semantics. Preserve unsupported source notation without classifying it as a supported expression.

Given a classical two-valued interpretation I of atomic leaves within a common declared scope, NOT complements, AND is true iff every operand is true, OR iff at least one is true, and IMPLIES is false iff its antecedent is true and consequent false. These are denotational truth conditions, not instructions to assert RDF facts. An unknown truth assignment is lack of evidence, not a third classical truth value. For an optional partial evaluator, return True or False only when all admissible completions of the supplied partial assignment agree; otherwise Unknown. No automatic closed-world negation. Material implication does not encode causal, counterfactual or probabilistic implication. Scope belongs to the qualified expression as a whole; independently scoped operands require a later explicit profile and MUST NOT be silently flattened.

### 2.2 Identity contract

Compare atom keys using exact RDF terms (including literal lexical form, datatype and language tag under RDF term equality) and immutable designator identity. Qualified structural keys include ordered expression structure, validity and applicability with their declared qualification states; no canonical merge if scope identity is unresolved. Use identifiers for assertions, role assignments and assessments rather than content keys. Preserve distinct identifiers even if query projections coincide. Any canonicalisation beyond RDF term equality requires a named, versioned policy and explicit tests.

## 3. RDF encoding and predicate registry

Use typed resources, separate object and datatype properties, and a versioned registry. RDF reification, named graphs and RDF 1.2 are interchange candidates, not mandatory canonical syntax. A named graph is not automatically an assertion or truth context. Genuine n-ary relations use identified participant-role assignments.

| Registry field | Constraint |
| --- | --- |
| designator IRI | Immutable absolute IRI; unique entry within registry version |
| predicateIRI | Exactly one absolute RDF property IRI, xsd:anyURI; validate as absolute IRI, not merely datatype |
| predicateMode | ObjectMode, DataMode or ClassMembershipMode, exactly one |
| direction | Forward or Reverse; Reverse permitted only for ObjectMode |
| subject type / object type or datatype | Declared argument constraints, possibly explicit unrestricted marker; evaluate in semantic direction |
| registry version | Immutable version IRI and pinned declaration source; changes in denotation, direction or signature require a new designator |

ObjectMode requires resource arguments and a declared owl:ObjectProperty; DataMode requires literal object and declared owl:DatatypeProperty. ClassMembershipMode maps only to rdf:type in Forward direction with a registered class IRI as object; its quoted class is not automatically a class assertion. A Forward atom denotes p(s,o); Reverse denotes p(o,s), not a new inverse axiom. For reverse entries the seven-slot interface retains surface s,o and the designator direction; a normalized denotation export swaps arguments explicitly. Registry uniqueness is by designator ID, not predicate IRI (distinct scoped signatures or directions may share a denotation). Unknown entries, relative IRIs, incorrect declaration kind, invalid direction, and argument mismatch fail validation. Domain/range constraints are checked against explicit or separately approved typed facts in a declared validation graph; missing typing is indeterminate or a profile violation, not a reason to infer types from quotation. Registry declaration and quoted argument graphs do not activate the denoted property's domain/range axioms.

Use `subjectResource`, `predicateDesignator`, `objectResource` as object properties and `objectLiteral`, `predicateIRI` as datatype properties. Canonical resource positions are IRIs; blank node imports require documented local identifiers. No automatic projection of quoted or approved claims to base facts in foundational profile F. A denial of P is a stance towards P, not affirmation of NOT(P); neither entails an OWL negative property assertion. Non-entailment is a reasoner result under a consistent specified theory, not mere absence in a query. Retrieval defaults to attributed claims; no automatic conflict adjudication. A later fact-projection profile requires explicit approval, separate graph, context and provenance, and independent non-entailment tests.

## 4. Identity and versioning

Assign immutable IRIs to content, assertions, sources, source versions, evidence records and assessment records. Identical labels do not imply identity. Atomic deduplication MAY use a deterministic key of the three RDF terms, preserving literal lexical form, datatype and language tag; literal value equivalence is a separate decision. Scope-aware proposition deduplication requires structural comparison and review; do not assume logically equivalent formulas have identical syntax. Assertions from different sources, acts or extraction runs retain distinct identities. Corrected assertions link to predecessors via explicit supersession; never silently replace the historical record. No automatic owl:sameAs from similarity or matching labels.

## 5. Temporal semantics and executable comparison contract

| Role | Owner / meaning |
| --- | --- |
| Validity | QualifiedContent; time for which content holds |
| Observation event | Observation; when measurement occurred |
| Reference period | Observation; period measured |
| Publication | SourceVersion; publication event |
| Availability | AvailabilityRecord; audience and evidenced availability start |
| Recording | AssertionRecord; local knowledge-base entry |
| Revision | RevisionActivity; correction effective time and separate recording time |

Each required temporal role has Specified, Unknown or NotApplicable status. Exact instants and intervals are distinct types. Intervals use [start,end) and require start < end for finite exact bounds. Endpoint modes are Exact, Imprecise, Unknown, Unbounded; Unbounded means negative infinity for start and positive infinity for end. Ongoing is an observation status with an as-of instant, not unboundedness. A finite interval with unknown endpoint does not establish definite containment. Date-only comparisons use a declared calendar and date granularity; exact instant comparisons require offset-aware date-times normalized to UTC with original lexical value retained. Mixed granularities or calendars require explicit conversion, otherwise Indeterminate. Imprecise year/month endpoints carry possible bounds and granularity, not invented exact dates.

For comparable query t and an interval, admissible endpoint pairs are all pairs consistent with declared bounds and start < end. Unknown endpoints are unconstrained except by known constraints; if unknown is present, do not return DefiniteInside. Return DefiniteInside if all admissible pairs contain t and no unknown endpoint exists; DefiniteOutside if none contain t; PossibleInside if some contain t and some do not with known imprecision; Indeterminate for unknown/missing comparability when no definite exclusion is possible. Invalid if no admissible pair exists. NotApplicable is a separate result. Exact instant membership uses equality. At an exact end, membership is false. This specification defines comparison outcomes, not a probability distribution. Implementation may use bound inequalities rather than enumerating infinite sets, with equivalent results tested.

Historical retrieval requires a named mode and cutoff: (1) validity at t, (2) evidenced availability to a specified audience by t, (3) locally recorded by t. Modes may be combined explicitly; none implies another. Availability records identify source version, audience, start and evidence; no automatic regulator-to-public inheritance. Unknown availability is excluded from definite results and reported separately. Publication is not availability. For local historical snapshots, revision must be recorded by cutoff and effective by the requested effective date before it supersedes the predecessor in that view. For audience snapshots substitute evidenced revision availability for local recording. If revision effective date is unknown, report ambiguity rather than silently choosing. Preserve original and corrected records in the archive, even when a snapshot selects one. Branching corrections remain contested unless an explicit selection policy exists. Real-world changes are not record corrections. Atemporal propositions use NotApplicable validity, independent of source dates.

Examples: [2024-01-01,2025-01-01) excludes 2025-01-01; a correction effective 2025-03-01 but recorded 2025-04-01 cannot replace the original in a local snapshot on 2025-03-15. Availability to a regulator on Jan 2 and public Jan 5 permits only regulator retrieval at Jan 3. OWL-Time alignment remains a compatibility gate.

## 6. Provenance, scientific roles and assessments

SourceVersion links to publication identity, contributor-role assignments, publication time and identifiers where available. ProvenanceRecord has its own identifier and source version/anchor or explicitly declared missing fields. Approved corpus-derived claims require identifiable source version and precise available source locator; candidate records can carry unknown provenance but cannot pass approval. Authorship does not imply invention. Original AssertionAct, AssertionRecord, source artefact, extraction activity and derivation activity are distinct. Derived assertions require input assertion IDs, method and version; multiple extraction records may reference the same original act. A source locator may be page/section, stable paragraph or other reproducible anchor. A source's publication year is not model validity or invention date.

ScientificRoleAssignment identifies proposition, role and model specification/investigation, with optional context/evidence. Assumption, hypothesis and theoretical-result uses are not intrinsic types of atomic content. The same proposition may be assumed in one specification and tested in another. No role implies truth. Structural type is the expression constructor; stance (Affirmed, Denied, Questioned, Reported) and review status (Candidate, Approved, Rejected) belong to the assertion record. Approval is a curation status, not truth.

EvidenceItem and EvidenceAssessment remain separate from sources and assertions. Each assessment identifies target, assessor, method, conclusion and evidence links; quantitative values additionally require scale, units if applicable and permitted range. Distinguish extraction confidence, source reliability, statistical uncertainty and model uncertainty by assessment kind and target. No universal confidence score or automatic aggregation; dependence and method must be explicitly specified before aggregation. Unknown is not zero, false or rejected. PROV-O mappings require import compatibility tests.

## 7. Applicability, scientific relations and mathematical boundary

ApplicabilityContext identifies truth-relevant model specification, scenario, jurisdiction, population, parameter domain or conditions. Conditions reference expressions and a target result or comparison; necessary, sufficient and necessary-and-sufficient are relative to that target. A list of assumptions does not imply conjunction unless encoded as AND. For material implication A => B, A is sufficient for B and B necessary for A under the same interpretation; do not infer the converse. The foundational AST does not prove a theorem or check real-world applicability.

A model family links to separately identified specifications. Model comparison records identify baseline and revised specification, changed/preserved assumptions, applicable parameter mapping, scope and evidence. Omission is not relaxation; conditional reduction is not unrestricted equivalence. Intended use and actual application are separate. Intellectual relations are not automatically transitive or symmetric. Association does not establish causation. A loan with multiple participants, amount and maturity uses a relation occurrence with participant roles and scoped attributes.

Executable mathematics is later profile L (MAT-01–07). Its required contract includes typed operator registry, expression types/domains, symbol identity and lexical scope, capture-avoiding binding, units and currencies, assumptions, numerical tolerance policies and versioned solver/proof interfaces. Preserve original notation and explicit Unsupported status for constructs outside a supported profile. Alpha-renaming must preserve free-variable identity and avoid capture. No arbitrary mathematical proof or numerical evaluation is claimed by OWL or this AST.

## 8. Illustrative RDF fixture

All data below are synthetic. Local vocabulary names are proposed, not approved. The same atom is cited by two assertions, one affirmed and one denied, with separate sources. A second complete contextual assertion uses a literal; the example also includes a compound assertion and independent scientific roles. Scope records explicitly indicate not applicable. Publication and availability are distinct even where dates coincide.

```turtle
@prefix e: <https://example.org/effo/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

e:hasRating a owl:ObjectProperty .
e:reportedAmount a owl:DatatypeProperty .
e:ratingDesignator a e:RelationDesignator ; e:predicateMode e:ObjectMode ; e:direction e:Forward ; e:registryVersion e:Registry1 ;
  e:predicateIRI "https://example.org/effo/hasRating"^^xsd:anyURI .
e:amountDesignator a e:RelationDesignator ; e:predicateMode e:DataMode ; e:direction e:Forward ; e:registryVersion e:Registry1 ;
  e:predicateIRI "https://example.org/effo/reportedAmount"^^xsd:anyURI .
e:atom1 a e:AtomicContent ; e:subjectResource e:BankA ;
  e:predicateDesignator e:ratingDesignator ; e:objectResource e:AAA .
e:atom2 a e:AtomicContent ; e:subjectResource e:Observation1 ;
  e:predicateDesignator e:amountDesignator ; e:objectLiteral "100.00"^^xsd:decimal .
e:scopeNA a e:ApplicabilityContext ; e:qualificationState e:NotApplicable .
e:time1 a e:TemporalContext ; e:qualificationState e:Specified ;
  e:validFrom "2024-01-01"^^xsd:date ; e:validUntil "2025-01-01"^^xsd:date .
e:content1 a e:QualifiedContent ; e:hasAtom e:atom1 ;
  e:hasValidity e:time1 ; e:hasApplicability e:scopeNA ; e:contentKind e:AtomicProposition .
e:source1 a e:SourceVersion ; e:publicationDate "2024-02-01"^^xsd:date ;
  e:hasAvailability e:avail1 .
e:avail1 a e:AvailabilityRecord ; e:audience e:Public ; e:availableFrom "2024-02-03"^^xsd:date ; e:availabilityEvidence e:source1 .
e:source2 a e:SourceVersion ; e:publicationDate "2024-03-01"^^xsd:date ;
  e:hasAvailability e:avail2 .
e:avail2 a e:AvailabilityRecord ; e:audience e:Public ; e:availableFrom "2024-03-01"^^xsd:date ; e:availabilityEvidence e:source2 .
e:prov1 a e:ProvenanceRecord ; e:sourceVersion e:source1 ; e:sourceLocator "p. 4" .
e:prov2 a e:ProvenanceRecord ; e:sourceVersion e:source2 ; e:sourceLocator "p. 2" .
e:assertion1 a e:AssertionRecord ; e:assertsContent e:content1 ;
  e:stance e:Affirmed ; e:reviewStatus e:Approved ; e:hasProvenance e:prov1 ; e:recordedAt "2024-02-04"^^xsd:date .
e:assertion2 a e:AssertionRecord ; e:assertsContent e:content1 ;
  e:stance e:Denied ; e:reviewStatus e:Approved ; e:hasProvenance e:prov2 ; e:recordedAt "2024-03-02"^^xsd:date .
e:timeNA a e:TemporalContext ; e:qualificationState e:NotApplicable .
e:content2 a e:QualifiedContent ; e:hasAtom e:atom2 ;
  e:hasValidity e:timeNA ; e:hasApplicability e:scopeNA ; e:contentKind e:AtomicProposition .
e:assertion3 a e:AssertionRecord ; e:assertsContent e:content2 ;
  e:stance e:Reported ; e:reviewStatus e:Approved ; e:hasProvenance e:prov1 ; e:recordedAt "2024-02-04"^^xsd:date .
e:exprNot a e:NotExpression ; e:operands (e:atom1) .
e:exprAnd a e:AndExpression ; e:operands (e:exprNot e:atom2) .
e:content3 a e:QualifiedContent ; e:hasExpression e:exprAnd ;
  e:hasValidity e:time1 ; e:hasApplicability e:scopeNA ; e:contentKind e:CompoundProposition .
e:assertion4 a e:AssertionRecord ; e:assertsContent e:content3 ;
  e:stance e:Questioned ; e:reviewStatus e:Candidate ; e:hasProvenance e:prov2 ; e:recordedAt "2024-03-02"^^xsd:date .
e:role1 a e:ScientificRoleAssignment ; e:roleContent e:content1 ; e:scientificRole e:Assumption ; e:roleContext e:ModelSpec1 .
e:role2 a e:ScientificRoleAssignment ; e:roleContent e:content1 ; e:scientificRole e:Hypothesis ; e:roleContext e:Investigation1 .
e:assessment1 a e:EvidenceAssessment ; e:assessmentTarget e:content1 ; e:assessor e:Reviewer1 ; e:assessmentMethod e:Method1 ; e:assessmentConclusion e:Supports ; e:hasEvidence e:source1 .
```

No `e:BankA e:hasRating e:AAA` triple is asserted. The literal assertion is complete at the contextual-record level, not a complete financial observation; domain-specific units and reference periods are later requirements. NotApplicable validity applies to the quoted reporting-content pattern in this synthetic example, not to an underlying economic amount.

## 9. Query and full recovery contract

The atomic reference-level query below returns one row per assertion/provenance pair, not complete context. It returns three assertions for the synthetic fixture. Compound assertion4 is retrieved separately as a structured expression, never flattened.

```sparql
PREFIX e: <https://example.org/effo/>
SELECT ?assertion ?s ?p ?o ?tau ?pi ?kappa ?kind ?stance WHERE {
  ?assertion a e:AssertionRecord ; e:assertsContent ?content ;
    e:hasProvenance ?pi ; e:stance ?stance .
  ?content e:hasAtom ?atom ; e:hasValidity ?tau ;
    e:hasApplicability ?kappa ; e:contentKind ?kind .
  ?atom e:subjectResource ?s ; e:predicateDesignator/e:predicateIRI ?piri .
  { ?atom e:objectResource ?o } UNION { ?atom e:objectLiteral ?o }
  BIND(IRI(STR(?piri)) AS ?p)
}
```

Validate the registry before IRI conversion. Include direction in normalized export or resolve via registry. For exact date intervals, filter `?start <= ?date && ?date < ?end` using matching datatypes. For audience retrieval join provenance/sourceVersion/hasAvailability, audience and evidenced availableFrom; apply cutoff. More complex endpoints and revisions use section 5's comparison contract.

Full recovery is a graph operation, not a SELECT row. Given assertion IDs and a pinned canonical dataset/registry version, traverse the following allowlisted links recursively, including all triples for included record nodes under the selected profile: assertsContent, hasAtom, hasExpression, operands (rdf:first/rdf:rest), hasValidity, hasApplicability, predicateDesignator, registryVersion, hasProvenance, sourceVersion, hasAvailability, availabilityEvidence, originalAct, extractionActivity, derivationActivity, inputAssertion, supersedes, revisionActivity, hasEvidence, and profile-declared scope/condition, contributor and temporal record links. Include inverse discovery of ScientificRoleAssignment via roleContent and EvidenceAssessment via assessmentTarget for included propositions/assertions. Recursively include their relevant context, method, assessor and evidence identifiers. Treat referenced economic entities, class IRIs and external documents as boundary references unless explicitly required record nodes; do not traverse arbitrary domain relationships. Preserve predicate labels, graph membership where used, typed literals, list order and all independent record IDs. Deduplicate by RDF term/quad identity, not displayed labels or projected values. Traverse with visited-node tracking; validate required closure and report missing referenced records, unsupported predicates and unknown qualification states. Profile registry MUST enumerate every supported record link; unclassified contextual links block a claim of lossless recovery. Provenance may have multiple records and assessment targets may recur; preserve them independently. A complete export includes the profile/version and unresolved-boundary report. Compare source and recovered closure via graph/dataset isomorphism, with exact literal lexical retention under the declared parser configuration. This is a proposed recovery algorithm; not a completed exporter.

## 10. Candidate SHACL constraints

Shapes are separate from OWL axioms. Validate explicit records without entailment initially. The following candidate shapes check atomic positions, mutually exclusive resource/literal objects and core record cardinalities. Registry compatibility, cross-record checks and recursive grammar validation additionally require procedural checks.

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
  sh:property [ sh:path e:predicateIRI ; sh:minCount 1 ; sh:maxCount 1 ; sh:datatype xsd:anyURI ] ;
  sh:property [ sh:path e:predicateMode ; sh:minCount 1 ; sh:maxCount 1 ; sh:in (e:ObjectMode e:DataMode e:ClassMembershipMode) ] ;
  sh:property [ sh:path e:direction ; sh:minCount 1 ; sh:maxCount 1 ; sh:in (e:Forward e:Reverse) ] ;
  sh:property [ sh:path e:registryVersion ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI ] .
e:AssertionShape a sh:NodeShape ; sh:targetClass e:AssertionRecord ;
  sh:property [ sh:path e:assertsContent ; sh:minCount 1 ; sh:maxCount 1 ; sh:class e:QualifiedContent ] ;
  sh:property [ sh:path e:stance ; sh:minCount 1 ; sh:maxCount 1 ; sh:in (e:Affirmed e:Denied e:Questioned e:Reported) ] ;
  sh:property [ sh:path e:reviewStatus ; sh:minCount 1 ; sh:maxCount 1 ; sh:in (e:Candidate e:Approved e:Rejected) ] ;
  sh:property [ sh:path e:recordedAt ; sh:minCount 1 ; sh:maxCount 1 ; sh:datatype xsd:date ] ;
  sh:property [ sh:path e:hasProvenance ; sh:minCount 1 ; sh:class e:ProvenanceRecord ] .
e:ContentShape a sh:NodeShape ; sh:targetClass e:QualifiedContent ;
  sh:property [ sh:path e:hasValidity ; sh:minCount 1 ; sh:maxCount 1 ; sh:class e:TemporalContext ] ;
  sh:property [ sh:path e:hasApplicability ; sh:minCount 1 ; sh:maxCount 1 ; sh:class e:ApplicabilityContext ] ;
  sh:xone (
    [ sh:property [ sh:path e:hasAtom ; sh:minCount 1 ; sh:maxCount 1 ; sh:class e:AtomicContent ] ; sh:property [ sh:path e:hasExpression ; sh:maxCount 0 ] ]
    [ sh:property [ sh:path e:hasExpression ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI ] ; sh:property [ sh:path e:hasAtom ; sh:maxCount 0 ] ]
  ) .
e:QualificationShape a sh:NodeShape ; sh:targetClass e:TemporalContext, e:ApplicabilityContext ;
  sh:property [ sh:path e:qualificationState ; sh:minCount 1 ; sh:maxCount 1 ; sh:in (e:Specified e:Unknown e:NotApplicable) ] .
e:ProvenanceShape a sh:NodeShape ; sh:targetClass e:ProvenanceRecord ;
  sh:property [ sh:path e:sourceVersion ; sh:maxCount 1 ; sh:class e:SourceVersion ] ;
  sh:property [ sh:path e:sourceLocator ; sh:maxCount 1 ; sh:nodeKind sh:Literal ] .
```

These shapes are an illustrative exact-date subprofile, not complete foundational SHACL. The release implementation must additionally target all linked record nodes (including untyped targets reached by mandatory links), validate scientific roles and evidence assessments, enforce approval-specific source anchors and declared missing states, and permit offset date-times in the appropriate profile. Additional required checks: absolute registered IRI and correct predicate kind; assertion identity and content link; qualification-state/value consistency; temporal ordering and precision; source anchoring; provenance derivation links; scope typing; condition expression integrity; datatype and unit compatibility. OWL profile conformance, consistency and non-entailment are separate release gates. Shapes do not prove claims true. A missing explicit field may violate SHACL without making OWL inconsistent.

## 11. Traceability and acceptance tests

| Requirement | Competency questions | Acceptance test |
| --- | --- | --- |
| TMP-01–05 | CQ-02–04, CQ-26–28, CQ-75–77 | Boundary, availability, revision, unknown and atemporal fixtures |
| SCI-01–08 | CQ-05–10, CQ-29–37 | Specification-specific assumptions, lineage, intended/actual use, scoped equivalence |
| PRV-01–05 | CQ-10, CQ-19, CQ-43–45, CQ-79–80 | Independent source records, version and derivation recovery |
| EPI-01–04 | CQ-13–14, CQ-18, CQ-35, CQ-46–49 | Distinct kinds, assessments, competing claims and non-causality |
| CTX-01–07 | CQ-48–50, CQ-70–74, CQ-80, CQ-83 | Recover seven components and identity; no global promotion; qualification states |
| RDF-01–04 | CQ-51–53, CQ-74 | Parse, round trip, logical profile, projection recovery |
| SEM-04–06, FIN-01 | CQ-01, CQ-24–25 | Role assignments and relationship direction |
| MAT-01–07 | CQ-11–12, CQ-30, CQ-38–42, CQ-82 | Preserve expression, bindings, units; external mathematical checks |

Positive fixtures must include resource and literal atoms, two assertions of the same content, scoped variants, multi-source evidence and an atemporal theorem. Negative fixtures must include both object alternatives, absent required fields, reversed exact interval, invalid designator, incorrect unit and unsupported promotion. For non-entailment, use consistent fixtures and test the full import closure; absence of a stored triple alone is not a logical proof of non-entailment. Round trips must preserve RDF graph isomorphism, identity, datatypes and language tags (including a documented lexical normalisation policy). Neo4j projection must preserve assertion nodes, provenance, qualifier roles and explicit absence states; no silent conversion to unconditional edges.

## 12. Remediation disposition and release boundary

| Audit finding | Specification response | Outstanding verification |
| --- | --- | --- |
| AUD-01 | Atom/expression, qualified content and assertion identity (§2) | Scope and identity fixtures |
| AUD-02 | Contextual scientific roles (§6) | Role/non-entailment tests |
| AUD-03 | Typed AST and truth conditions (§2.1) | Grammar, cycle and nested round-trip tests |
| AUD-04 | Versioned registry (§3) | Registry and OWL non-entailment checks |
| AUD-06 | Temporal comparison and snapshot policy (§5) | Boundary, uncertainty and revision tests |
| AUD-07 | Projection disabled (§3) | Consistent OWL negative entailment tests |
| AUD-09 | Full recovery contract (§9) | Closure exporter and round-trip tests |
| AUD-10 | Complete contextual examples and extended candidate shapes (§8–10) | Full SHACL profiles, negative fixtures |
| AUD-11 | Later mathematical profile contract (§7) | Executable expression semantics and solver tests |
| AUD-12–14 | Scoped model comparison, approval provenance and assessment distinctions (§6–7) | Independent comparison and assessment tests |

Foundational F targets atomic and minimal Boolean compound content, temporal/contextual retrieval, scientific role identity, provenance and assessment structure. Quantified, modal, stochastic and executable mathematical profiles, full financial observations and Neo4j projection are later capabilities as allocated in ORS. No claim of full ontology validation follows from these examples. Persistent namespace registration, full OWL axioms, external import compatibility, complete shape implementation and regression infrastructure are outstanding. The subsequent governance revision must specify toolchain and release evidence. The seven-component interface is retained for utility, not claimed as an original semantic-web technique.

## References

- W3C, RDF 1.1 Concepts: https://www.w3.org/TR/rdf11-concepts/
- W3C, RDF 1.1 Semantics: https://www.w3.org/TR/rdf11-mt/
- W3C, OWL 2 Structural Specification: https://www.w3.org/TR/owl2-syntax/
- W3C, SPARQL 1.1 Query: https://www.w3.org/TR/sparql11-query/
- W3C, SHACL: https://www.w3.org/TR/shacl/
- W3C, OWL-Time: https://www.w3.org/TR/owl-time/
- W3C, PROV-O: https://www.w3.org/TR/prov-o/
