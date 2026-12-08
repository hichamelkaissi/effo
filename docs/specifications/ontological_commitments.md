# EFFO — Ontological Commitments

| Field | Value |
|---|---|
| Document ID | EFFO-OC-001 |
| Version | 0.2.0-draft |
| Status | Remediated draft; proposed for review; not formally validated |
| Repository path | `docs/specifications/ontological_commitments.md` |
| Baseline | [Requirements](requirements.md), [Competency questions](competency_questions.md), [Standards reuse](standards_reuse.md), all 0.2.0-draft |

## 1. Purpose and decision policy

This specification establishes the conceptual commitments of the Economic & Financial Foundational Ontology (EFFO). It is independent of OmniFin, database implementation and corpus extraction. It specifies the meaning of categories and relationships before choosing their concrete RDF encoding. The words MUST and SHOULD follow EFFO-ORS-001. All commitments below are proposed, not approved axioms or claims of philosophical completeness. This revision addresses EFFO-AUD-001, particularly AUD-01–07, AUD-11–15 and AUD-19. It specifies the normative candidate semantic slice; CKR and EGS revisions must implement the corresponding encoding and verification contracts.

**OC-01 — Minimal foundation.** Develop a small EFFO-native vocabulary, with explicit, justified mappings to external foundations. Do not assert conformance to BFO or DOLCE, or import either wholesale. Reconsider this choice if comparative modelling or import tests demonstrate a better alternative. Reuse compatible standard terms without redefining them. Distinguish reference semantics, OWL axioms, SHACL record constraints and external computational specifications.

## 2. Fundamental categories

The following is a conceptual signature, not an exhaustive partition or final OWL class hierarchy. An entity is anything individually referable in the modelled universe, including hypothetical objects when explicitly scoped. Inclusion in the graph does not establish real-world existence.

| Candidate category | Intended meaning | Example / counterexample |
|---|---|---|
| PersistentEntity | Entity whose identity can persist across changes | Bank; not its payment event |
| Occurrence | Event or process unfolding in time | Payment, liquidation process |
| Event | Occurrence considered as a bounded happening | Contract execution |
| Process | Occurrence considered in terms of progression | Loan servicing |
| State | Identifiable configuration or condition of a bearer or system, scoped to an interval or scenario when applicable; not its description | A bank's liquidity condition; not the report describing it |
| Characteristic | Quality, disposition or other attributable feature, potentially dependent on bearer | Creditworthiness; not its numerical estimate |
| RoleType | Context-dependent classification of a participant | Creditor; not necessarily a permanent type of bank |
| RoleAssignment | Participation of a bearer in a particular role and context | Bank A as creditor under Loan 1 |
| RelationOccurrence | Particular relationship with participants and possibly qualifiers | Loan arrangement; not the predicate denoting its type |
| AbstractObject | Non-physical object such as a mathematical structure or informational content | Function, proposition |
| InformationContent | Identifiable content capable of representation in one or more artefacts | Model specification, text of a theorem |
| InformationArtefact | A particular carrier or recorded representation of content | PDF version, dataset file |
| ScientificObject | Content used in scientific investigation or explanation | Model, theory, method |
| AtomicContent | Unasserted syntactic subject–predicate-designator–object pattern | Quoted rating relation |
| Proposition | Truth-evaluable content with explicit truth-relevant scope and logical structure | A claim about a rate or a mathematical result |
| ScientificRoleAssignment | Contextual use of content by a model specification or investigation | Assumption in S1, hypothesis in study B |
| EvidenceAssessment | Identifiable evaluation of evidence against a target claim under a method | Review of a proof |
| AssertionRecord | Identifiable informational record of advancing, reporting or endorsing content | A source's statement about inflation |
| AssertionAct | Occurrence of making an assertion | Publication of a claim, distinct from its record |
| Context | Qualifying information about interpretation, time, scope or applicability | Jurisdiction, model specification, scenario |
| QuantityValue | Magnitude with quantity kind and applicable unit or currency | GBP 100 million; not a loan itself |

**OC-02 — Category boundaries.** Persistent entities and occurrences are proposed disjoint categories for this modelling profile. Do not assert exhaustive coverage of Entity. Event and Process are not presumed disjoint. State and RelationOccurrence need not be disjoint from persistent or occurrent categories until their formalisation is resolved. ScientificObject may overlap InformationContent and AbstractObject. RoleType is a controlled designation represented by an individual in the initial assignment profile, distinct from any OWL class it may designate. RoleAssignment is an individual record of a bearer occupying a designated role. No class membership follows from a role designation unless an explicit, justified axiom supplies it. Avoid treating every category label as an individual or every role as a rigid type. Distinguish property vocabulary from characteristic instances and relationship occurrences.

The candidate foundational hierarchy is deliberately partial: Event and Process specialise Occurrence; AssertionAct specialises Occurrence; Proposition, AtomicContent and ModelSpecification specialise InformationContent; AssertionRecord specialises InformationContent, not the carrier. InformationArtefact denotes an identifiable carrier or concrete recorded representation, including digital artefacts. The only proposed broad disjointness is PersistentEntity versus Occurrence. Additional disjointness requires explicit counterexample review. A state may be treated as an interval-dependent configuration; a relation occurrence as an identified participant configuration, neither is automatically a temporal event. Do not infer occurrence membership merely from a time qualifier. No covering axiom partitions Entity.

**OC-03 — Content versus carrier.** A model is not its publication; a mathematical expression is not its printed glyph sequence; a claim is not the act or record of asserting it. A publication may express several scientific objects and a scientific object may be represented by several publications. Content, carrier and event identities must not be collapsed.

## 3. Identity, dependence and participation

**OC-04 — Identity.** Stable IRIs identify canonical resources; equality is not established by spelling, a matching symbol, similarity score or shared source. Different IRIs do not by themselves entail different individuals under OWL. Explicit identity and difference require evidence. A legal entity can retain identity across name changes; a subsidiary is not automatically identical to its parent. Identity criteria are type-specific, documented and versioned. An ontology term IRI must not be repurposed for a changed meaning.

### Identity criteria for the foundational slice

| Resource | Identity criterion | Forbidden shortcut |
|---|---|---|
| Persistent entity | Domain-specific continuity criterion, e.g. legal registration and jurisdiction for a legal entity, with lifecycle evidence | Same name or parent |
| Occurrence | Identified happening with participants and temporal/event evidence; simultaneous events may differ | Same time |
| State | Identified bearer, configuration and relevant temporal/scenario scope; no automatic merging from matching values | Same measured value |
| Relation occurrence | Identified relationship with participant roles and lifecycle or contract identity when available | Same pair of participants |
| Information content | Identified content and interpretation; structural identity may be established under a declared canonicalisation profile | Same carrier or title |
| Information artefact | Identified representation/version; hash establishes byte equality only, not universal identity | Same document content |
| Model specification | Identified formulation, version, binding environment and assumptions | Same model family/name |
| Atomic content | Exact RDF term identity of three positions, including designator version; blank nodes scoped to source graph | Same displayed strings |
| Qualified proposition | Identified expression structure and truth-relevant scope under a declared identity profile | Same atom alone |
| Assertion record | Distinct assertion record identifier and attribution/recording context | Same proposition or same source |
| Scientific role assignment | Identified content, role designation and adopting context; repeated adoption may retain distinct records | Same proposition |
| Evidence assessment | Identified target, assessment activity, assessor and method | Same conclusion or score |

These criteria govern matching and review, not OWL keys or universal necessary-and-sufficient identity axioms. No automatic `owl:sameAs` follows.

**OC-05 — Roles and dependence.** A role assignment links a bearer, role type and relevant relationship or context; time is attached where meaningful. A creditor role may terminate without the bank ceasing to exist. A role assignment depends on an identified bearer and context in the explicit record profile; it is not the bearer or a rigid classification. Dependency is typed: existential dependence concerns existence, contractual dependence concerns obligations, functional dependence concerns a specified mechanism, mathematical dependence concerns a formal expression or result, and evidential dependence concerns support or derivation. No common transitivity rule is assumed. Distinguish existential dependence, contractual dependence, functional dependence, mathematical dependence and evidential dependence. Do not assert a universal transitive `dependsOn` relation. Mere participation is not identity, ownership or causation.

**OC-06 — Relationships.** Define each canonical predicate's meaning, argument types, direction and justified logical properties. Distinguish class membership, subclass, part-whole, participation, association and causal influence. Inverse, symmetric, functional and transitive declarations require separate justification. Domain/range in OWL entail types; they are not by themselves input-validation rules. N-ary relations preserve participants, role assignments, and applicable qualifiers. Contract, obligation, ownership right, settlement and payment are different concepts.

Illustrative loan: L1 is a contract involving A as lender and B as borrower; obligation O1 has B as obligor and A as beneficiary; payment E1 may discharge O1 in part or whole under the contract. A credit exposure measure refers to the relevant obligation and valuation context. No settlement, ownership transfer or default follows solely from the existence of L1.

## 4. Scientific and relational knowledge

**OC-07 — Scientific object types.** The following distinctions are mandatory where relevant. Do not impose universal disjointness on epistemic or methodological roles.

| Object | Meaning / identity boundary |
|---|---|
| Theory | Explanatory framework; may contain multiple models |
| Model family | Group of related specifications with documented membership criteria |
| Model | Identifiable scientific representation, which may have versions |
| ModelSpecification | Particular mathematical or conceptual formulation with assumptions and scope |
| Assumption role | Contextual adoption of a proposition in a specified reasoning context; not an intrinsic proposition type or observed fact |
| Definition | Stipulation or description of meaning within a vocabulary or theory |
| Hypothesis role | Contextual use of a proposition in an investigation |
| TheoreticalResult | Proposition or result established or claimed within a formal framework |
| Theorem | Result identified as a theorem; asserted proof status is distinct from verified proof |
| Proof | Argument intended to establish a proposition under premises and inference rules |
| Method | Procedure for estimation, solution, inference or analysis |
| Application | Specific use or proposed use of a model or method, with status and context |
| EmpiricalFinding | Result of a study, tied to methods, data, estimand and uncertainty where relevant |
| Limitation | Restriction on interpretation or applicability in a given context |
| Publication | Identifiable scholarly work; distinguish version and representation |
| Contribution | Attributed intellectual or publication role of an agent |

**OC-08 — Intellectual relations.** Model specifications, assumptions, equations, uses, results and publications are independently identifiable and connected by typed relations. Candidate predicates and their intended signatures:

| Predicate | Arguments | Guard |
|---|---|---|
| hasSpecification | Model → ModelSpecification | No inference that all versions share assumptions |
| assumes | ModelSpecification → Proposition | Adoption, not truth |
| hasEquation | ModelSpecification → MathematicalExpression | Preserve local symbol binding |
| requiresPremise | TheoreticalResult → Proposition | Premise of specified derivation; necessity not inferred |
| supportsResult | Proof → TheoreticalResult | Proof status separately represented |
| extends / generalises | ModelSpecification → ModelSpecification | Direction and basis documented; not identity |
| specialCaseOf | ModelSpecification → ModelSpecification | Restriction/parameter mapping documented |
| conditionallyEquivalentTo | ModelSpecification → ModelSpecification | Scope, mapping and conditions required |
| relaxesAssumption | Qualified comparison → ScientificRoleAssignment | Identifies baseline adoption and revised specification |
| alternativeFormulationOf | ModelSpecification → ModelSpecification | Does not imply equivalence |
| intendedFor | ModelSpecification → ProblemType | Intended use, not demonstrated success |
| usesSpecification | Application → ModelSpecification | Actual or proposed use status explicit |
| hasLimitation | ModelSpecification or Application → Limitation | Scope explicit |
| introducedIn | ScientificObject → Publication | Attributed historical claim with evidence |
| hasContribution | Publication or ScientificObject → Contribution | Contributor and role separately identified |
| cites | PublicationVersion → Publication or PublicationVersion | Not endorsement or priority |
| supports / challenges | EvidenceAssessment → Proposition | Attribution, method and scope explicit |

A scientific role assignment links exactly one content resource, one role designation and one adopting context in the explicit foundational record profile. Multiple assignments are permitted for one proposition. The shortcut `assumes(S,P)` may be defined as a retrieval view of an assumption assignment, not as a truth assertion. A comparison record identifies baseline and revised specifications, affected assumption assignments, mapping of parameters and symbols, preserved assumptions, conditions and supporting evidence when available. A necessary or sufficient condition is relative to an explicitly identified conclusion and scope; a premise of a proof is not automatically necessary for its conclusion.

No blanket transitivity or equivalence is assigned to intellectual relations. A sufficient condition is not inferred necessary; relaxation of an assumption is not inferred solely from the absence of that assumption in another specification. Positive, normative and methodological content must remain distinguishable. A forecast is not a realised observation.

Example (synthetic): model M has specifications S1 and S2. S1 assumes constant volatility; S2 uses a stochastic volatility process. A comparison explicitly states S2 relaxes S1's assumption. S2 reduces to S1 under a documented parameter restriction and matching boundary conditions. A study applies S2 to a dataset. A publication introduces S1 and identifies contributors. Querying S2 must not return S1's assumptions as its own merely because both belong to M.

## 5. Propositions, assertions and evidence

**OC-09 — Assertion separation.** Distinguish proposition content, assertion record, assertion act, source document, evidence item and evidence assessment. An assertion record may refer to a proposition with a stance (affirmed, denied, questioned or reported), asserting agent where known, and context. Recording an attributed assertion does not entail the proposition itself. Competing claims can coexist without producing an inconsistent OWL theory. Atomic content is an unasserted syntactic pattern, not necessarily a complete proposition. A qualified proposition identifies a logical expression and its truth-relevant temporal, model, population or scenario scope. Assertion stance, attribution and recording time are separate from truth-relevant scope. Two assertions may share a proposition; distinct truth-relevant scopes must not be merged merely because their atoms match. Structural identity does not establish general logical equivalence. The foundational grammar supports atom, explicit negation, conjunction, disjunction and implication; it preserves nesting and rejects cycles and invalid arities. Quantification, binding and modal semantics beyond the declared foundational subset require separately specified profiles. Recording a denial is not recording a negated proposition. Automatic fact projection is disabled for the foundational profile, including for reviewed or affirmed claims. CKR must supply the exact grammar and registry contract.

**OC-10 — Epistemic distinctions.** Distinguish structural content type from contextual scientific role. Classify claims by relevant content and role (observation, definition, assumption, hypothesis, theoretical result, forecast, regulatory statement, counterfactual, etc.). Distinguish claim kind from assertion stance, review status, validation status and degree of uncertainty. Separate extraction confidence, source reliability, statistical uncertainty and model uncertainty. A source's reliability is not sufficient to establish truth; repeated dependent sources are not automatically independent evidence. Do not infer falsity, zero, necessity or inapplicability from missing information. Explicit negation is separate from denial, non-entailment and absence of query results. Assessments identify target, assessor, method, scale where quantitative, conclusion and evidence links. Different assessment scales are not automatically comparable or aggregable.

**OC-11 — Provenance.** Claims and derived knowledge must link to source versions, available locations, attribution and derivation activities. Authorship of a publication is distinct from intellectual contribution to a model. Year is metadata of an appropriately identified event or source; it is not automatically the model's date of invention. Multiple authors, contributions and sources may coexist. PROV-O reuse is subject to the standards assessment. Approved corpus-derived claims require identifiable source versions and precise available source anchors; unknown mandatory anchors prevent approval, not candidate recording. Original assertion act, extraction activity, record and evidence assessment retain independent identities.

## 6. Time, scope and context

**OC-12 — Temporal roles.** Distinguish valid time, observation event time, reference period, audience-specific availability time, recording time and revision time. Publication time is not necessarily public availability time. A correction supersedes an assertion record; a real-world change modifies the represented state. Preserve both historical records and their roles. Atemporal mathematical propositions need no economic validity interval merely because their publication has a date.

For date-only exact intervals, adopt [start,end) as a provisional fixture convention. Instants, unknown endpoints, explicitly unbounded intervals, ongoing status and imprecise dates must remain distinct. Do not equate unknown end with infinite validity. The revised CKR must specify boundary, granularity, timezone and comparison policies, including indeterminate comparison for imprecise or unknown bounds, audience-specific cutoff retrieval and recording-time versus effective supersession. Historical retrieval must not select a revision unavailable at the relevant cutoff.

**OC-13 — Contextual representation.** Preserve the conceptual interface F=(s,p,o,tau,pi,kappa,epsilon). The interface applies to atomic assertions; compound propositions retain their expression trees and are not forcibly flattened. The first three positions identify an atomic content pattern; the remaining components are structured qualifiers, not mandatory scalar fields. Proposition identity and assertion identity are distinct. Time and applicability may qualify content; attribution and extraction confidence usually qualify assertion or evidence records. Some temporal roles attach to source, event or observation rather than the proposition. Unknown, not applicable and specified must be distinguishable when required. Neither the tuple nor a named graph automatically asserts unqualified content. The revised CKR specifies the RDF-compatible encoding, including support for literals and OWL DL compatibility. No modified RDF data model is required. A predicate designator is an individual denoting an absolute relation IRI under a versioned registry, not the property itself. Registry mode distinguishes resource, literal and class-membership arguments; direction and argument compatibility are checked explicitly. Quotation alone never activates the denoted property or its domain/range inferences. A relation occurrence is separate from any proposition describing it.

## 7. Mathematics and economic mechanisms

**OC-14 — Mathematical semantics.** Distinguish mathematical object, expression, symbol occurrence, symbol binding, quantity kind and value. Symbols are scoped to a specification, equation or binding environment; identical glyphs do not establish identity. Distinguish equations defining quantities, model restrictions, identities, inequalities, stochastic relations and optimisation problems. Represent domains, units, currency, measurement basis, parameter restrictions and premises. Use external calculation or proof-checking when beyond OWL expressivity. Formula representation is not proof of correctness. Any executable mathematics profile must declare typed operators, binding and capture avoidance, domains, units, assumptions, tolerances where applicable, and external solver/proof interfaces. Unsupported constructs retain source notation and explicit unsupported status; no fabricated executable meaning.

**OC-15 — Economic causality.** Distinguish causal claims, correlations, accounting identities, mathematical dependencies, institutional obligations and explanatory mechanisms. A causal claim requires an explicit interpretation and scope; evidence or identification assumptions attach where applicable. A causal path does not automatically imply a causal effect between endpoints. A scenario is not an observed history. A theoretical possibility does not establish empirical frequency.

**OC-16 — Economic and regulatory distinctions.** Distinguish agent, institution, resource, ownership, claim, obligation, contract, transaction and market. Distinguish stock from flow, reporting entity from consolidation scope, nominal from real measurement basis, risk from exposure and realised loss. Regulatory claims carry authority, jurisdiction, effective period, applicability and exceptions; threshold satisfaction alone does not establish full compliance. Domain modules specialise these concepts, rather than forcing premature universal axioms at the foundation.

## 8. Modularity and inference policy

**OC-17 — Modular architecture.** Foundations define reusable categories; economic core specialises them; domain modules define disciplinary concepts; bridge modules express justified cross-domain relations. Dependency direction is explicit and versioned. Domains refer to the same canonical identifiers where meanings coincide. Mapping similarity is not equivalence. Candidate terms from corpus extraction remain separate from approved vocabulary. External imports require pinned versions, licences and compatibility review. Neo4j is a downstream projection, not the source of semantics. Module extensions must undergo bounded regression over a declared baseline signature; finite tests are not proof of conservative extension.

**OC-18 — Inference and validation.** Use open-world semantics for OWL reasoning, with explicit record constraints separately evaluated under documented SHACL entailment settings. OWL consistency does not establish empirical correctness. An unsatisfiable class need not make an ontology inconsistent unless an instance or other axiom requires it to be inhabited. Validate profile conformance, intended entailments, forbidden entailments, constraints, numerical semantics and interoperability separately. No release claim before tests execute.

## 9. Candidate formal axioms and counterexamples

The following are conceptual first-order schemata for later translation, not executable OWL. `⊑` means subclass and `⊥` empty class. Only justified axioms should enter the implementation.

- PersistentEntity ⊓ Occurrence ⊑ ⊥ (proposed modelling distinction).
- Event ⊑ Occurrence; Process ⊑ Occurrence.
- AssertionAct ⊑ Occurrence; AssertionRecord ⊑ InformationContent. An artefact may carry that record; the two are not identified.
- ModelSpecification ⊑ InformationContent; Proposition ⊑ InformationContent; AtomicContent ⊑ InformationContent.
- RoleAssignment has a bearer, role designation and relevant context in the explicit record profile. Do not confuse this shape requirement with an OWL existential axiom.
- `assumes(S,P)` does not entail P; `asserts(A,P)` does not entail P. No automatic unquoting or universal projection.
- `cites(D1,D2)` does not entail endorsement, contribution or derivation.
- `generalises(S2,S1)` does not entail identity or conditional equivalence.
- `observedAt(O,t)` does not entail `availableAt(O,t)`.
- `correlatesWith(X,Y)` does not entail `causes(X,Y)`.

The six relationship examples beginning with `assumes` are non-entailment requirements, not explicit negative axioms. Tests must run against consistent fixtures and the entire applicable import closure. Avoid declaring broad disjointness among scientific roles or states before representative counterexamples have been checked.

## 10. Traceability and prospective tests

The following groups map conceptual commitments to the existing requirement and competency-question families. They are design coverage, not executed tests. QA and domain requirements remain governed by the original ORS; some will be fulfilled only in later phases.

| Commitment | Requirements | Representative competency questions |
|---|---|---|
| OC-01 | SEM-01, MOD-06, QA-07 | CQ-21, CQ-63 |
| OC-02–03 | SEM-01, SEM-02, SCI-01 | CQ-21, CQ-29 |
| OC-04 | SEM-03, QA-05 | CQ-22, CQ-23 |
| OC-05–06 | SEM-04, SEM-06, SEM-07, FIN-01 | CQ-01, CQ-24, CQ-25, CQ-54, CQ-74 |
| OC-07–08 | SCI-01–SCI-08 | CQ-05–CQ-10, CQ-29–CQ-37, CQ-71, CQ-78 |
| OC-09–10 | SEM-05, EPI-01–EPI-03, CTX-02–CTX-03, CTX-05–CTX-06, PRV-03, PRV-05 | CQ-13, CQ-16, CQ-18, CQ-45–CQ-50, CQ-70–CQ-73, CQ-83 |
| OC-11 | PRV-01–PRV-05, SCI-07 | CQ-10, CQ-19, CQ-36, CQ-43–CQ-45, CQ-79–CQ-80 |
| OC-12 | TMP-01–TMP-05 | CQ-02–CQ-04, CQ-26–CQ-28, CQ-75–CQ-77 |
| OC-13 | CTX-01–CTX-07, RDF-01, RDF-04 | CQ-48–CQ-51, CQ-70, CQ-74, CQ-83 |
| OC-14 | MAT-01–MAT-07 | CQ-11–CQ-12, CQ-30, CQ-38–CQ-42, CQ-82 |
| OC-15–16 | EPI-04, FIN-01–FIN-05 | CQ-14–CQ-15, CQ-54–CQ-59 |
| OC-17 | MOD-01–MOD-06, RDF-03, QA-06–QA-07 | CQ-17, CQ-20, CQ-53, CQ-60–CQ-63, CQ-69, CQ-81 |
| OC-18 | RDF-02, QA-01–QA-11 | CQ-52, CQ-64–CQ-69 |

Required before promotion to implementation: review category boundaries against synthetic loan, historical rating, model-comparison, disputed claim, theorem and regulatory fixtures; document any amendments; identify the formal profile and testable encoding for each commitment. Use the existing CQ register as the authoritative question list.

## 11. Outstanding decisions and acceptance evidence

The minimal hierarchy above is a proposed bounded baseline, not a universal metaphysical partition. Remaining dependencies are explicit:

| Audit finding | Specification disposition | Evidence still required |
|---|---|---|
| AUD-01 | Atomic pattern, scoped proposition and assertion distinguished | CQ-49, CQ-70 fixtures; CKR identity contract |
| AUD-02 | Scientific roles separated from content | CQ-71 role-assignment fixture |
| AUD-03 | Minimal grammar commitment | CKR grammar and malformed/nested expression tests |
| AUD-04 | Registry separation and no unquoting | CKR schema and CQ-74 tests |
| AUD-05 | Partial hierarchy, identity and dependence criteria specified | Review, OWL satisfiability and countermodel tests |
| AUD-06 | Separate temporal roles and cutoff semantics required | CKR executable comparison rules and CQ-75–77 |
| AUD-07 | Automatic fact projection disabled | Consistent positive/denied/negated fixture and non-entailment |
| AUD-08 | Release scope delegated to revised ORS and CQ manifest | Approval and EGS release gate |
| AUD-11–12 | Mathematical profile and comparison semantics specified at commitment level | Later mathematical fixtures and comparison tests |
| AUD-13–14 | Distinct provenance and evidence assessments | CKR shapes and assessment tests |
| AUD-15 | Independent foundation remains proposed | Comparative mapping fixtures and approval |
| AUD-19 | Bounded regression required | EGS signature and regression evidence |

No audit issue is closed by this document alone. External mappings remain unverified; the exact state/relationship specialisations beyond the minimal slice are deferred until domain counterexamples justify them. Scope is governed by the revised requirements and competency manifest; no later-profile capability is claimed implemented. The original 18 commitment IDs are preserved. The revised CKR must supersede any conflicting earlier encoding, and EGS must enforce the agreed release profile. A separate consolidated remediation report will reconcile the full set.

## 12. Next step

Step 0.8.5 revises the Formal Contextual Knowledge Representation specification (CKR), including the typed grammar, predicate registry, temporal rules, assertion and scientific role identity, recovery contract and validation shapes. Step 0.8.6 revises governance. Neither OWL implementation nor formal validation has been performed here.
