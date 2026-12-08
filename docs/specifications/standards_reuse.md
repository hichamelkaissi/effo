# EFFO — Foundational Standards and Reuse Assessment

| Field | Value |
|---|---|
| Document ID | EFFO-SRA-001 |
| Version | 0.2.0-draft |
| Status | Revised desk assessment; approval and compatibility tests pending |
| Repository path | `docs/specifications/standards_reuse.md` |
| Baseline | [Requirements](requirements.md) and [Competency questions](competency_questions.md), both 0.2.0-draft |

## 1. Purpose and decision policy

EFFO shall remain an independent, modular ontology of economics, finance and scientific knowledge. Reuse shall be determined by semantic fit, formal compatibility, coverage, maintainability, licensing and reproducibility, not by popularity or the number of available terms. This assessment is a desk review, not an audit of external OWL import closures. The recommendations below do not authorise imports or imply successful validation.

Decision vocabulary: **Adopt** means select a language or protocol as the proposed baseline; **Reuse** means use selected external terms with their original identifiers and semantics; **Extend** means add EFFO terms without altering external definitions; **Align** means document mappings without asserting identity by default; **Evaluate** means defer selection until evidence exists; **Independent** means specify EFFO semantics where the reviewed resources do not establish adequate coverage. All decisions are provisional until approval.

## 2. Standards register

| ID | Resource and baseline | Decision | Scope and limitation |
|---|---|---|---|
| S01 | [RDF 1.1](https://www.w3.org/TR/rdf11-concepts/), [Turtle](https://www.w3.org/TR/turtle/) | Adopt | Canonical interchange; ordinary triples, stable IRIs, typed literals. RDF datasets are permitted; graph names alone do not supply validity or assertion semantics. |
| S02 | [OWL 2 Direct Semantics (2012)](https://www.w3.org/TR/owl2-direct-semantics/), [Structural Specification](https://www.w3.org/TR/owl2-syntax/) | Adopt provisionally | OWL 2 DL for logical ontology modules; check global restrictions and datatype support across import closure. Not a general arithmetic, temporal or causal reasoner. |
| S03 | [SHACL (2017)](https://www.w3.org/TR/shacl/) | Adopt | Explicit data-graph validation with declared entailment configuration. SHACL failure is not necessarily OWL inconsistency. |
| S04 | [SPARQL 1.1 (2013)](https://www.w3.org/TR/sparql11-query/) | Adopt | Reproducible retrieval and fixture tests; query absence is not logical negation. |
| S05 | [OWL-Time](https://www.w3.org/TR/owl-time/), 2017 Recommendation as initial baseline; 2022 candidate draft separately evaluated | Reuse/extend | Instants, intervals, duration and temporal relations. EFFO specifies validity, observation, availability, recording and revision roles, precision and boundary conventions. |
| S06 | [PROV-O (2013)](https://www.w3.org/TR/prov-o/) | Reuse/extend | Entity/activity/agent provenance, attribution, derivation and qualified relations. Does not itself establish claim truth, scholarly priority or source reliability. |
| S07 | [QUDT](https://qudt.org/pages/QUDToverviewPage.html) | Selective reuse | Quantities, units and dimensions. Currency conversion needs dated rates, conventions and context; dimensionless quantities are not automatically semantically interchangeable. Pin exact release before import. |
| S08 | [SKOS (2009)](https://www.w3.org/TR/skos-reference/) | Selective reuse | Concept schemes, lexical labels and mappings. Do not treat broader as subclass or exactMatch as owl:sameAs. |
| S09 | [OpenMath](https://openmath.org/), [content dictionaries](https://openmath.org/cd/), [MathML 3](https://www.w3.org/TR/MathML3/) | Evaluate expression interchange | Preserve operator semantics and bindings; compare OpenMath and Content MathML on representative expressions. Neither alone defines economic applicability or proves theorems. |
| S10 | [FIBO](https://github.com/edmcouncil/fibo), [EDM overview](https://edmcouncil.org/financial-industry-business-ontology/) | Selective reuse/align | Financial contracts, entities, instruments and obligations. No wholesale import; examine definitions, closure, jurisdiction and semantic fit. |
| S11 | [BFO](https://basic-formal-ontology.org/), [ISO/IEC 21838-2:2021](https://committee.iso.org/standard/74572.html) | Evaluate | Candidate upper ontology; compare continuant/occurrent distinctions, roles, abstract mathematical objects and information objects. Do not assume conformance without demonstrating it. |
| S12 | [DOLCE](https://www.loa.istc.cnr.it/dolce/) | Evaluate | Candidate upper ontology; examine endurants, perdurants, qualities and abstract categories against EFFO fixtures. Exact distribution and licence require review. |
| S13 | [RDF 1.2 Concepts](https://www.w3.org/TR/rdf12-concepts/) | Monitor | Triple terms and reifiers may support later interchange; not required by initial baseline. Verify publication status and tool support before migration. |
| S14 | [Neo4j](https://neo4j.com/) | Downstream alignment | Property graph projection only; do not make its data model authoritative. Test semantic recovery, especially literals, assertion identity and qualifiers. |
| S15 | [Dublin Core Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) | Evaluate selective reuse | Bibliographic metadata; distinguish publication date from date of model introduction, and document author from intellectual contributor. |
| S16 | [W3C n-ary relations note](https://www.w3.org/TR/swbp-n-aryRelations/) | Adopt as candidate pattern | Model multi-party events and relations with typed resources; distinguish real-world relation instances from claims about those instances. |

| S17 | [Nanopublication guidelines](https://nanopub.net/docs/guidelines/) | Evaluate export pattern | Separate assertion, derivation and publication metadata in named graphs; do not merge claim graphs into accepted facts. Test scope and identity recovery. |
| S18 | [Scientific Super-Pattern (2021)](https://doi.org/10.1145/3460210.3493561) | Compare/align | Quantified high-level scientific claims; higher-order interpretation is not automatically OWL DL entailment. |
| S19 | [Semantic Units (2024)](https://doi.org/10.1186/s13326-024-00310-5), [framework (2026)](https://doi.org/10.1038/s41597-026-07588-3) | Compare/align | Identifiable statement and compound units; compare partitioning, scope, identity, polarity and epistemic status. |
| S20 | [Wikibase data model](https://www.mediawiki.org/wiki/Wikibase/DataModel), [Wikidata qualifiers](https://www.wikidata.org/wiki/Wikidata:Data_model) | Compare only | Qualifiers, references, rank and value states; rank is not a calibrated truth probability. |
| S21 | [Ontology of Mathematical Modeling Based on Interval Data (2022)](https://doi.org/10.1155/2022/8062969) | Compare/align | Model construction, equations, parameters and application; evaluate transfer from interval-data modelling rather than assuming general coverage. |
| S22 | [OntoMathPRO (2022)](https://doi.org/10.1134/S1064562422700016), [formal model update (2023)](https://arxiv.org/abs/2303.13542) | Evaluate selective alignment | Mathematical vocabulary and reified relations; inspect actual artefact and binding semantics before reuse. |
| S23 | [OntoMODEL (2010)](https://pubs.acs.org/iecred/article/49/17/7758/1218813/OntoMODEL-Ontological-Mathematical-Modeling) | Compare only | Mathematical modelling knowledge and computational interfaces; verify artefact and scope before mapping. |

## 3. Upper ontology decision gate

BFO and DOLCE are alternatives for assessment, not simultaneous mandatory dependencies. A minimal EFFO-defined upper layer with explicit external mappings is also an option. Compare the three approaches on the same fixtures: agent versus role; enduring entity versus event; obligation versus report; model family versus specification; mathematical function versus notation; claim versus evidence; hypothetical scenario versus observed state. For each, record definitions, identity and dependence assumptions, classification, prohibited entailments, expressivity gaps, import burden and migration consequences. Select the option with justified semantics and passing representative tests, not a numerical score unsupported by evidence. The current OC draft proposes a minimal EFFO foundation. Retain it as a provisional implementation direction, not a proven superior choice. BFO and DOLCE remain comparison candidates; no conformance or import is approved here.

## 4. Contextual representation candidates

The seven-component abstraction remains an atomic assertion interface, not a universal grammar or identity key. Distinguish atomic content, qualified proposition, assertion record, contextual scientific role and evidence assessment. Truth-relevant time and conditions belong to proposition scope; attribution and recording metadata belong to assertion records. It is not a seven-field RDF syntax. Distinguish a proposition, a contextual assertion of it, an evidence record and a relation/event in the world. The preferred prototype is a typed assertion resource with an explicit proposition reference and separate context resources; use n-ary relation nodes for genuine multi-party relations. Test this against conventional RDF reification (which does not itself assert the quoted proposition), named graphs (useful for grouping but insufficient for individual assertion identity), and RDF 1.2 triple terms (future adapter). Avoid treating arbitrary predicates as OWL object-property individuals without an explicit OWL DL-compatible mapping; metadata about a predicate does not automatically inherit its logical semantics.

Required fixtures: conflicting assertions with distinct sources; two validity intervals for one proposition; multiple evidence records for one assertion; atemporal theorem with dated publication; model-specific assumption; multi-party loan. Reject any encoding that accidentally asserts contested or conditional propositions unconditionally. The revised CKR shall define the exact RDF encoding and recovery rules. Automatic fact projection is disabled for the foundational profile. A predicate designator is a distinct resource; its registry shall specify the denoted absolute IRI, object/data/class-membership mode, direction, argument contract and version. OWL punning does not transfer property semantics to an individual. Quoted arguments must not acquire domain/range types merely from quotation (CQ-74).

## 5. Domain and scientific semantics

FIBO is a candidate for selected financial terms, not the whole foundation. Identify canonical financial obligation, legal entity and contract concepts first; test direction, identity, legal context and consistency with accounting views before importing. Regulatory rule applicability, valuation scope, risk and macroeconomic mechanisms require their own explicit semantics and later domain-standard assessments. XBRL, SDMX, ISO 20022 and LEI are deferred domain/data integration candidates, not foundational dependencies.

Scientific knowledge requires model family, model specification, assumptions, equations, results, proofs, methods, intended uses, actual applications, limitations, scholarly contributions and conditional relationships among ideas. PROV-O and Dublin Core may support provenance; mathematical interchange formats support expression structure; neither replaces these scientific distinctions. Specify EFFO semantics provisionally, then perform targeted literature and ontology review before claiming independent novelty or finalising terms. This desk review does not establish that no existing scientific ontology covers these concepts.

### 5.1. Scientific representation comparison (AUD-16)

This targeted desk review adds established precedents, not a systematic novelty review. Sources S17–S23 were checked against the linked project documentation, publisher descriptions or abstracts on 8 December 2026. Exact ontology distributions and licences remain unverified.

| Candidate | Established overlap | EFFO comparison fixture | Decision boundary |
|---|---|---|---|
| S17 | Claim packaging, provenance and publication metadata | Same qualified proposition, two sources, independent assessment records | Export only after reversible graph mapping; publication identity is not proposition identity. |
| S18 | Structured, quantified scientific relationships | Conditional claim with quantified population and model scope | Preserve quantification; defer unsupported operators explicitly rather than flattening them. |
| S19 | Identifiable statement/compound units and semantic granularity | Nested negation; shared atom; multiple contexts | Test identity and graph-partition assumptions; no equivalence asserted. |
| S20 | Restrictive and descriptive qualifiers, references and rank | Rating revisions and conflicting claims | Compare qualifier distinctions; ranks must not trigger unconditional inference. |
| S21 | Model equations, parameters, assumptions and use | Model family with incompatible specifications | Compare contextual scientific roles and application identity. |
| S22 | Mathematical objects and reified relations | Bound-variable rename, scoped symbol and operator | Select only semantically justified terms; expression semantics require separate profile. |
| S23 | Declarative model knowledge and procedural computation | Solver invocation with assumptions and recorded result | Compare separation of ontology and execution; no pharmaceutical-specific import. |

### 5.2. Upper-category comparison (AUD-15)

BFO 2020 artefacts: [official repository](https://github.com/BFO-ontology/BFO-2020). DOLCE: [official overview](https://www.loa.istc.cnr.it/dolce/overview.html), which distinguishes the original first-order axiomatization from implementations. Pin a particular OWL artefact before testing either; do not equate a first-order theory with its OWL approximation.

| Fixture | BFO candidate interpretation | DOLCE candidate interpretation | EFFO test and unresolved issue |
|---|---|---|---|
| Bank persists through leadership change | Continuant | Endurant | Preserve legal identity; neither category alone defines merger identity. |
| Payment occurs at a time | Occurrent | Perdurant | Distinguish event from its record and participants. |
| Creditor role changes | Role dependent on bearer | Investigate role/social-object patterns in selected distribution | Role change must not force a new bearer identity. |
| Model and two published carriers | Investigate information-content extension | Investigate abstract/social object categories | Same content may appear in distinct carriers; no forced equality of carriers. |
| Mathematical function versus inscription | No core mapping approved | Investigate abstract category | Do not identify symbol or document with function. |
| Proposition versus asserted report | Requires dedicated claim semantics | Requires dedicated claim semantics | Conflicting attributed reports do not establish contradiction in accepted facts. |

These are candidate interpretations, not tested subclass/equivalence axioms. Compare versions, explicit definitions, positive and negative entailments, and import costs before adopting a mapping. No full BFO/DOLCE alignment is required for the initial experimental slice; any actual reuse must pass the gates below.

## 6. Compatibility and licensing gates

For every external artefact proposed for reuse, record its exact release, ontology IRI, source URL, checksum or commit, import closure, licence and attribution obligations, selected terms, mapping rationale, responsible reviewer and test report. Keep upstream identifiers and original licence notices. FIBO publishes MIT licensing in its [contribution guidance](https://spec.edmcouncil.org/fibo/page/how-to-contribute); QUDT's [data site](https://data.qudt.org/) identifies CC BY 4.0. Verify the specific imported artefact's licence rather than treating these statements as blanket clearance. W3C specifications and their machine-readable artefacts may have different applicable terms. The EFFO MIT licence applies to original EFFO material, not automatically to dependencies.

Before import approval: resolve and pin dependencies locally; check OWL profile and consistency; inspect unintended unsatisfiable classes; run mapped positive and negative entailment fixtures; validate shapes under a declared regime; test semantic round-trip; review licence and attribution; record acceptance or rejection. A mapping-only dependency must still have version and semantic rationale. No external artefacts have been imported or tested in this assessment.

### 6.1. Operational gates (AUD-04, AUD-17–19)

- Record artefact URL, immutable version/commit and SHA-256, ontology/version IRIs, transitive dependencies, licence and notice, selected terms, mapping type, reviewer and decision. Unresolved items block import approval. Keep original EFFO MIT licensing separate.
- Use a temporary controlled namespace for prototypes until permanent namespace control and resolution are demonstrated. Resolve imports from a pinned offline catalogue; fail closed on missing or mismatched artefacts. Separate normative OWL, SHACL shapes, fixture data and mapping modules.
- For each import or bridge, check OWL 2 DL profile, consistency and named-class satisfiability. Declare the graph and entailment regime for SHACL and SPARQL; test expected multiplicity and non-entailment on consistent inputs. Acyclic imports do not prove conservative extension.
- Record a bounded baseline signature and positive/negative entailments, compare before and after extension, and approve intentional changes. Finite regression does not prove logical conservativity.
- For temporal reuse, test precision, endpoint statuses, half-open intervals where applicable, audience-specific availability and historical revision cutoffs; OWL-Time does not supply the complete retrieval policy.
- For mathematics, compare expression round-trips, binding/capture, operator dictionaries, units and unsupported constructs; solver/proof checks are later-profile obligations. For Neo4j and nanopublication exports, explicitly declare supported scope and reject loss of truth-relevant qualifiers, record identities or literal lexical information.

## 7. Requirement-to-strategy traceability

Each row identifies a proposed primary strategy for the requirement family, not demonstrated coverage. Individual requirement and competency question mappings are generated in Appendix A from the companion documents. A standard may contribute to a requirement without satisfying it on its own.

| Family | Candidate resources | Residual EFFO work |
|---|---|---|
| SEM | S01, S02, S08, S11, S12, S16, S19 | Identity, categories, roles, relation semantics, unknown values |
| TMP | S05, S06, S20 | Multiple temporal roles, imprecision, revisions and availability |
| SCI | S06, S09, S15, S18, S19, S21, S22, S23 | Scientific objects, lineage, applicability, empirical context |
| MAT | S07, S09, S02, S21, S22, S23 | Scoped symbols, mathematical categories and executable checks |
| PRV | S06, S15, S17 | Claim anchors, contribution roles, source versions and derivation |
| EPI | S02, S06, S16, S18, S19, S20 | Epistemic distinctions, uncertainty, causal scope and competing claims |
| CTX | S01, S05, S06, S16, S13, S17, S18, S19, S20 | Assertion identity, contextual semantics and safe recovery |
| RDF | S01, S02, S03, S04, S14, S17 | Separation of semantics and validation, projection tests |
| FIN | S10, S07, S05, S16 | Economic concepts, accounting scope, conditional mechanisms and rules |
| MOD | S02, S08, S01, S11, S12 | Import policy, bridge mappings, candidate promotion |
| QA | S02, S03, S04 | Versioning, licence inventory, reproducible tests and governance |

## 8. Release decisions and next steps

Retain RDF 1.1/Turtle, OWL 2 DL, SHACL and SPARQL 1.1 as the proposed minimum. Evaluate OWL-Time and PROV-O at term level; no mandatory external import is authorised by this document. Keep the minimal EFFO upper layer provisional. Defer expression format selection, financial domain imports, Neo4j and alternative interchange adapters until their corresponding capability profiles. The foundational profile F contains 47 requirements; later profile L contains 22. Mixed questions require split test contracts. Scope remains subject to approval.

AUD-15 and AUD-16 have desk-review remediation only; actual comparative artefact tests and mapping approval are pending. AUD-04, AUD-17–19 have additional policy requirements here; implementation and execution evidence remain pending. Do not claim novelty or validated compatibility. Revise OC, CKR and EGS next; reconcile all decisions before releasing an ontology.

## Appendix A. Individual requirement traceability

Candidate sets below are family-level screening, not evidence that each resource satisfies each requirement. F/L is copied from the revised ORS/CQ planning profile. All tests remain unexecuted.

| Requirement | Candidate resources | Acceptance scenarios | Profile | Status |
|---|---|---|---|---|
| SEM-01 | S01, S02, S08, S11, S12, S16, S19 | CQ-21 | F | NOT_RUN |
| SEM-02 | S01, S02, S08, S11, S12, S16, S19 | CQ-01, CQ-21, CQ-71 | F | NOT_RUN |
| SEM-03 | S01, S02, S08, S11, S12, S16, S19 | CQ-22, CQ-23, CQ-78 | F | NOT_RUN |
| SEM-04 | S01, S02, S08, S11, S12, S16, S19 | CQ-24, CQ-74 | F | NOT_RUN |
| SEM-05 | S01, S02, S08, S11, S12, S16, S19 | CQ-16 | F | NOT_RUN |
| SEM-06 | S01, S02, S08, S11, S12, S16, S19 | CQ-01, CQ-24, CQ-25 | F | NOT_RUN |
| SEM-07 | S01, S02, S08, S11, S12, S16, S19 | CQ-01 | F | NOT_RUN |
| TMP-01 | S05, S06, S20 | CQ-02 | F | NOT_RUN |
| TMP-02 | S05, S06, S20 | CQ-03, CQ-04, CQ-27, CQ-75, CQ-76, CQ-77 | F | NOT_RUN |
| TMP-03 | S05, S06, S20 | CQ-04, CQ-44, CQ-77 | F | NOT_RUN |
| TMP-04 | S05, S06, S20 | CQ-02, CQ-26, CQ-50, CQ-75 | F | NOT_RUN |
| TMP-05 | S05, S06, S20 | CQ-18, CQ-28 | F | NOT_RUN |
| SCI-01 | S06, S09, S15, S18, S19, S21, S22, S23 | CQ-05, CQ-29, CQ-78 | F | NOT_RUN |
| SCI-02 | S06, S09, S15, S18, S19, S21, S22, S23 | CQ-05, CQ-09, CQ-30, CQ-47, CQ-71, CQ-78 | F | NOT_RUN |
| SCI-03 | S06, S09, S15, S18, S19, S21, S22, S23 | CQ-06, CQ-07, CQ-31, CQ-32, CQ-78 | L | NOT_RUN |
| SCI-04 | S06, S09, S15, S18, S19, S21, S22, S23 | CQ-08, CQ-33 | L | NOT_RUN |
| SCI-05 | S06, S09, S15, S18, S19, S21, S22, S23 | CQ-09, CQ-34 | L | NOT_RUN |
| SCI-06 | S06, S09, S15, S18, S19, S21, S22, S23 | CQ-35 | L | NOT_RUN |
| SCI-07 | S06, S09, S15, S18, S19, S21, S22, S23 | CQ-10, CQ-36 | L | NOT_RUN |
| SCI-08 | S06, S09, S15, S18, S19, S21, S22, S23 | CQ-13, CQ-37 | L | NOT_RUN |
| MAT-01 | S07, S09, S02, S21, S22, S23 | CQ-11, CQ-30, CQ-38, CQ-82 | L | NOT_RUN |
| MAT-02 | S07, S09, S02, S21, S22, S23 | CQ-11, CQ-38, CQ-82 | L | NOT_RUN |
| MAT-03 | S07, S09, S02, S21, S22, S23 | CQ-12, CQ-39 | L | NOT_RUN |
| MAT-04 | S07, S09, S02, S21, S22, S23 | CQ-40 | L | NOT_RUN |
| MAT-05 | S07, S09, S02, S21, S22, S23 | CQ-12, CQ-41 | L | NOT_RUN |
| MAT-06 | S07, S09, S02, S21, S22, S23 | CQ-42, CQ-82 | L | NOT_RUN |
| MAT-07 | S07, S09, S02, S21, S22, S23 | CQ-42, CQ-82 | L | NOT_RUN |
| PRV-01 | S06, S15, S17 | CQ-43, CQ-79 | F | NOT_RUN |
| PRV-02 | S06, S15, S17 | CQ-10, CQ-44 | F | NOT_RUN |
| PRV-03 | S06, S15, S17 | CQ-13, CQ-45 | F | NOT_RUN |
| PRV-04 | S06, S15, S17 | CQ-19, CQ-79 | F | NOT_RUN |
| PRV-05 | S06, S15, S17 | CQ-45, CQ-46, CQ-80 | F | NOT_RUN |
| EPI-01 | S02, S06, S16, S18, S19, S20 | CQ-18, CQ-35, CQ-47, CQ-71 | F | NOT_RUN |
| EPI-02 | S02, S06, S16, S18, S19, S20 | CQ-37, CQ-46 | F | NOT_RUN |
| EPI-03 | S02, S06, S16, S18, S19, S20 | CQ-13, CQ-49 | F | NOT_RUN |
| EPI-04 | S02, S06, S16, S18, S19, S20 | CQ-14, CQ-58 | L | NOT_RUN |
| CTX-01 | S01, S05, S06, S16, S13, S17, S18, S19, S20 | CQ-02, CQ-48, CQ-73, CQ-83 | F | NOT_RUN |
| CTX-02 | S01, S05, S06, S16, S13, S17, S18, S19, S20 | CQ-45, CQ-49, CQ-70 | F | NOT_RUN |
| CTX-03 | S01, S05, S06, S16, S13, S17, S18, S19, S20 | CQ-15, CQ-33, CQ-49, CQ-59, CQ-70, CQ-72, CQ-74 | F | NOT_RUN |
| CTX-04 | S01, S05, S06, S16, S13, S17, S18, S19, S20 | CQ-26, CQ-28, CQ-50 | F | NOT_RUN |
| CTX-05 | S01, S05, S06, S16, S13, S17, S18, S19, S20 | CQ-73, CQ-83 | F | NOT_RUN |
| CTX-06 | S01, S05, S06, S16, S13, S17, S18, S19, S20 | CQ-72 | F | NOT_RUN |
| CTX-07 | S01, S05, S06, S16, S13, S17, S18, S19, S20 | CQ-48, CQ-80, CQ-83 | F | NOT_RUN |
| RDF-01 | S01, S02, S03, S04, S14, S17 | CQ-48, CQ-51, CQ-83 | F | NOT_RUN |
| RDF-02 | S01, S02, S03, S04, S14, S17 | CQ-52, CQ-67 | F | NOT_RUN |
| RDF-03 | S01, S02, S03, S04, S14, S17 | CQ-53 | L | NOT_RUN |
| RDF-04 | S01, S02, S03, S04, S14, S17 | CQ-67, CQ-74 | F | NOT_RUN |
| FIN-01 | S10, S07, S05, S16 | CQ-01, CQ-25, CQ-54 | L | NOT_RUN |
| FIN-02 | S10, S07, S05, S16 | CQ-55, CQ-56 | L | NOT_RUN |
| FIN-03 | S10, S07, S05, S16 | CQ-57 | L | NOT_RUN |
| FIN-04 | S10, S07, S05, S16 | CQ-58 | L | NOT_RUN |
| FIN-05 | S10, S07, S05, S16 | CQ-15, CQ-59 | L | NOT_RUN |
| MOD-01 | S02, S08, S01, S11, S12 | CQ-17 | F | NOT_RUN |
| MOD-02 | S02, S08, S01, S11, S12 | CQ-60 | F | NOT_RUN |
| MOD-03 | S02, S08, S01, S11, S12 | CQ-07, CQ-17, CQ-31, CQ-61 | L | NOT_RUN |
| MOD-04 | S02, S08, S01, S11, S12 | CQ-62, CQ-81 | F | NOT_RUN |
| MOD-05 | S02, S08, S01, S11, S12 | CQ-20 | L | NOT_RUN |
| MOD-06 | S02, S08, S01, S11, S12 | CQ-63 | F | NOT_RUN |
| QA-01 | S02, S03, S04 | CQ-64 | F | NOT_RUN |
| QA-02 | S02, S03, S04 | CQ-65, CQ-66 | F | NOT_RUN |
| QA-03 | S02, S03, S04 | CQ-67 | F | NOT_RUN |
| QA-04 | S02, S03, S04 | CQ-68, CQ-80 | F | NOT_RUN |
| QA-05 | S02, S03, S04 | CQ-23 | F | NOT_RUN |
| QA-06 | S02, S03, S04 | CQ-62, CQ-69, CQ-81 | F | NOT_RUN |
| QA-07 | S02, S03, S04 | CQ-63 | F | NOT_RUN |
| QA-08 | S02, S03, S04 | CQ-52, CQ-69 | F | NOT_RUN |
| QA-09 | S02, S03, S04 | CQ-68 | F | NOT_RUN |
| QA-10 | S02, S03, S04 | CQ-67, CQ-79 | F | NOT_RUN |
| QA-11 | S02, S03, S04 | CQ-68, CQ-72, CQ-80 | F | NOT_RUN |

## Appendix B. Revision record

Preserved S01–S16; added S17–S23. Updated the requirement/CQ matrix from the revised planning manifest, added scientific precedent comparison, provisional upper-category comparison, predicate registry safeguards and operational compatibility gates. No imported ontology, reasoner result, licence clearance or independent expert approval is claimed. Original 0.1.0 draft remains unchanged.
