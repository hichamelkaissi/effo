# EFFO — Foundational Standards and Reuse Assessment

| Field | Value |
|---|---|
| Document ID | EFFO-SRA-001 |
| Version | 0.1.0-draft |
| Status | Preliminary assessment for review; compatibility tests pending |
| Repository path | `docs/specifications/standards_reuse.md` |
| Baseline | [Requirements](requirements.md) and [Competency questions](competency_questions.md), both 0.1.0-draft |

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

## 3. Upper ontology decision gate

BFO and DOLCE are alternatives for assessment, not simultaneous mandatory dependencies. A minimal EFFO-defined upper layer with explicit external mappings is also an option. Compare the three approaches on the same fixtures: agent versus role; enduring entity versus event; obligation versus report; model family versus specification; mathematical function versus notation; claim versus evidence; hypothetical scenario versus observed state. For each, record definitions, identity and dependence assumptions, classification, prohibited entailments, expressivity gaps, import burden and migration consequences. Select the option with justified semantics and passing representative tests, not a numerical score unsupported by evidence. The final decision belongs to Step 0.4; no upper ontology is selected here.

## 4. Contextual representation candidates

The seven-component abstraction in the ORS remains unchanged. It is not a seven-field RDF syntax. Distinguish a proposition, a contextual assertion of it, an evidence record and a relation/event in the world. The preferred prototype is a typed assertion resource with an explicit proposition reference and separate context resources; use n-ary relation nodes for genuine multi-party relations. Test this against conventional RDF reification (which does not itself assert the quoted proposition), named graphs (useful for grouping but insufficient for individual assertion identity), and RDF 1.2 triple terms (future adapter). Avoid treating arbitrary predicates as OWL object-property individuals without an explicit OWL DL-compatible mapping; metadata about a predicate does not automatically inherit its logical semantics.

Required fixtures: conflicting assertions with distinct sources; two validity intervals for one proposition; multiple evidence records for one assertion; atemporal theorem with dated publication; model-specific assumption; multi-party loan. Reject any encoding that accidentally asserts contested or conditional propositions unconditionally. Step 0.5 shall define the exact RDF encoding and recovery rules.

## 5. Domain and scientific semantics

FIBO is a candidate for selected financial terms, not the whole foundation. Identify canonical financial obligation, legal entity and contract concepts first; test direction, identity, legal context and consistency with accounting views before importing. Regulatory rule applicability, valuation scope, risk and macroeconomic mechanisms require their own explicit semantics and later domain-standard assessments. XBRL, SDMX, ISO 20022 and LEI are deferred domain/data integration candidates, not foundational dependencies.

Scientific knowledge requires model family, model specification, assumptions, equations, results, proofs, methods, intended uses, actual applications, limitations, scholarly contributions and conditional relationships among ideas. PROV-O and Dublin Core may support provenance; mathematical interchange formats support expression structure; neither replaces these scientific distinctions. Specify EFFO semantics provisionally, then perform targeted literature and ontology review before claiming independent novelty or finalising terms. This desk review does not establish that no existing scientific ontology covers these concepts.

## 6. Compatibility and licensing gates

For every external artefact proposed for reuse, record its exact release, ontology IRI, source URL, checksum or commit, import closure, licence and attribution obligations, selected terms, mapping rationale, responsible reviewer and test report. Keep upstream identifiers and original licence notices. FIBO publishes MIT licensing in its [contribution guidance](https://spec.edmcouncil.org/fibo/page/how-to-contribute); QUDT's [data site](https://data.qudt.org/) identifies CC BY 4.0. Verify the specific imported artefact's licence rather than treating these statements as blanket clearance. W3C specifications and their machine-readable artefacts may have different applicable terms. The EFFO MIT licence applies to original EFFO material, not automatically to dependencies.

Before import approval: resolve and pin dependencies locally; check OWL profile and consistency; inspect unintended unsatisfiable classes; run mapped positive and negative entailment fixtures; validate shapes under a declared regime; test semantic round-trip; review licence and attribution; record acceptance or rejection. A mapping-only dependency must still have version and semantic rationale. No external artefacts have been imported or tested in this assessment.

## 7. Requirement-to-strategy traceability

Each row identifies a proposed primary strategy for the requirement family, not demonstrated coverage. Individual requirement and competency question mappings are generated in Appendix A from the companion documents. A standard may contribute to a requirement without satisfying it on its own.

| Family | Candidate resources | Residual EFFO work |
|---|---|---|
| SEM | S01,S02,S08,S11,S12,S16 | Identity, categories, roles, relation semantics, unknown values |
| TMP | S05,S06 | Multiple temporal roles, imprecision, revisions and availability |
| SCI | S06,S09,S15 | Scientific objects, lineage, applicability, empirical context |
| MAT | S07,S09,S02 | Scoped symbols, mathematical categories and executable checks |
| PRV | S06,S15 | Claim anchors, contribution roles, source versions and derivation |
| EPI | S02,S06,S16 | Epistemic distinctions, uncertainty, causal scope and competing claims |
| CTX | S01,S05,S06,S16,S13 | Assertion identity, contextual semantics and safe recovery |
| RDF | S01,S02,S03,S04,S14 | Separation of semantics and validation, projection tests |
| FIN | S10,S07,S05,S16 | Economic concepts, accounting scope, conditional mechanisms and rules |
| MOD | S02,S08,S01 | Import policy, bridge mappings, candidate promotion |
| QA | S02,S03,S04 | Versioning, licence inventory, reproducible tests and governance |

## 8. Release decisions and next steps

Propose RDF 1.1/Turtle, OWL 2 DL, SHACL and SPARQL 1.1 as the baseline subject to approval. Prioritise small OWL-Time and PROV-O reuse prototypes; assess QUDT and SKOS selectively. Defer wholesale financial imports, upper ontology selection, expression format commitment and RDF 1.2 adoption. Keep the ontology independent of Neo4j. Do not claim validated compatibility, full requirement satisfaction or originality on the basis of this review.

Step 0.4: formalise ontological commitments, including identity criteria, category boundaries, dependence, roles, model versus reality, assertion versus evidence, and the upper ontology decision. Step 0.5: specify contextual statement encoding. Step 0.6: establish engineering and governance policy. Then implement and execute the relevant tests before a foundational release.

## Appendix A. Individual requirement traceability

| Requirement | Candidate resources (family-level screening) | Existing acceptance scenarios | Status |
|---|---|---|---|
| SEM-01 | S01, S02, S08, S11, S12, S16 | CQ-21 | Untested |
| SEM-02 | S01, S02, S08, S11, S12, S16 | CQ-01, CQ-21 | Untested |
| SEM-03 | S01, S02, S08, S11, S12, S16 | CQ-22, CQ-23 | Untested |
| SEM-04 | S01, S02, S08, S11, S12, S16 | CQ-24 | Untested |
| SEM-05 | S01, S02, S08, S11, S12, S16 | CQ-16 | Untested |
| SEM-06 | S01, S02, S08, S11, S12, S16 | CQ-01, CQ-24, CQ-25 | Untested |
| TMP-01 | S05, S06 | CQ-02 | Untested |
| TMP-02 | S05, S06 | CQ-03, CQ-04, CQ-27 | Untested |
| TMP-03 | S05, S06 | CQ-04, CQ-44 | Untested |
| TMP-04 | S05, S06 | CQ-02, CQ-26, CQ-50 | Untested |
| TMP-05 | S05, S06 | CQ-18, CQ-28 | Untested |
| SCI-01 | S06, S09, S15 | CQ-05, CQ-29 | Untested |
| SCI-02 | S06, S09, S15 | CQ-05, CQ-09, CQ-30 | Untested |
| SCI-03 | S06, S09, S15 | CQ-06, CQ-07, CQ-31, CQ-32 | Untested |
| SCI-04 | S06, S09, S15 | CQ-08, CQ-33 | Untested |
| SCI-05 | S06, S09, S15 | CQ-09, CQ-34 | Untested |
| SCI-06 | S06, S09, S15 | CQ-35 | Untested |
| SCI-07 | S06, S09, S15 | CQ-10, CQ-36 | Untested |
| SCI-08 | S06, S09, S15 | CQ-13, CQ-37 | Untested |
| MAT-01 | S07, S09, S02 | CQ-11, CQ-30, CQ-38 | Untested |
| MAT-02 | S07, S09, S02 | CQ-11, CQ-38 | Untested |
| MAT-03 | S07, S09, S02 | CQ-12, CQ-39 | Untested |
| MAT-04 | S07, S09, S02 | CQ-40 | Untested |
| MAT-05 | S07, S09, S02 | CQ-12, CQ-41 | Untested |
| MAT-06 | S07, S09, S02 | CQ-42 | Untested |
| PRV-01 | S06, S15 | CQ-43 | Untested |
| PRV-02 | S06, S15 | CQ-10, CQ-44 | Untested |
| PRV-03 | S06, S15 | CQ-13, CQ-45 | Untested |
| PRV-04 | S06, S15 | CQ-19 | Untested |
| EPI-01 | S02, S06, S16 | CQ-18, CQ-35, CQ-47 | Untested |
| EPI-02 | S02, S06, S16 | CQ-37, CQ-46 | Untested |
| EPI-03 | S02, S06, S16 | CQ-13, CQ-49 | Untested |
| EPI-04 | S02, S06, S16 | CQ-14, CQ-58 | Untested |
| CTX-01 | S01, S05, S06, S16, S13 | CQ-02, CQ-48 | Untested |
| CTX-02 | S01, S05, S06, S16, S13 | CQ-45, CQ-49 | Untested |
| CTX-03 | S01, S05, S06, S16, S13 | CQ-15, CQ-33, CQ-49, CQ-59 | Untested |
| CTX-04 | S01, S05, S06, S16, S13 | CQ-26, CQ-28, CQ-50 | Untested |
| RDF-01 | S01, S02, S03, S04, S14 | CQ-48, CQ-51 | Untested |
| RDF-02 | S01, S02, S03, S04, S14 | CQ-52, CQ-67 | Untested |
| RDF-03 | S01, S02, S03, S04, S14 | CQ-53 | Untested |
| FIN-01 | S10, S07, S05, S16 | CQ-01, CQ-25, CQ-54 | Untested |
| FIN-02 | S10, S07, S05, S16 | CQ-55, CQ-56 | Untested |
| FIN-03 | S10, S07, S05, S16 | CQ-57 | Untested |
| FIN-04 | S10, S07, S05, S16 | CQ-58 | Untested |
| FIN-05 | S10, S07, S05, S16 | CQ-15, CQ-59 | Untested |
| MOD-01 | S02, S08, S01 | CQ-17 | Untested |
| MOD-02 | S02, S08, S01 | CQ-60 | Untested |
| MOD-03 | S02, S08, S01 | CQ-07, CQ-17, CQ-31, CQ-61 | Untested |
| MOD-04 | S02, S08, S01 | CQ-62 | Untested |
| MOD-05 | S02, S08, S01 | CQ-20 | Untested |
| MOD-06 | S02, S08, S01 | CQ-63 | Untested |
| QA-01 | S02, S03, S04 | CQ-64 | Untested |
| QA-02 | S02, S03, S04 | CQ-65, CQ-66 | Untested |
| QA-03 | S02, S03, S04 | CQ-67 | Untested |
| QA-04 | S02, S03, S04 | CQ-68 | Untested |
| QA-05 | S02, S03, S04 | CQ-23 | Untested |
| QA-06 | S02, S03, S04 | CQ-62, CQ-69 | Untested |
| QA-07 | S02, S03, S04 | CQ-63 | Untested |
| QA-08 | S02, S03, S04 | CQ-52, CQ-69 | Untested |

All 59 requirement IDs and all 69 competency-question IDs are represented in this traceability table. Candidate lists are screening sets, not claims that every listed resource addresses every requirement.
