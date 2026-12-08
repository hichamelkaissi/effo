# EFFO — Architectural Audit and Remediation Plan

**ID:** EFFO-AUD-001  
**Version:** 0.1.0-draft  
**Status:** Internal architectural review; proposed corrections, not implemented  
**Scope:** Six Phase 0 specifications, not an implemented ontology.

## 1. Method and verdict

Reviewed the requirements (ORS), competency questions (CQ), standards reuse (SRA), ontological commitments (OC), contextual representation (CKR) and engineering governance (EGS). The review challenges internal definitions, example graphs, formal-language boundaries and testability. The Ontology Design Guide informs the methodology. This is a desk audit, not independent expert certification, a comprehensive literature review or execution of an OWL reasoner. Existing files are unchanged. References below identify sections of those files. No claim of exhaustive coverage is made.

**Verdict:** Suitable for a bounded experimental prototype after the blocking semantic decisions below are resolved. Not ready for a validated release. The architecture should be retained but its specification refined. A mapped requirement is not a satisfied requirement.

Severity: P0 = resolve before implementing the affected normative foundation; P1 = resolve before claiming the relevant release capability; P2 = explicitly defer or resolve before the relevant domain release. P0 does not prevent disposable experiments used to investigate a design.

## 2. Findings and proposed remediation

| ID | Severity | Evidence / location | Finding and proposed resolution | Acceptance evidence |
|---|---|---|---|---|
| AUD-01 | P0 | CKR §2; ORS CTX-02; CQ-49 | Atom, qualified content and proposition are not consistently distinguished across documents. Define an atom as an unasserted syntactic pattern, qualified proposition as truth-evaluable content with scope and polarity, assertion record as attribution and stance. Same atom with different truth-relevant conditions is not necessarily the same proposition. Revise CTX-02 and CQ-49 accordingly. | Same atom, different scopes, distinct qualified contents; two sources asserting the same qualified content retain separate assertion IDs. |
| AUD-02 | P0 | CKR §§2,6–7 | Claim kind is attached to qualified content, but assumption/hypothesis may be roles relative to a model or investigation, not intrinsic content types. Separate structural content type from contextual scientific role and assertion stance. Permit multiple compatible roles. | One proposition assumed in model A and tested in study B without duplication or inference of truth. |
| AUD-03 | P0 | CKR §§2,7,12; OC-09,14 | Complex content is acknowledged but grammar is absent. Define a minimal typed syntax with atom, explicit negation, conjunction, disjunction, implication; define operator arity, scope, well-formedness and semantics. Quantification, binding and modal operators need an explicit later profile if not implemented initially. Prevent unintended evaluation by OWL. | Reject malformed expressions; distinguish not(P and Q) from not(P) and Q; preserve scope through serialisation. |
| AUD-04 | P0 | CKR §3; EGS §§4,11 | Designator registry is required but no schema or exact mapping contract exists. Specify object/data/class-membership modes, allowed argument types, inverse direction, uniqueness, absolute IRI and version rules; distinguish a relation designator from the denoted property. Quoted arguments must not acquire types merely from being quoted. | Reject mismatched literal/resource designator, relative IRI, unknown predicate, wrong direction; test no automatic entailment. |
| AUD-05 | P0 | OC §2,§9; EGS §9 | Category signature intentionally incomplete; identity and dependency criteria remain provisional. Approve only a small hierarchy with explicit positive/negative commitments; distinguish assertion act, record, content, carrier and role. Avoid universal disjointness and class/individual conflation. | Countermodels for role change, content in two carriers, model versions and event/process overlap; satisfiability checks. |
| AUD-06 | P0 | CKR §5,§9; CQ-02–04,26–28 | Temporal prose leaves several executable cases unresolved: partial dates, uncertain start/end, explicitly unbounded intervals, recording versus effective supersession, audience-specific availability. Define comparison inputs and outputs, endpoint status and cutoff policies. Separate observation event time from reference period. | Boundary, timezone, imprecision, future revision, embargo, audience and unknown-end tests. |
| AUD-07 | P0 | CKR §§3,6,9,12; EGS §11 | Acceptance/projection policy is open. Define retrieval of attributed claims as default; prohibit unconditional promotion. For initial release disable automatic fact projection entirely unless a separately approved policy exists. Distinguish explicit negation, denial, non-entailment and query absence. | Affirmed/denied conflicting claims coexist; neither base fact nor its negation is automatically entailed. |
| AUD-08 | P0 | EGS §§9,11; CQ §5 | No approved per-requirement release scope manifest. Define bounded foundational slice and classify all requirements and CQs; do not label full domain coverage as release target. | Machine-checkable manifest, no unclassified IDs, every in-scope MUST has evidence. |
| AUD-09 | P1 | CKR §9 | Example query returns handles for validity, provenance and scope, plus kind/stance, not full observation, availability, recording, revision and assessment data. Distinguish reference-level recovery from complete graph recovery. Specify closure traversal, role labels, cardinalities, deduplication and treatment of multiple sources. | Recover full scoped graph including independent assessments and literal identity; no false claim of full recovery from the example SELECT. |
| AUD-10 | P1 | CKR §8,§10 | Fixture contains only complete resource assertions; literal atom is explicitly incomplete. Shapes validate atomic positions only, not a full record. Add complete literal assertion and all mandatory linked-node shapes, registry checks and target coverage. | Both valid resource/literal records conform; malformed records and invalid targets fail with expected violations. |
| AUD-11 | P1 | ORS MAT-01–06; OC-14; CKR §7 | Formula storage and symbol links do not define executable mathematical semantics. Specify expression language, types, binding, domains, units, operator dictionaries, assumptions, numerical tolerances and external solver/proof interfaces; retain source notation. | Alpha-renaming, symbol shadowing, dimensional mismatch, stochastic operator, scoped proof and expression round-trip fixtures. |
| AUD-12 | P1 | OC-08; SCI-03,05; CQ-06–09 | Model comparisons require identifiable baseline and revised specification, parameter map, preserved assumptions and evidence. A missing assumption is not a relaxation. Distinguish necessary/sufficient conditions relative to an explicit result or derivation, not globally. | Relaxation vs omission; conditional reduction vs equivalence; sufficient-not-necessary counterexample. |
| AUD-13 | P1 | CKR §6; PRV-01–04 | Source version, contributor, original assertion act, extraction activity and assessment need separate identity and cardinality profiles. Unknown provenance must not satisfy a source-traceability requirement for an approved corpus-derived claim. | Missing source anchor blocks approval where required; independent extraction activities preserve the original source claim. |
| AUD-14 | P1 | CKR §6; EPI-02 | Confidence scales and uncertainty interpretation are intentionally unspecified. Require typed assessment target, method, scale and assessor; no universal certainty score or automatic combination of dependent evidence. | Separate extraction score, probability estimate, model uncertainty and source reliability. |
| AUD-15 | P1 | SRA §§2–3,6; OC-01 | Independent upper foundation is proposed but comparative tests against BFO/DOLCE are absent. Perform a bounded category/identity mapping comparison; avoid assuming independence is superior. | Recorded alternatives, counterexamples, exact versions and compatibility reports for any adopted imports. |
| AUD-16 | P1 | SRA §5 | Scientific standards review is not exhaustive. Investigate nanopublications, scientific claim patterns, model ontologies and mathematical knowledge representations before finalising scientific mappings or asserting novelty. | Document exact sources, feature matrix and mapping/reuse decisions. No originality claim based solely on seven slots. |
| AUD-17 | P1 | EGS §§3,5,7–8 | Namespace, import resolver, toolchain, external licences and dependency pins are not operational. Use experimental namespace until controller verified; separate normative OWL, shapes and RDF data; pin actual artefacts and tools. | Reproducible offline import closure, profile report, licence manifest, permanent resolution checks before release. |
| AUD-18 | P1 | CQ §§2,6–7; EGS §8 | Test method definitions are good, but no executable test manifest exists. For queries specify graph, entailment regime, multiplicity and expected bindings; set comparison may conceal duplicated results where counts matter. For non-entailment check consistency and reasoner entailment, not graph absence. | Machine-readable fixtures and expected results, deliberately failing tests, separate profile/consistency/SHACL reports. |
| AUD-19 | P1 | ORS MOD-04; EGS §§2,7 | Acyclic import graph does not guarantee conservative extension or preservation of prior entailments. Define a bounded regression signature and expected changes; do not claim a full conservative-extension proof from finite tests. | Baseline vs extended-module entailment comparisons and migration report. |
| AUD-20 | P2 | FIN-01–05; OC-15–16 | Long-term scope lacks detailed financial lifecycle and economic distinctions, including legal vs beneficial ownership, netting, contingent claims, accounting recognition vs economic exposure, nominal/real basis, frequency/aggregation, institutional jurisdiction and regulatory exceptions. Domain modules should define these rather than overloading the foundation. | Domain-specific requirements and adversarial fixtures before corresponding releases. |
| AUD-21 | P2 | OC-15; FIN-04 | Causal claims have scope but no formal intervention/counterfactual or identification profile. Distinguish structural-model mechanisms, estimated effects and explanatory claims. No automatic causal transitivity. | Confounding, intervention vs observation, model-specific effect and counterfactual tests. |
| AUD-22 | P2 | CKR §11; RDF-03; EGS §8 | Neo4j projection criteria are stated but no implementation exists; canonical RDF remains authoritative. Defer adapter until semantics stable; test round-trip of identifiers, lexical values, scopes and attribution. | Documented reversible projection for supported subset and explicit unsupported cases. |

## 3. Proposed clarification of the contextual interface

Keep the seven-component interface as a view of an atomic assertion, not a complete grammar or unique identifier.

- Atom: ordered RDF-compatible subject, predicate designation and object; no assertion of truth.
- Qualified proposition: atom or structured logical expression, truth-relevant scope, polarity and interpretation. Scope changes may change the proposition.
- Assertion record: identifiable act/record attribution, stance, source, recording information and assessment links; multiple records can reference one qualified proposition.
- Scientific role: context-relative adoption or use of content, such as assumption or hypothesis; separate from structural content type.
- Evidence assessment: target, evidence, assessor, method and conclusion; separate from assertion and source reliability.

A compound proposition has no forced seven-slot flattening. A genuine n-ary economic relation uses participant roles in an identified relation occurrence. A claim about that relation is a separate proposition. The tuple must not be described as novel merely because existing techniques are combined.

## 4. Adversarial test additions (proposed identifiers, not yet inserted into CQ catalogue)

| Candidate ID | Test | Required result |
|---|---|---|
| CQ-70 | Same atom, different truth-relevant scope | Distinct qualified propositions |
| CQ-71 | One proposition adopted as assumption and tested as hypothesis | Contextual roles preserved |
| CQ-72 | Explicit negation versus denied positive claim | Distinct records, no unlicensed negative entailment |
| CQ-73 | Nested conditions with different operator scope | Structural distinction preserved |
| CQ-74 | Quoted relation has declared domain | Quotation alone does not type its subject |
| CQ-75 | Source available to one audience but embargoed to another | Cutoff query selects correct audience only |
| CQ-76 | Reference period differs from observation event date | Both recovered distinctly |
| CQ-77 | Historical revision recorded after query cutoff | Original known value remains retrievable |
| CQ-78 | Same model name, incompatible specifications | No automatic identity or assumption propagation |
| CQ-79 | Missing provenance on approved extracted claim | Approval profile rejects incomplete record |
| CQ-80 | Two identical result rows from different evidence records | Record identity and required multiplicity preserved |
| CQ-81 | Extension creates unintended entailment in baseline vocabulary | Regression detects difference |
| CQ-82 | Bound variable renamed without capture | Mathematical binding preserved; no identity from glyph |
| CQ-83 | Compound proposition exported through atomic interface | Explicit unsupported response or structured expression, never fabricated atom |

## 5. Remediation sequence

1. Review and approve bounded release scope (AUD-08); use temporary IRIs for prototypes.
2. Resolve P0 semantics through architecture decision records and revisions to ORS, CQ, OC, CKR and EGS. In particular, clarify CTX-02 and CQ-49, define core content grammar and predicate registry, temporal comparison policy and no automatic projection.
3. Add the proposed tests to the catalogue with requirement mappings; update requirements where genuinely new obligations arise. Preserve existing identifiers and change history.
4. Construct an experimental entity/content/assertion vertical slice; implement positive and negative fixtures and exact executable test manifests.
5. Resolve relevant P1 issues before claiming those capabilities; classify remaining issues explicitly as deferred. Review external vocabulary reuse and licence constraints before import.
6. Execute actual profile, reasoning, SHACL, query and round-trip tests. Publish a report distinguishing passed, failed, blocked, deferred and not run.

## 6. Exit criteria

No unresolved P0 decision in the selected normative slice; revised specifications mutually consistent; scope manifest approved; test contracts defined; no unverified claims of formal completeness, novelty or release validation. A finite passing suite supports only its tested scope, not exhaustive correctness. Public documentation may remain labelled draft while remediation proceeds.

## 7. Audit limitations

This is an internal, source-based design review. The severity assignments and proposed changes are recommendations rather than approved decisions. No external standards were newly verified, no ontology axioms were implemented, no logical consistency proof or independent review was conducted, and no GitHub files were modified. The source documents are preserved unchanged.
