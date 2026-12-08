# EFFO — Ontology Requirements Specification

| Field | Value |
| --- | --- |
| Project | Economic & Financial Foundational Ontology (EFFO) |
| Document ID | EFFO-ORS-001 |
| Version | 0.2.0-draft |
| Status | Remediation draft for review; not an approved baseline |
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
| SEM-01 | EFFO MUST define fundamental categories, their identity and dependency criteria, and justified category boundaries; disjointness MUST be explicitly justified. | Reviewed category signature and counterexamples covering roles, carriers, model versions and event/process overlap. |
| SEM-02 | EFFO MUST distinguish classes, individuals, roles, relation occurrences, information content, physical or digital carriers, assertion acts and assertion records. | Fixtures distinguish an institution from its role, a proposition from two carriers, and an assertion act from its recorded representation. |
| SEM-03 | Canonical terms MUST have stable IRIs, definitions and human-readable labels. Synonymy MUST NOT imply identity without justification. | Identifier uniqueness and annotation tests; ambiguous-term fixtures. |
| SEM-04 | Relationships MUST have explicit meanings, permitted arguments and applicable logical characteristics. | Property documentation and positive/negative inference tests. |
| SEM-05 | Missing information MUST NOT be silently interpreted as false, zero or inapplicable. | Open-world and incomplete-data tests. |
| SEM-06 | Multi-party relationships, roles and events MUST be representable without losing participants or their distinct roles. | Loan fixture with lender, borrower, obligation and currency. |
| SEM-07 | EFFO MUST distinguish a relation occurrence with participant roles from a proposition describing that occurrence. | Multi-party loan occurrence and separately attributed claim about that loan retain different identities. |

### 4.2 Temporal representation

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| TMP-01 | Time MUST be first-class for time-dependent relationships, events and observations, with support for instants and intervals. | Historical rating and event fixtures. |
| TMP-02 | EFFO MUST distinguish valid time, observation event time, reference period, publication time, audience-specific availability time and knowledge-base recording time. | Historical queries distinguish each axis and exclude information not available to the selected audience at the cutoff. |
| TMP-03 | EFFO MUST retain superseded records and distinguish correction from real-world change, effective supersession from recording of supersession. | A revision recorded after a cutoff does not alter the answer to a query about the knowledge base at that cutoff. |
| TMP-04 | EFFO MUST distinguish unknown, ongoing, explicitly unbounded, finite and imprecise endpoints; comparisons MUST report indeterminacy rather than invent dates. | Boundary, timezone, partial-date and unknown-end fixtures against a documented comparison policy. |
| TMP-05 | Atemporal mathematical propositions MUST NOT be assigned economic validity dates merely because their sources have publication dates. | Theorem and publication fixture. |

### 4.3 Scientific and relational knowledge

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| SCI-01 | Theories, models, model families, particular specifications and model applications MUST be distinguishable and independently identifiable. | Two specifications of one model and an application of one specification. |
| SCI-02 | EFFO MUST link assumptions, conditions, variables, parameters, equations, definitions, propositions, proofs and methods to their relevant model specifications or results; assumption and hypothesis roles MUST be context-relative. | One proposition used as assumption in model A and hypothesis in study B retains both roles without duplicating content or entailing truth. |
| SCI-03 | EFFO MUST represent supported extensions, generalisations, specialisations, conditional equivalences, alternative formulations and relaxations between identifiable model specifications. | Comparison records identify baseline, revised specification, conditions, evidence and applicable parameter mappings; omission alone does not establish relaxation. |
| SCI-04 | Intended uses, demonstrated applications, applicability conditions and limitations MUST be distinguishable. | Query separates a proposed application from an empirically evaluated one. |
| SCI-05 | EFFO MUST link theoretical results to the relevant derivation, assumptions and mathematical framework, distinguishing necessary, sufficient and jointly sufficient conditions relative to the result. | Counterexample distinguishes sufficiency from necessity; no inference of the result outside its stated scope. |
| SCI-06 | Scientific claims MUST distinguish descriptive, positive, normative and methodological content when relevant. | Fixtures distinguish an observed outcome from a welfare recommendation. |
| SCI-07 | Publication, model, authorship, citation and intellectual contribution MUST be represented separately; citation alone MUST NOT establish endorsement, derivation or priority. | Authorship and citation fixtures with distinct contribution relationships. |
| SCI-08 | Empirical results MUST support links to research questions, methods, datasets, estimates, uncertainty and identification conditions where applicable. | Query retrieves an estimate with its methodological context. |

### 4.4 Mathematical knowledge

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| MAT-01 | EFFO MUST represent expressions with identifiable operators, locally scoped symbols, domains and applicable assumptions. | Expression fixtures preserve binding and distinguish identical glyphs in different contexts. |
| MAT-02 | Identical notation MUST NOT imply identical meaning, nor differing notation imply different meaning. | Symbol disambiguation across two models. |
| MAT-03 | Quantities MUST distinguish dimensions, units, currencies and relevant measurement conventions. | Incompatible-quantity validation fixture. |
| MAT-04 | Identities, definitions, model equations, inequalities, optimisation problems and stochastic relationships MUST be distinguishable. | Classification tests for representative expressions. |
| MAT-05 | Mathematical constraints MUST be explicitly scoped; constraints beyond the selected logical language SHOULD be linked to external executable validation specifications. | Numerical and dimensional tests with documented scope. |
| MAT-06 | EFFO SHOULD support a documented machine-interpretable expression profile with typed operators, binding and source notation preservation. | Round-trip and capture-avoiding alpha-renaming tests for the supported subset; unsupported expressions are explicitly marked. |
| MAT-07 | For any claimed executable mathematical profile, EFFO MUST document types, binding, operator semantics, scope, units, tolerances where applicable and external computation interfaces. | Typed expressions, dimensional mismatch, scoped proof and numerical tolerance fixtures for the declared subset. |

### 4.5 Provenance, epistemic status and uncertainty

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| PRV-01 | Approved corpus-derived claims MUST be traceable to identifiable source versions and precise available locations; unknown mandatory source anchors MUST prevent approval. | Approval fixture rejects missing mandatory provenance; candidate records remain representable. |
| PRV-02 | Sources MUST support author/contributor roles, publication dates, versions and identifiers where available. | Multiple authors and publication versions fixture. |
| PRV-03 | Multiple supporting or challenging sources MUST be representable without duplicating the underlying proposition unnecessarily or erasing disagreements. | Two sources with conflicting assessments of the same proposition. |
| PRV-04 | EFFO MUST distinguish original assertion acts, assertion records, extraction activities and derived claims; derived claims MUST link to inputs and derivation methods. | Independent extractions preserve the original attribution and separate activity identities. |
| PRV-05 | EFFO MUST represent evidence assessments separately from assertion records and source-level metadata. | Two assessments of one assertion retain different assessors, methods and conclusions. |
| EPI-01 | EFFO MUST distinguish structural content types, contextual scientific roles and assertion stance, including observation, definition, assumption, hypothesis, theoretical result, forecast, regulatory statement and counterfactual uses where applicable. | Same proposition may carry different roles; role or publication does not entail truth. |
| EPI-02 | EFFO MUST distinguish extraction confidence, source reliability, statistical uncertainty and epistemic status; quantitative assessments MUST identify target, assessor, method and scale. | Separate assessments with distinct targets and scales; no automatic aggregation across incomparable scales. |
| EPI-03 | Competing or disputed claims MUST be preservable without asserting their conjunction as established truth. | Consistent graph containing conflicting attributed claims. |
| EPI-04 | Causal, associational, definitional and mathematical dependencies MUST be distinguishable; graph paths MUST NOT automatically imply causation. | Non-entailment tests for causal chains. |

### 4.6 Contextual knowledge and RDF compatibility

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| CTX-01 | EFFO MUST expose the seven-component contextual interface for atomic assertions and preserve the logical structure of compound content without forcing an atomic flattening. | Atomic record recovers all applicable components; compound export preserves structure or explicitly reports unsupported conversion. |
| CTX-02 | EFFO MUST distinguish atomic content, truth-qualified propositions and independently identifiable assertion records. Multiple assertions may reference the same qualified proposition; distinct truth-relevant scopes MUST NOT be merged merely because the atom matches. | Same atom with two scopes yields distinct qualified propositions; two sources of one qualified proposition retain distinct assertion records. |
| CTX-03 | EFFO MUST NOT automatically project quoted, hypothetical, attributed, disputed or context-qualified content into unconditional base facts. Automatic fact projection is disabled for the initial foundational profile. | Affirmed and denied claims coexist; neither base fact nor its negation follows solely from recording those claims. |
| CTX-04 | Context MUST distinguish unknown, not applicable and explicitly specified values where meaningful. Not every slot is mandatory for every statement type. | Validation shapes for atemporal and temporal statement types. |
| CTX-05 | EFFO MUST define a typed content grammar supporting atomic content, explicit negation, conjunction, disjunction and implication in the foundational profile. | Reject invalid arity and cycles; preserve the distinction between NOT(P AND Q) and (NOT P) AND Q. |
| CTX-06 | EFFO MUST distinguish explicit negation of content, denial of positive content, non-entailment and absent query results. | Four distinct fixtures; no inference of negative facts from denial or absence. |
| CTX-07 | EFFO MUST define a contextual recovery profile specifying required linked graph closure, cardinalities, role labels and identity-preserving deduplication. | Recovery of complete applicable context including independent assessments and literal lexical form. |
| RDF-01 | The canonical representation MUST be expressible in standard RDF triples, without requiring a modified RDF data model. | Parse and serialisation round-trip tests using a standard RDF implementation. |
| RDF-02 | Formal reasoning and explicit record validation MUST be separated and documented. | Independent reasoner and constraint-validator results. |
| RDF-03 | EFFO MUST retain canonical RDF as authoritative independently of downstream projections; supported projection profiles MUST preserve identifiers, literal identity, scope and provenance. | Round-trip tests for supported projection subset; unsupported cases reported explicitly. |
| RDF-04 | EFFO MUST maintain a versioned predicate-designator registry mapping each supported designation to its intended relation IRI, mode, argument types and direction, without asserting its denotation from quotation. | Reject unknown designation, relative IRI and argument-mode mismatch; quoted subject does not acquire a type from the denoted property. |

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
| MOD-04 | EFFO MUST support domain extension with documented dependencies and bounded regression tests over the existing vocabulary. | Compare baseline and extended entailments over a declared signature; report expected changes and detect unintended changes. |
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

The interface is a view of an atomic assertion, not its identifier, a physical RDF tuple or a grammar for all scientific content. The foundational design shall distinguish:

- Atomic content: an unasserted syntactic pattern with typed subject, predicate designation and object.
- Qualified proposition: truth-evaluable content, including logical structure and truth-relevant scope. A scope change can change the proposition.
- Assertion record: separately identifiable attributed stance towards qualified content, with recording and provenance links.
- Scientific role: contextual use of content, for example as a model assumption or hypothesis.
- Evidence assessment: separately identifiable evaluation of a target, with evidence, assessor, method and conclusion.

Compound content shall retain its expression structure. A genuine n-ary economic relation shall use an identified relation occurrence with participant roles; a claim about it is separate content. No automatic assertion of quoted or attributed base facts is permitted in the initial profile. Publication year is source metadata, not economic validity. The detailed grammar, identity rules, registry and temporal comparison contracts belong to the revised contextual representation specification. This design is not a claim of novelty.

## 6. Quality and governance requirements

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| QA-01 | The selected formal ontology profile MUST be documented and checked. | Profile check and reproducible tool configuration. |
| QA-02 | Each release MUST pass logical consistency checks, including absence of unintended unsatisfiable named classes. | Reasoner report. |
| QA-03 | Required graph shapes and constraints MUST pass positive and negative tests. | Validation reports, including deliberate violations. |
| QA-04 | EFFO MUST map competency questions to requirements, release scope and executable test contracts specifying fixture, entailment regime, expected results and result multiplicity where relevant. | Machine-readable manifest with no unclassified applicable IDs and positive and negative test outcomes. |
| QA-05 | Each released term MUST have a definition, label and stable identifier; important modelling choices MUST be documented. | Annotation and documentation checks. |
| QA-06 | Changes MUST be versioned, with deprecation and migration guidance for breaking semantic changes. | Changelog, version identifiers and regression tests. |
| QA-07 | EFFO MUST document exact versions, artefact hashes, licences, mapping decisions and import resolution for external dependencies. MIT licensing applies to original EFFO material, not automatically to imported content. | Pinned dependency and licence inventory; offline import closure reproduces the reviewed artefacts. |
| QA-08 | Testing MUST be reproducible and distinguish entailment, non-entailment, data validation and external computation. | Repeatable test suite and environment record. |
| QA-09 | EFFO MUST classify every requirement and competency question against each release profile, with explicit deferral rationale and applicable acceptance evidence. | Manifest coverage check; every in-scope mandatory requirement has passing evidence before release. |
| QA-10 | EFFO MUST validate complete assertion records and mandatory linked structures, including resource and literal objects, using positive and negative fixtures. | Malformed registry entries, missing mandatory contexts and invalid targets produce expected violations. |
| QA-11 | EFFO MUST declare the entailment regime and consistency preconditions for logical tests and distinguish graph absence from logical non-entailment. | Consistent reasoner fixtures demonstrate both entailment and non-entailment; query multiplicity checks detect duplicate rows. |

## 7. Initial competency questions

These original starter questions are retained for historical traceability. The revised competency_questions.md will be authoritative for the complete catalogue, expected outcomes and verification contracts. The 14 audit additions CQ-70–CQ-83 are pending incorporation in that document; no executable coverage is implied.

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
| CQ-18 | Does a published assumption become an observed fact? | Preserve the proposition's contextual assumption role without inferring truth. | EPI-01, TMP-05 |
| CQ-19 | Can we trace an inferred assertion back to its premises? | Retrieve derivation provenance. | PRV-04 |
| CQ-20 | Is an extracted relation part of the approved ontology? | Distinguish candidate from canonical term. | MOD-05 |

## 8. Proposed architecture and standards review

The proposed module structure comprises foundational semantics, a scientific and epistemic module, contextual semantics, shared economic and financial core modules, domain modules and bridge modules. Exact boundaries and import direction remain design decisions.

Candidate standards and technologies for the review include RDF, OWL 2, SHACL, SPARQL, OWL-Time, PROV-O, SKOS, QUDT, OpenMath/Content MathML and FIBO. Foundational ontology reuse shall be assessed separately. Turtle is the proposed authoring serialisation; OWL 2 DL is the proposed logical profile for the foundational ontology, subject to profile checking and approval. Neo4j is an intended downstream interoperability target.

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

The first foundational release shall not claim full domain coverage. The proposed bounded slice covers entity and role distinctions, relation occurrences, atomic and compound content, qualified propositions, assertion records, contextual scientific roles, provenance, temporal comparison, predicate designation and structural/logical validation. Full domain coverage, executable mathematical solving, causal identification and Neo4j adapters are not prerequisites of that slice. Their long-term requirements remain binding when their respective capabilities are claimed.

The following classification is a **proposed requirement-level release scope**, not approval or evidence of satisfaction. F = foundational release candidate; L = later capability profile. For F, acceptance is evaluated on bounded fixtures and the declared vocabulary, not universal domain coverage. SHOULD requirements retain their original normative force. The subsequent CQ and governance revisions must reconcile this classification with a complete competency-question manifest; until that happens AUD-08 remains open.

| Scope | Requirement IDs |
| --- | --- |
| F | SEM-01, SEM-02, SEM-03, SEM-04, SEM-05, SEM-06, SEM-07, TMP-01, TMP-02, TMP-03, TMP-04, TMP-05, SCI-01, SCI-02, PRV-01, PRV-02, PRV-03, PRV-04, PRV-05, EPI-01, EPI-02, EPI-03, CTX-01, CTX-02, CTX-03, CTX-04, CTX-05, CTX-06, CTX-07, RDF-01, RDF-02, RDF-04, MOD-01, MOD-02, MOD-04, MOD-06, QA-01, QA-02, QA-03, QA-04, QA-05, QA-06, QA-07, QA-08, QA-09, QA-10, QA-11 |
| L | SCI-03, SCI-04, SCI-05, SCI-06, SCI-07, SCI-08, MAT-01, MAT-02, MAT-03, MAT-04, MAT-05, MAT-06, MAT-07, EPI-04, RDF-03, FIN-01, FIN-02, FIN-03, FIN-04, FIN-05, MOD-03, MOD-05 |

All in-scope MUST requirements shall have passing acceptance evidence before release. Deferred requirements shall have an explicit reason and intended capability profile in the scope manifest. Logical consistency and mapping coverage alone are not evidence of domain correctness or completeness.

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

## 11. Remediation change record (0.2.0-draft)

This revision preserves the 59 original requirement identifiers. It strengthens existing requirements in place and adds ten requirements. The changes are proposals under review, not independently verified remediation. All requirement rows retain acceptance evidence. The original normative terminology is retained rather than introducing a second identifier scheme or claiming compliance with an external requirements-engineering standard.

| Added ID | Audit origin |
| --- | --- |
| SEM-07 | AUD-05 |
| CTX-05 | AUD-03 |
| CTX-06 | AUD-07 |
| CTX-07 | AUD-09 |
| RDF-04 | AUD-04 |
| QA-09 | AUD-08 |
| QA-10 | AUD-10 |
| QA-11 | AUD-18 |
| MAT-07 | AUD-11 |
| PRV-05 | AUD-13,AUD-14 |

| Audit findings | Revised requirement links | Remaining work |
| --- | --- | --- |
| AUD-01, AUD-02 | CTX-02, SCI-02, EPI-01 | Identity and role formalisation; CQ-49/70/71 |
| AUD-03, AUD-04 | CTX-05, RDF-04 | Grammar and registry contracts |
| AUD-05 | SEM-01, SEM-02, SEM-07 | Category axioms and countermodels |
| AUD-06 | TMP-02–04 | Executable temporal policy |
| AUD-07 | CTX-03, CTX-06 | Negative inference tests |
| AUD-08 | QA-09 | Approved per-requirement and CQ manifest |
| AUD-09, AUD-10 | CTX-07, QA-10 | Graph recovery and complete shapes |
| AUD-11, AUD-12 | MAT-01, MAT-06–07, SCI-03, SCI-05 | Mathematical and comparison profiles |
| AUD-13, AUD-14 | PRV-01, PRV-04–05, EPI-02 | Provenance and assessment profiles |
| AUD-15, AUD-16 | MOD-06, QA-07 | Comparative standards review |
| AUD-17, AUD-18 | QA-04, QA-07, QA-11 | Operational toolchain and fixtures |
| AUD-19 | MOD-04 | Bounded regression signature |
| AUD-20, AUD-21, AUD-22 | FIN-01–05, EPI-04, RDF-03 | Deferred domain and adapter profiles |

The remaining five specification revisions and consolidated remediation report must be completed before the Phase 0 baseline can be approved. No finding is closed merely by editing this requirements document.
