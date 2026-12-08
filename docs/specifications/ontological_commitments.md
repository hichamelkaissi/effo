# EFFO — Ontological Commitments

| Field | Value |
|---|---|
| Document ID | EFFO-OC-001 |
| Version | 0.1.0-draft |
| Status | Proposed for review; not formally validated |
| Repository path | `docs/specifications/ontological_commitments.md` |
| Baseline | [Requirements](requirements.md), [Competency questions](competency_questions.md), [Standards reuse](standards_reuse.md), all 0.1.0-draft |

## 1. Purpose and decision policy

This specification establishes the conceptual commitments of the Economic & Financial Foundational Ontology (EFFO). It is independent of OmniFin, database implementation and corpus extraction. It specifies the meaning of categories and relationships before choosing their concrete RDF encoding. The words MUST and SHOULD follow EFFO-ORS-001. All commitments below are proposed, not approved axioms or claims of philosophical completeness.

**OC-01 — Minimal foundation.** Develop a small EFFO-native vocabulary, with explicit, justified mappings to external foundations. Do not assert conformance to BFO or DOLCE, or import either wholesale. Reconsider this choice if comparative modelling or import tests demonstrate a better alternative. Reuse compatible standard terms without redefining them. Distinguish reference semantics, OWL axioms, SHACL record constraints and external computational specifications.

## 2. Fundamental categories

The following is a conceptual signature, not an exhaustive partition or final OWL class hierarchy. An entity is anything individually referable in the modelled universe, including hypothetical objects when explicitly scoped. Inclusion in the graph does not establish real-world existence.

| Candidate category | Intended meaning | Example / counterexample |
|---|---|---|
| PersistentEntity | Entity whose identity can persist across changes | Bank; not its payment event |
| Occurrence | Event or process unfolding in time | Payment, liquidation process |
| Event | Occurrence considered as a bounded happening | Contract execution |
| Process | Occurrence considered in terms of progression | Loan servicing |
| State | Configuration or condition relative to a bearer, system or scenario | A bank's liquidity condition; not the report describing it |
| Characteristic | Quality, disposition or other attributable feature, potentially dependent on bearer | Creditworthiness; not its numerical estimate |
| RoleType | Context-dependent classification of a participant | Creditor; not necessarily a permanent type of bank |
| RoleAssignment | Participation of a bearer in a particular role and context | Bank A as creditor under Loan 1 |
| RelationOccurrence | Particular relationship with participants and possibly qualifiers | Loan arrangement; not the predicate denoting its type |
| AbstractObject | Non-physical object such as a mathematical structure or informational content | Function, proposition |
| InformationContent | Identifiable content capable of representation in one or more artefacts | Model specification, text of a theorem |
| InformationArtefact | A particular carrier or recorded representation of content | PDF version, dataset file |
| ScientificObject | Content used in scientific investigation or explanation | Model, theory, method |
| Proposition | Content susceptible to truth evaluation under an interpretation | A claim about a rate or a mathematical result |
| AssertionRecord | Identifiable record of advancing, reporting or endorsing content | A source's statement about inflation |
| AssertionAct | Occurrence of making an assertion | Publication of a claim, distinct from its record |
| Context | Qualifying information about interpretation, time, scope or applicability | Jurisdiction, model specification, scenario |
| QuantityValue | Magnitude with quantity kind and applicable unit or currency | GBP 100 million; not a loan itself |

**OC-02 — Category boundaries.** Persistent entities and occurrences are proposed disjoint categories for this modelling profile. Do not assert exhaustive coverage of Entity. Event and Process are not presumed disjoint. State and RelationOccurrence need not be disjoint from persistent or occurrent categories until their formalisation is resolved. ScientificObject may overlap InformationContent and AbstractObject. RoleType is a schema-level classification; RoleAssignment is an individual. Avoid treating every category label as an individual or every role as a rigid type. Distinguish property vocabulary from characteristic instances and relationship occurrences.

**OC-03 — Content versus carrier.** A model is not its publication; a mathematical expression is not its printed glyph sequence; a claim is not the act or record of asserting it. A publication may express several scientific objects and a scientific object may be represented by several publications. Content, carrier and event identities must not be collapsed.

## 3. Identity, dependence and participation

**OC-04 — Identity.** Stable IRIs identify canonical resources; equality is not established by spelling, a matching symbol, similarity score or shared source. Different IRIs do not by themselves entail different individuals under OWL. Explicit identity and difference require evidence. A legal entity can retain identity across name changes; a subsidiary is not automatically identical to its parent. Identity criteria are type-specific, documented and versioned. An ontology term IRI must not be repurposed for a changed meaning.

**OC-05 — Roles and dependence.** A role assignment links a bearer, role type and relevant relationship or context; time is attached where meaningful. A creditor role may terminate without the bank ceasing to exist. Distinguish existential dependence, contractual dependence, functional dependence, mathematical dependence and evidential dependence. Do not assert a universal transitive `dependsOn` relation. Mere participation is not identity, ownership or causation.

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
| Assumption | Proposition adopted in a specified reasoning context; not an observed fact by virtue of adoption |
| Definition | Stipulation or description of meaning within a vocabulary or theory |
| Hypothesis | Proposition proposed for investigation |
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
| relaxesAssumption | Qualified comparison → Assumption | Identifies both baseline and revised specification |
| alternativeFormulationOf | ModelSpecification → ModelSpecification | Does not imply equivalence |
| intendedFor | ModelSpecification → ProblemType | Intended use, not demonstrated success |
| usesSpecification | Application → ModelSpecification | Actual or proposed use status explicit |
| hasLimitation | ModelSpecification or Application → Limitation | Scope explicit |
| introducedIn | ScientificObject → Publication | Attributed historical claim with evidence |
| hasContribution | Publication or ScientificObject → Contribution | Contributor and role separately identified |
| cites | PublicationVersion → Publication or PublicationVersion | Not endorsement or priority |
| supports / challenges | EvidenceAssessment → Proposition | Attribution, method and scope explicit |

No blanket transitivity or equivalence is assigned to intellectual relations. A sufficient condition is not inferred necessary; relaxation of an assumption is not inferred solely from the absence of that assumption in another specification. Positive, normative and methodological content must remain distinguishable. A forecast is not a realised observation.

Example (synthetic): model M has specifications S1 and S2. S1 assumes constant volatility; S2 uses a stochastic volatility process. A comparison explicitly states S2 relaxes S1's assumption. S2 reduces to S1 under a documented parameter restriction and matching boundary conditions. A study applies S2 to a dataset. A publication introduces S1 and identifies contributors. Querying S2 must not return S1's assumptions as its own merely because both belong to M.

## 5. Propositions, assertions and evidence

**OC-09 — Assertion separation.** Distinguish proposition content, assertion record, assertion act, source document, evidence item and evidence assessment. An assertion record may refer to a proposition with a stance (affirmed, denied, questioned or reported), asserting agent where known, and context. Recording an attributed assertion does not entail the proposition itself. Competing claims can coexist without producing an inconsistent OWL theory. Complex propositions may require a structured expression beyond a single subject-predicate-object atom.

**OC-10 — Epistemic distinctions.** Classify claims by relevant content and role (observation, definition, assumption, hypothesis, theoretical result, forecast, regulatory statement, counterfactual, etc.). Distinguish claim kind from assertion stance, review status, validation status and degree of uncertainty. Separate extraction confidence, source reliability, statistical uncertainty and model uncertainty. A source's reliability is not sufficient to establish truth; repeated dependent sources are not automatically independent evidence. Do not infer falsity, zero, necessity or inapplicability from missing information. Explicit negation is separate from non-entailment.

**OC-11 — Provenance.** Claims and derived knowledge must link to source versions, available locations, attribution and derivation activities. Authorship of a publication is distinct from intellectual contribution to a model. Year is metadata of an appropriately identified event or source; it is not automatically the model's date of invention. Multiple authors, contributions and sources may coexist. PROV-O reuse is subject to the standards assessment.

## 6. Time, scope and context

**OC-12 — Temporal roles.** Distinguish valid time, observation/reference time, public availability time, recording time and revision time. Publication time is not necessarily public availability time. A correction supersedes an assertion record; a real-world change modifies the represented state. Preserve both historical records and their roles. Atemporal mathematical propositions need no economic validity interval merely because their publication has a date.

For date-only exact intervals, adopt [start,end) as a provisional fixture convention. Instants, unknown endpoints, explicitly unbounded intervals, ongoing status and imprecise dates must remain distinct. Do not equate unknown end with infinite validity. Step 0.5 will specify boundary, granularity, timezone and comparison policies.

**OC-13 — Contextual representation.** Preserve the conceptual interface F=(s,p,o,tau,pi,kappa,epsilon). The first three positions identify an atomic content pattern; the remaining components are structured qualifiers, not mandatory scalar fields. Proposition identity and assertion identity are distinct. Time and applicability may qualify content; attribution and extraction confidence usually qualify assertion or evidence records. Some temporal roles attach to source, event or observation rather than the proposition. Unknown, not applicable and specified must be distinguishable when required. Neither the tuple nor a named graph automatically asserts unqualified content. Step 0.5 selects the RDF-compatible encoding, including support for literals and OWL DL compatibility. No modified RDF data model is required.

## 7. Mathematics and economic mechanisms

**OC-14 — Mathematical semantics.** Distinguish mathematical object, expression, symbol occurrence, symbol binding, quantity kind and value. Symbols are scoped to a specification, equation or binding environment; identical glyphs do not establish identity. Distinguish equations defining quantities, model restrictions, identities, inequalities, stochastic relations and optimisation problems. Represent domains, units, currency, measurement basis, parameter restrictions and premises. Use external calculation or proof-checking when beyond OWL expressivity. Formula representation is not proof of correctness.

**OC-15 — Economic causality.** Distinguish causal claims, correlations, accounting identities, mathematical dependencies, institutional obligations and explanatory mechanisms. A causal claim requires an explicit interpretation and scope; evidence or identification assumptions attach where applicable. A causal path does not automatically imply a causal effect between endpoints. A scenario is not an observed history. A theoretical possibility does not establish empirical frequency.

**OC-16 — Economic and regulatory distinctions.** Distinguish agent, institution, resource, ownership, claim, obligation, contract, transaction and market. Distinguish stock from flow, reporting entity from consolidation scope, nominal from real measurement basis, risk from exposure and realised loss. Regulatory claims carry authority, jurisdiction, effective period, applicability and exceptions; threshold satisfaction alone does not establish full compliance. Domain modules specialise these concepts, rather than forcing premature universal axioms at the foundation.

## 8. Modularity and inference policy

**OC-17 — Modular architecture.** Foundations define reusable categories; economic core specialises them; domain modules define disciplinary concepts; bridge modules express justified cross-domain relations. Dependency direction is explicit and versioned. Domains refer to the same canonical identifiers where meanings coincide. Mapping similarity is not equivalence. Candidate terms from corpus extraction remain separate from approved vocabulary. External imports require pinned versions, licences and compatibility review. Neo4j is a downstream projection, not the source of semantics.

**OC-18 — Inference and validation.** Use open-world semantics for OWL reasoning, with explicit record constraints separately evaluated under documented SHACL entailment settings. OWL consistency does not establish empirical correctness. An unsatisfiable class need not make an ontology inconsistent unless an instance or other axiom requires it to be inhabited. Validate profile conformance, intended entailments, forbidden entailments, constraints, numerical semantics and interoperability separately. No release claim before tests execute.

## 9. Candidate formal axioms and counterexamples

The following are conceptual first-order schemata for later translation, not executable OWL. `⊑` means subclass and `⊥` empty class. Only justified axioms should enter the implementation.

- PersistentEntity ⊓ Occurrence ⊑ ⊥ (proposed modelling distinction).
- Event ⊑ Occurrence; Process ⊑ Occurrence.
- AssertionAct ⊑ Occurrence; AssertionRecord ⊑ InformationArtefact (record may be digital).
- ModelSpecification ⊑ InformationContent; Proposition ⊑ InformationContent.
- RoleAssignment has a bearer, role designation and relevant context in the explicit record profile. Do not confuse this shape requirement with an OWL existential axiom.
- `assumes(S,P)` does not entail P; `asserts(A,P)` does not entail P. No automatic unquoting or universal projection.
- `cites(D1,D2)` does not entail endorsement, contribution or derivation.
- `generalises(S2,S1)` does not entail identity or conditional equivalence.
- `observedAt(O,t)` does not entail `availableAt(O,t)`.
- `correlatesWith(X,Y)` does not entail `causes(X,Y)`.

The last six items are non-entailment requirements, not explicit negative axioms. Tests must run against consistent fixtures and the entire applicable import closure. Avoid declaring broad disjointness among scientific roles or states before representative counterexamples have been checked.

## 10. Traceability and prospective tests

The following groups map conceptual commitments to the existing requirement and competency-question families. They are design coverage, not executed tests. QA and domain requirements remain governed by the original ORS; some will be fulfilled only in later phases.

| Commitment | Requirements | Representative competency questions |
|---|---|---|
| OC-01 | SEM-01, MOD-06, QA-07 | CQ-21, CQ-63 |
| OC-02–03 | SEM-01, SEM-02, SCI-01 | CQ-21, CQ-29 |
| OC-04 | SEM-03, QA-05 | CQ-22, CQ-23 |
| OC-05–06 | SEM-04, SEM-06, FIN-01 | CQ-01, CQ-24, CQ-25, CQ-54 |
| OC-07–08 | SCI-01–SCI-08 | CQ-05–CQ-10, CQ-29–CQ-37 |
| OC-09–10 | SEM-05, EPI-01–EPI-03, CTX-02–CTX-03, PRV-03 | CQ-13, CQ-16, CQ-18, CQ-45–CQ-50 |
| OC-11 | PRV-01–PRV-04, SCI-07 | CQ-10, CQ-19, CQ-36, CQ-43–CQ-45 |
| OC-12 | TMP-01–TMP-05 | CQ-02–CQ-04, CQ-26–CQ-28 |
| OC-13 | CTX-01–CTX-04, RDF-01 | CQ-48–CQ-51 |
| OC-14 | MAT-01–MAT-06 | CQ-11–CQ-12, CQ-30, CQ-38–CQ-42 |
| OC-15–16 | EPI-04, FIN-01–FIN-05 | CQ-14–CQ-15, CQ-54–CQ-59 |
| OC-17 | MOD-01–MOD-06, RDF-03, QA-06–QA-07 | CQ-17, CQ-20, CQ-53, CQ-60–CQ-63, CQ-69 |
| OC-18 | RDF-02, QA-01–QA-08 | CQ-52, CQ-64–CQ-69 |

Required before promotion to implementation: review category boundaries against synthetic loan, historical rating, model-comparison, disputed claim, theorem and regulatory fixtures; document any amendments; identify the formal profile and testable encoding for each commitment. Use the existing CQ register as the authoritative question list.

## 11. Outstanding decisions

1. Confirm independent minimal foundation versus adoption of an external upper ontology using representative mapping fixtures; no formal comparison has been executed.
2. Resolve state and relation-occurrence dependence, role metamodel and the exact disjointness hierarchy.
3. Define proposition identity and expression normalisation; do not equate logically equivalent expressions automatically.
4. Select RDF 1.1 contextual encoding and verify OWL 2 DL separation of vocabulary and assertion resources, including literal objects.
5. Specify assertion stance, time precision, interval boundaries, applicability logic and treatment of complex conditions.
6. Pin external dependencies and mathematical expression format; determine licences and import closure.
7. Translate commitments into OWL axioms, shapes, query fixtures and external verification procedures in subsequent stages.

## 12. Next step

Step 0.5 — Formal Contextual Knowledge Representation will specify the canonical RDF encoding, identity of propositions and assertions, temporal and provenance roles, applicability conditions, and epistemic qualification. It will include positive and negative RDF examples and a mapping to the seven-component conceptual interface. Step 0.6 will formalise engineering and governance conventions before foundational implementation.
