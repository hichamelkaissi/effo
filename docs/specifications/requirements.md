# EFFO — Ontology Requirements Specification

| Field | Value |
| --- | --- |
| Project | Economic & Financial Foundational Ontology (EFFO) |
| Document ID | EFFO-ORS-001 |
| Version | 0.1.0-draft |
| Status | Draft for review |
| Repository path | `docs/specifications/requirements.md` |
| Scope | Ontology requirements, not implementation |

## 1. Purpose

EFFO shall provide a formal, modular, extensible and machine-interpretable representation of economics and finance. It shall represent both economic reality and the scientific knowledge used to describe, explain and analyse that reality, together with the contexts in which statements hold.

EFFO is an independent ontology project. Supporting OmniFin is an intended application, not a restriction on the ontology's scope or a dependency on any particular language model, graph database or training framework.

## 2. Scope

The intended long-term scope encompasses economics and finance, including microeconomics, macroeconomics, econometrics, accounting, banking, corporate finance, asset pricing, mathematical finance, game theory, financial networks, risk and regulation. This is an extensible scope, not a claim of exhaustive coverage in the first release.

Three complementary dimensions shall be supported:

1. **Domain reality:** agents, resources, institutions, contracts, obligations, events, processes, states and their relationships.
2. **Scientific knowledge:** concepts, definitions, theories, models, specifications, assumptions, mathematical expressions, results, methods, applications and limitations.
3. **Context:** time, provenance, applicability, epistemic status and uncertainty.

The ontology is distinct from a populated knowledge graph. Corpus parsing, extraction algorithms, database deployment, LLM training, retrieval and mathematical solvers are outside the implementation scope of this specification; their interoperability needs inform its requirements.

## 3. Normative terminology

**MUST** denotes a mandatory requirement for the applicable release; **SHOULD** denotes a recommended requirement whose omission must be justified; **MAY** denotes an optional capability. Requirements are identified by stable IDs. The requirements below are proposed for approval; they do not imply existing implementation or validation.

## 4. Functional and semantic requirements

### 4.1 Foundations and identity

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| SEM-01 | EFFO MUST define its fundamental categories, identity criteria and ontological commitments. | Reviewed definitions, examples and counterexamples. |
| SEM-02 | Classes, individuals, roles, relations and information objects MUST be distinguished where semantically relevant. | Fixtures distinguish a bank, its lender role, a loan and a report about the loan. |
| SEM-03 | Canonical terms MUST have stable IRIs, definitions and human-readable labels. Synonymy MUST NOT imply identity without justification. | Identifier uniqueness and annotation tests; ambiguous-term fixtures. |
| SEM-04 | Relationships MUST have explicit meanings, permitted arguments and applicable logical characteristics. | Property documentation and positive/negative inference tests. |
| SEM-05 | Missing information MUST NOT be silently interpreted as false, zero or inapplicable. | Open-world and incomplete-data tests. |
| SEM-06 | Multi-party relationships, roles and events MUST be representable without losing participants or their distinct roles. | Loan fixture with lender, borrower, obligation and currency. |

### 4.2 Temporal representation

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| TMP-01 | Time MUST be first-class for time-dependent relationships, events and observations, with support for instants and intervals. | Historical rating and event fixtures. |
| TMP-02 | Valid time, observation/reference time, publication/availability time, and knowledge-base recording time MUST be distinguishable. | As-of and historically available-information queries return different expected results. |
| TMP-03 | Revisions and supersession MUST preserve historical information and distinguish correction from real-world change. | Revised observation fixture retains prior reported value. |
| TMP-04 | Unknown, ongoing, open-ended and imprecise temporal contexts MUST be distinguishable. Interval boundaries and precision MUST be documented. | Boundary and missing-date tests. |
| TMP-05 | Atemporal mathematical propositions MUST NOT be assigned economic validity dates merely because their sources have publication dates. | Theorem and publication fixture. |

### 4.3 Scientific and relational knowledge

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| SCI-01 | Theories, models, model families, particular specifications and model applications MUST be distinguishable and independently identifiable. | Two specifications of one model and an application of one specification. |
| SCI-02 | Assumptions, conditions, variables, parameters, equations, definitions, propositions, proofs and methods MUST be representable and linked to their relevant specifications or results. | Query reconstructs a model's mathematical and assumption structure. |
| SCI-03 | EFFO MUST represent relationships among ideas, including extension, generalisation, specialisation, equivalence under conditions, alternative formulations and relaxation of assumptions. | Positive and negative tests prevent unsupported equivalence or lineage. |
| SCI-04 | Intended uses, demonstrated applications, applicability conditions and limitations MUST be distinguishable. | Query separates a proposed application from an empirically evaluated one. |
| SCI-05 | Theoretical results MUST be linked to the assumptions and mathematical framework under which they are established. | Conditional-result test prevents inference outside its scope. |
| SCI-06 | Scientific claims MUST distinguish descriptive, positive, normative and methodological content when relevant. | Fixtures distinguish an observed outcome from a welfare recommendation. |
| SCI-07 | Publication, model, authorship, citation and intellectual contribution MUST be represented separately; citation alone MUST NOT establish endorsement, derivation or priority. | Authorship and citation fixtures with distinct contribution relationships. |
| SCI-08 | Empirical results MUST support links to research questions, methods, datasets, estimates, uncertainty and identification conditions where applicable. | Query retrieves an estimate with its methodological context. |

### 4.4 Mathematical knowledge

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| MAT-01 | Mathematical expressions MUST support links to their symbols, meanings, domains and applicable assumptions. | Equation fixture with locally scoped symbols. |
| MAT-02 | Identical notation MUST NOT imply identical meaning, nor differing notation imply different meaning. | Symbol disambiguation across two models. |
| MAT-03 | Quantities MUST distinguish dimensions, units, currencies and relevant measurement conventions. | Incompatible-quantity validation fixture. |
| MAT-04 | Identities, definitions, model equations, inequalities, optimisation problems and stochastic relationships MUST be distinguishable. | Classification tests for representative expressions. |
| MAT-05 | Mathematical constraints MUST be explicitly scoped; constraints beyond the selected logical language SHOULD be linked to external executable validation specifications. | Numerical and dimensional tests with documented scope. |
| MAT-06 | EFFO SHOULD support machine-interpretable mathematical expression formats, not merely presentation strings. | Round-trip test for selected expressions and symbol bindings. |

### 4.5 Provenance, epistemic status and uncertainty

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| PRV-01 | Material corpus-derived claims MUST be traceable to source documents and precise available source locations. | Claim-to-document and passage query. |
| PRV-02 | Sources MUST support author/contributor roles, publication dates, versions and identifiers where available. | Multiple authors and publication versions fixture. |
| PRV-03 | Multiple supporting or challenging sources MUST be representable without duplicating the underlying proposition unnecessarily or erasing disagreements. | Two sources with conflicting assessments of the same proposition. |
| PRV-04 | Asserted, extracted and inferred knowledge MUST be distinguishable; derived claims MUST support links to inputs and derivation methods. | Inference provenance fixture. |
| EPI-01 | Observations, definitions, assumptions, hypotheses, theoretical results, forecasts, regulatory statements and counterfactuals MUST be distinguishable. | Epistemic classification and query tests. |
| EPI-02 | Extraction confidence, source reliability, statistical uncertainty and epistemic status MUST NOT be conflated. | Separate confidence and uncertainty fields in a fixture. |
| EPI-03 | Competing or disputed claims MUST be preservable without asserting their conjunction as established truth. | Consistent graph containing conflicting attributed claims. |
| EPI-04 | Causal, associational, definitional and mathematical dependencies MUST be distinguishable; graph paths MUST NOT automatically imply causation. | Non-entailment tests for causal chains. |

### 4.6 Contextual knowledge and RDF compatibility

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| CTX-01 | Context-dependent propositions MUST support subject, predicate, object, time, provenance, applicability and epistemic qualification. | Contextual statement fixture and query. |
| CTX-02 | The same proposition MUST support multiple distinct assertions, contexts and evidence records. | Repeated claim from independent sources with different dates. |
| CTX-03 | Qualification MUST NOT automatically assert the unqualified proposition as universally true. | Non-entailment test for an expired or hypothetical claim. |
| CTX-04 | Context MUST distinguish unknown, not applicable and explicitly specified values where meaningful. Not every slot is mandatory for every statement type. | Validation shapes for atemporal and temporal statement types. |
| RDF-01 | The canonical representation MUST be expressible in standard RDF triples, without requiring a modified RDF data model. | Parse and serialisation round-trip tests using a standard RDF implementation. |
| RDF-02 | Formal reasoning and explicit record validation MUST be separated and documented. | Independent reasoner and constraint-validator results. |
| RDF-03 | The RDF representation MUST remain authoritative independently of any Neo4j or other database projection. | Mapping tests preserve identifiers, context and provenance. |

### 4.7 Economic and financial knowledge

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| FIN-01 | EFFO MUST support agents, institutions, ownership, economic resources, claims, obligations, contracts, transactions and markets. | Representative fixtures spanning multiple domains. |
| FIN-02 | Economic quantities MUST support appropriate entity, period, unit, valuation basis and consolidation scope qualifiers. | Financial statement and stock/flow fixtures. |
| FIN-03 | Risk, exposure, vulnerability, loss and uncertainty MUST be distinguishable. | Credit and liquidity risk fixtures. |
| FIN-04 | Economic mechanisms MUST support conditions, assumptions, direction and evidence without assuming universal causal validity. | Conditional monetary transmission example. |
| FIN-05 | Regulatory requirements MUST support authority, jurisdiction, effective period, scope and exceptions. | Historical jurisdiction-specific rule query. |

### 4.8 Modularity and evolution

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| MOD-01 | Domain modules MUST reuse common foundational and economic core concepts where meanings coincide. | Shared canonical IRI across two modules. |
| MOD-02 | Module dependencies and cross-domain bridge axioms MUST be explicit, versioned and testable. | Import/dependency graph and integration tests. |
| MOD-03 | Equivalence mappings MUST require semantic justification; related but non-equivalent concepts MUST remain distinct. | Mapping tests and counterexamples. |
| MOD-04 | Domain modules MUST be extensible without requiring unrelated domains to be redesigned. | Addition of a test module with documented dependency changes. |
| MOD-05 | Corpus-derived candidate terms and relationships MUST be distinguishable from approved ontology terms before promotion. | Candidate lifecycle and review fixture. |
| MOD-06 | The ontology SHOULD reuse suitable external standards following semantic, technical and licensing review. | Recorded reuse decisions, pinned versions and compatibility tests. |

## 5. Proposed contextual representation

The following conceptual abstraction is a design candidate, not an extension of RDF syntax:

`F = (s, p, o, tau, pi, kappa, epsilon)`

| Component | Meaning |
| --- | --- |
| `s` | Subject |
| `p` | Predicate |
| `o` | Object |
| `tau` | Temporal context |
| `pi` | Provenance, including source, contributors, year, version and location |
| `kappa` | Applicability conditions, assumptions, scenario and scope |
| `epsilon` | Epistemic status and uncertainty |

The final encoding shall be selected after evaluating RDF reification, n-ary relation patterns and other compatible approaches. A proposition, an attributed assertion of that proposition and evidence for that assertion are conceptually distinct. The seven components need not correspond to seven mandatory scalar properties. Context objects may have their own internal structure and relationships.

Example: a model assumes constant volatility under a specific mathematical formulation. The assumption is a reusable scientific object, the relation is scoped to the formulation, and the publication and its authors provide provenance. The publication date does not make the assumption temporally valid in the real economy.

## 6. Quality and governance requirements

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| QA-01 | The selected formal ontology profile MUST be documented and checked. | Profile check and reproducible tool configuration. |
| QA-02 | Each release MUST pass logical consistency checks, including absence of unintended unsatisfiable named classes. | Reasoner report. |
| QA-03 | Required graph shapes and constraints MUST pass positive and negative tests. | Validation reports, including deliberate violations. |
| QA-04 | Competency questions MUST be mapped to requirements and expected answers or entailments. | Traceability matrix and executable tests. |
| QA-05 | Each released term MUST have a definition, label and stable identifier; important modelling choices MUST be documented. | Annotation and documentation checks. |
| QA-06 | Changes MUST be versioned, with deprecation and migration guidance for breaking semantic changes. | Changelog, version identifiers and regression tests. |
| QA-07 | External dependencies MUST have documented versions, licences and mappings. The project's MIT licensing MUST NOT be assumed to override imported material's terms. | Dependency and licence inventory. |
| QA-08 | Testing MUST be reproducible and distinguish entailment, non-entailment, data validation and external computation. | Repeatable test suite and environment record. |

## 7. Initial competency questions

These are starter questions for Step 0.2, not an exhaustive benchmark. Expected behaviours are illustrative; executable fixtures and queries remain to be authored.

| ID | Question | Expected behaviour | Requirements |
| --- | --- | --- | --- |
| CQ-01 | Who owes whom under a particular loan? | Distinguish creditor, debtor and obligation. | SEM-02, SEM-06, FIN-01 |
| CQ-02 | What was a bank's rating on a given date? | Select applicable valid-time context. | TMP-01, CTX-01 |
| CQ-03 | What rating information was publicly available at that date? | Exclude information published later, even if retrospectively valid. | TMP-02 |
| CQ-04 | What value was originally reported and what was later revised? | Return both records and their supersession relationship. | TMP-03 |
| CQ-05 | What assumptions does a particular option-pricing specification impose? | Return assumptions linked to the selected specification. | SCI-01, SCI-02 |
| CQ-06 | Which models relax constant volatility? | Retrieve explicitly supported relationships, not merely related models. | SCI-03 |
| CQ-07 | Under which conditions do two model formulations coincide? | Return qualified equivalence, not universal identity. | SCI-03, MOD-03 |
| CQ-08 | What is the intended use of a model and where has it actually been applied? | Separate intended applicability from documented applications. | SCI-04 |
| CQ-09 | Which assumptions are needed for a particular theorem? | Retrieve theorem-specific assumptions and proof links. | SCI-02, SCI-05 |
| CQ-10 | Who introduced a model and where was it published? | Return attributed contributions and publication metadata. | SCI-07, PRV-02 |
| CQ-11 | Do two expressions using the same symbol represent the same quantity? | Resolve meanings within their local mathematical contexts. | MAT-01, MAT-02 |
| CQ-12 | Can a monetary amount be added directly to a probability? | Flag incompatible quantities for ordinary addition. | MAT-03, MAT-05 |
| CQ-13 | Which studies support or challenge a hypothesis? | Preserve competing attributed findings and methods. | SCI-08, PRV-03, EPI-03 |
| CQ-14 | Does a correlation establish causation? | Do not infer causality from association alone. | EPI-04 |
| CQ-15 | Does an expired rule still apply today? | Do not infer present applicability from historical existence. | CTX-03, FIN-05 |
| CQ-16 | Is the absence of a reported liability evidence that it equals zero? | Return unknown unless other evidence warrants zero. | SEM-05 |
| CQ-17 | Can banking and accounting refer to the same obligation? | Reuse canonical identity without conflating accounting classifications. | MOD-01, MOD-03 |
| CQ-18 | Does a published assumption become an observed fact? | Preserve the assumption's epistemic type. | EPI-01, TMP-05 |
| CQ-19 | Can we trace an inferred assertion back to its premises? | Retrieve derivation provenance. | PRV-04 |
| CQ-20 | Is an extracted relation part of the approved ontology? | Distinguish candidate from canonical term. | MOD-05 |

## 8. Proposed architecture and standards review

The preliminary module structure comprises foundational semantics, a scientific and epistemic module, contextual semantics, shared economic and financial core modules, domain modules and bridge modules. Exact boundaries and import direction remain design decisions.

Candidate standards and technologies for the review include RDF, OWL 2, SHACL, SPARQL, OWL-Time, PROV-O, SKOS, QUDT, OpenMath/Content MathML and FIBO. Foundational ontology reuse shall be assessed separately. Turtle is the proposed authoring serialisation; OWL 2 DL is a candidate logical profile, not an approved commitment. Neo4j is an intended downstream interoperability target.

Reference starting points (not claims of reviewed compatibility):

- [RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/)
- [OWL 2 Overview](https://www.w3.org/TR/owl2-overview/)
- [SHACL](https://www.w3.org/TR/shacl/)
- [OWL-Time](https://www.w3.org/TR/owl-time/)
- [PROV-O](https://www.w3.org/TR/prov-o/)
- [SKOS](https://www.w3.org/TR/skos-reference/)
- [FIBO repository](https://github.com/edmcouncil/fibo)
- [QUDT](https://qudt.org/)
- [OpenMath](https://openmath.org/)

## 9. Release gates and next steps

The first foundational release shall not claim full domain coverage. Before implementation, approve this specification, expand competency questions, select representative test cases, review standards and document ontological commitments. Then specify the contextual statement pattern and governance conventions.

For EFFO v0.1.0, select the subset of requirements applicable to the foundational release and record deferred requirements explicitly. All in-scope MUST requirements shall have passing acceptance evidence before release. Domain-specific requirements may initially be demonstrated using small fixtures rather than production domain modules. Logical consistency alone is not evidence of domain correctness or completeness.

| Step | Deliverable | Status |
| --- | --- | --- |
| 0.1 | Requirements specification | Draft produced |
| 0.2 | Competency questions and expected-answer fixtures | Next after review |
| 0.3 | Standards and reuse assessment | Pending |
| 0.4 | Foundational ontological commitments | Pending |
| 0.5 | Contextual knowledge formal specification | Pending |
| 0.6 | Engineering and governance specification | Pending |
| 1.1 | Foundational RDF/OWL implementation | Pending |
| 1.2 | Validation shapes and regression suite | Pending |
| 1.3 | Foundational release | Pending |

## 10. Open decisions

- Selection or design of an upper ontology and its identity and category commitments.
- Exact distinction between proposition, assertion, observation, evidence and model-internal statement.
- Canonical RDF encoding of contextual knowledge and handling of higher-arity relations.
- Temporal interval semantics, time precision and transaction-time revision policy.
- Logical profile and the boundary between OWL, SHACL and external computation.
- Mathematical representation format and symbol-scoping conventions.
- Namespace, persistent identifier policy, module dependency rules and external ontology licensing.
- Scope of the first release and measurable coverage targets.

No numerical class-count target, production performance claim, completeness claim or research novelty claim is adopted by this specification. These require separate justification and evaluation.
