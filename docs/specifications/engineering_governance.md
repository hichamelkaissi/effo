# EFFO — Engineering and Governance Specification

**Identifier:** EFFO-EGS-001  
**Version:** 0.2.0-draft  
**Status:** Proposed for review  
**Phase:** 0.8.6 (remediation of 0.6)  
**Licence:** MIT for original EFFO material, subject to the repository licence; third-party material retains its applicable terms.

## 1. Purpose and authority

This specification defines the engineering and governance rules for the Economic & Financial Foundational Ontology (EFFO). It accompanies [requirements](requirements.md), [competency questions](competency_questions.md), [standards reuse](standards_reuse.md), [ontological commitments](ontological_commitments.md) and [contextual representation](contextual_representation.md). These documents constitute a proposed baseline, not evidence of a released or validated ontology. Requirements take precedence over implementation convenience; conflicts between specifications must be resolved through a recorded decision and corresponding updates, not silent reinterpretation.

MUST indicates a mandatory rule for the applicable release; SHOULD indicates a recommendation requiring a documented rationale for departure; MAY indicates an option. Release scope determines which capabilities are implemented, not whether an implemented capability may disregard its applicable MUST requirements.

## 2. Engineering architecture

| ID | Rule | Acceptance evidence |
|---|---|---|
| ENG-01 | Canonical ontology artefacts MUST use RDF 1.1-compatible Turtle and satisfy the selected OWL 2 DL profile, subject to approval of the profile decision. | Parser and profile reports. |
| ENG-02 | Foundational modules MUST not depend on economic domain modules; domain modules MUST reuse common concepts rather than duplicate them. | Import graph and term ownership checks. |
| ENG-03 | Bridge modules MUST make cross-domain commitments explicit; mappings MUST distinguish equivalence, subsumption and weaker alignment. | Mapping review and entailment tests. |
| ENG-04 | Canonical semantics MUST remain independent of Neo4j, OmniFin and extraction implementations. | RDF export and independence review. |
| ENG-05 | Atomic content, qualified propositions, assertion records, scientific roles, assessments and predicate designators MUST follow CKR 0.2.0-draft. Automatic fact projection MUST be disabled in F, including for approved assertions. | Positive and negative entailment tests. |

### Proposed repository layout

```text
EFFO/
  assets/
  docs/
    specifications/
    decisions/
  ontology/
    foundations/
    core/
    domains/
    bridges/
    mappings/
    effo.ttl
  imports/
    manifest.json
  constraints/
  tests/
    fixtures/
    queries/
    expected/
    manifests/
    reports/
  registry/
    terms.json
    predicates.json
  scripts/
  .github/workflows/
  README.md
  LICENSE
  CONTRIBUTING.md
  CHANGELOG.md
```

The planning manifest `docs/specifications/competency_manifest.json` accompanies the revised CQ document. Only existing specification documents and this planning manifest are assumed to exist. Other paths are planned. The root ontology is an import entry point; release distributions may additionally contain a documented merged export. Module import edges point from dependent to dependency. Foundations may depend on explicitly approved external artefacts or lower foundational modules; core depends on foundations; domains depend on core/foundations; bridges depend on the modules they connect. Mapping modules are opt-in unless explicitly approved. No cyclic internal imports are permitted in the initial engineering profile. Cross-domain references that induce dependencies must be declared. Test fixtures and SHACL graphs remain separate from the normative OWL ontology.

## 3. Identifiers and namespaces

| ID | Rule | Acceptance evidence |
|---|---|---|
| ENG-06 | Every released class, property and controlled individual MUST have a stable IRI and one owning module. | Registry uniqueness and ownership check. |
| ENG-07 | A published IRI MUST NOT be reused for an incompatible meaning. | Registry diff and migration review. |
| ENG-08 | Ontology IRIs and version IRIs MUST be distinct; version IRIs MUST resolve to immutable release artefacts after publication. | Resolution and release manifest tests. |

Candidate namespace: `https://w3id.org/effo/`. This is an illustrative proposal, not a registered or verified namespace. Maintainers must establish control and persistence before the first public ontology release. Use `https://example.org/effo/` in experimental fixtures until a permanent namespace is approved; fixture identifiers must not become public canonical identifiers accidentally.

Proposed term names: `UpperCamelCase` for classes and named vocabulary individuals; `lowerCamelCase` for properties; `lower_snake_case` for filenames. For example, `ScientificModel`, `ModelSpecification`, `hasAssumption`, `subjectResource`, `predicateDesignator`. Labels are human-readable English and need not equal local names. Use British English for documentation, preserve source terminology and external identifiers. Avoid embedding release numbers, domain hierarchy or changeable labels into the identity of a term. The proposed local-name scheme does not imply a unique-name assumption in OWL.

Maintain a term registry with IRI, category, label, owning module, definition, introduction release, status, replacement (if applicable), decision reference and source. Preserve upstream IRIs for adopted terms. Do not mint an EFFO duplicate solely to obtain consistent spelling. Instance and assertion identifiers are distinct from vocabulary identifiers; identity and deduplication must follow the contextual specification rather than label matching or unreviewed `owl:sameAs`.

## 4. Term and axiom authoring

| ID | Rule | Acceptance evidence |
|---|---|---|
| ENG-09 | Released terms MUST have an English label, definition, category and ownership record. | Annotation linter. |
| ENG-10 | Logical axioms MUST have a rationale and appropriate positive/negative tests when they introduce significant inference. | Decision and test references. |
| ENG-11 | Domain/range MUST be treated as inference axioms, not input validation; SHACL MUST express required record constraints separately. | Reasoner and shape tests. |
| ENG-12 | Scientific claims MUST retain model specification, assumptions, provenance and epistemic distinctions where applicable. | Scientific competency tests. |

Definitions should state essential meaning rather than merely repeat a label. Document examples, counterexamples, scope and applicable identity criteria for ambiguous concepts. Declare object, datatype and annotation properties explicitly. Review disjointness, equivalence, inverse properties, cardinality, transitivity, property chains and keys for global effects and profile restrictions. Do not assume missing data is false or zero; OWL uses open-world semantics and does not generally assume distinct names denote distinct objects. A SHACL failure is not necessarily an OWL inconsistency. Do not infer causation from association, endorsement from citation, or empirical truth from a model assumption.

Predicate designators are controlled individuals linked to their intended predicate IRIs via a documented registry. They are not executable properties simply because a mapping exists. Automatic projection is disabled in F. A later approved projection profile MUST specify acceptance, scope, polarity, target graph and provenance; preserve original assertion records. Mathematical payload formats and external computation remain subject to the decisions in the preceding specifications.

### 4.1 Normative implementation boundaries

For F, implement the typed atom and Boolean expression grammar in CKR §§2–3, with explicit operator arity, acyclicity and argument validation. Compound syntax is data, not automatically interpreted OWL axioms. Reject unsupported constructs explicitly; quantification and executable mathematical semantics belong to later profiles. Keep content, carriers, assertion acts, assertion records, scientific role assignments and assessments distinct; a role or review approval does not establish truth. Validate predicate registry entries against a pinned vocabulary graph, including absolute IRI, declaration kind, direction, signature and registry version; quoted arguments must not acquire denoted-property types. Use separate validation rules for resource and literal atoms. Record literal lexical form, datatype and language where relevant; round-trip tests must check these, not only value equality.

Temporal tests MUST implement CKR §5: exact end exclusion, imprecision, unknown versus unbounded endpoints, incomparable calendars/granularities, audience-specific availability and historical effective/recording cutoffs. Observation time and reference period remain separate. Preserve original and revised assertions. Unknown provenance may be recorded for candidates but must not satisfy approval of a corpus-derived claim. Independent evidence assessments must retain identity, method, target and scale. Apply shapes to complete records and linked nodes, not just atomic positions; orphaned or mistyped nodes require explicit target-coverage tests.

## 5. Dependency and licensing policy

ENG-13: External imports MUST be pinned, reviewed and reproducible. ENG-14: Original EFFO content MUST be separated from third-party content whose licence or redistribution obligations differ. Maintain an import manifest with the source URL, ontology IRI, version IRI or release tag, checksum, transitive imports, licence, attribution, selected terms, reuse mode, reviewer and compatibility report. Reuse modes are direct vocabulary reuse, approved import, mapping, adaptation, or interoperability only. Never automatically import an entire vocabulary merely because its namespace is used.

Candidate standards and their intended roles remain as stated in the standards assessment. Build and test against pinned local copies or an explicit resolver; CI must not silently fetch mutable upstream content. Preserve licence notices. Verify redistribution rights for examples, imported axioms, datasets and documentation independently. MIT does not relicense third-party artefacts. Use synthetic fixtures by default; do not commit proprietary corpus text, confidential financial data, credentials or personal information. Record rejected dependencies and the reason for rejection. For every adopted mapping or import, record exact upstream version, licence disposition, import closure, category comparison, expected and prohibited entailments. The revised SRA resource register is a candidate list, not licence clearance or a compatibility result. Missing pins, licences or resolution evidence block the relevant release gate. Run the release build with network access disabled after dependencies have been staged; fail on unresolved or undeclared dependencies.

## 6. Governance and contributions

ENG-15: Semantic changes MUST have a traceable proposal, review and decision. ENG-16: Automatically extracted terms and claims MUST remain candidates until approved; extraction must not silently change ontology axioms.

Initially the project maintainer is the decision authority; additional reviewers may be appointed without inventing an existing committee. Proposed roles are maintainer, domain reviewer, ontology reviewer and contributor. One person may fulfil multiple roles initially; record when independent review is unavailable. High-impact logical changes should receive independent semantic review before stable release.

Contribution workflow:

1. Open an issue describing the requirement, competency question, use case and proposed change.
2. Search for existing terms and external reuse candidates; identify ownership and potential conflicts.
3. Submit a branch and pull request containing definitions, axioms, fixtures, tests, documentation and licence declarations as relevant.
4. Run automated checks; record expected new entailments, prohibited entailments and migration implications.
5. Review domain semantics and logical effects. Resolve objections or explicitly defer the change.
6. Merge only after approval and passing applicable checks; update the registry, changelog and traceability records.

Architecture decision records (ADRs) shall include ID, status (proposed/accepted/rejected/superseded), date, context, alternatives, decision, rationale, consequences, evidence, linked requirements/CQs and superseding record. Use filenames such as `ADR-0001-namespace.md`. Decisions are not accepted merely because a draft recommends them. No external publication or repository write is implied by this document.

### 6.1 Decision rights and review thresholds

The maintainer approves scope, public namespace, canonical semantics, external imports and releases. Contributors may propose changes; a designated reviewer may approve routine editorial corrections with no semantic effects under delegated authority. Changes to identity, truth/projection, logical grammar, temporal semantics, property signatures, mappings, release scope or licences require an ADR and maintainer approval. Record reviewer identity and whether independent review occurred. Do not invent a committee or certify independence where the maintainer is the sole reviewer. Review pending decisions at each implementation increment and release candidate; unresolved P0 decisions block normative implementation of affected modules. Disposable experiments are permitted and clearly labelled non-normative. Public drafts may be published as drafts without claiming validation.

## 7. Versioning, deprecation and release integrity

ENG-17: Releases MUST be immutable, identifiable and accompanied by a semantic change log. ENG-18: Breaking changes MUST have migration guidance and regression evidence.

Adopt a proposed SemVer-inspired policy: MAJOR for incompatible public semantic changes, MINOR for compatible extensions, PATCH for corrections that preserve the documented contract. Pre-1.0 releases may introduce incompatible changes, but must flag them explicitly. Class additions can change entailments through axioms; compatibility must be evaluated semantically, not inferred from file diffs or version labels. Use prerelease tags for drafts and release candidates. Do not reuse a release tag or overwrite published release artefacts.

Deprecate obsolete terms with `owl:deprecated true` where appropriate, a human-readable reason, a replacement link if one exists, and migration instructions. Never declare equivalence solely because a replacement exists. Keep historical IRIs resolvable and retain a record of their original meaning. Distinguish ontology release dates from economic validity dates, model versions and publication dates.

Each public ontology release should contain canonical Turtle modules, root import entry point, shapes, version and dependency manifests, documentation, licence notices, changelog, competency-test report, known limitations and checksums. A machine-readable manifest records the commit and tool versions. GitHub tags are proposed release anchors; permanent resolution must be checked independently.

### 7.1 Bounded semantic regression contract (AUD-19)

For each proposed extension, pin a baseline release/import closure, the tested vocabulary signature, fixtures, reasoner/profile and a finite suite of entailment/non-entailment queries. Run both baseline and candidate with identical settings; require consistency of both, compare named-class satisfiability and expected query bindings, and report added/lost entailments. Record intentional changes in an ADR with migration guidance and updated expectations. Unexpected differences block merge until explained and reviewed. An acyclic import graph and a passing finite suite do not prove conservative extension. Full conservative-extension proof is not required by F and must not be claimed.

## 8. Validation and continuous integration

| ID | Gate | Expected evidence |
|---|---|---|
| ENG-19 | Syntax and structure | All canonical RDF and shape graphs parse; imports resolve; identifiers and ownership are valid. |
| ENG-20 | OWL profile and reasoning | OWL 2 DL profile check, consistency and no unintended unsatisfiable named classes. |
| ENG-21 | SHACL conformance | Positive fixtures conform and deliberately malformed fixtures fail with expected constraint reports. |
| ENG-22 | Competency questions | Expected query results, entailments and non-entailments pass for the declared release scope. |
| ENG-23 | Computation and interoperability | Applicable external mathematical/temporal checks and RDF round-trips preserve documented semantics. |
| ENG-24 | Reproducibility | Pinned tool/dependency versions, fixture checksums, commands and machine-readable reports. |

Candidate tooling: RDFLib for RDF parsing and SPARQL; OWL API/ROBOT or equivalent for profile checking; HermiT or equivalent for OWL reasoning; pySHACL or equivalent for SHACL; pytest or equivalent for orchestration. Select and pin versions in Phase 1 after compatibility tests. GitHub Actions is the proposed CI platform, not an existing workflow. Run checks on pull requests and release candidates; block release when required checks fail or are not executed. An unavailable reasoner is a blocked gate, not a pass.

Use separate fixtures for query, entailment, non-entailment, constraints, computation and regression tests. Declare the entailment regime, graph selection and closed-world assumptions for each test. A missing query result is not proof of logical negation. Negative entailment tests require checking non-entailment under the selected semantics, not simply omitting a triple from the asserted graph. Run OWL consistency and class satisfiability checks on the resolved import closure. Check intentional negative fixtures separately from valid release graphs. Preserve expected results as versioned artefacts. For round-trips compare graph isomorphism where appropriate and separately test preservation of contextual fields, literals, provenance, conditions and assertion identity; graph isomorphism alone does not establish semantic correctness of a projection. Do not report a parsed shape graph as SHACL validation.

### 8.1 Test contracts and evidence (AUD-10, AUD-18)

The planning manifest is not an executable test manifest. Preserve CQ identifiers and create stable child test identifiers (for example `CQ-01-F-01`) for independently verifiable cases. Each executable entry MUST identify requirement IDs, profile, fixture paths and checksums, graph selection, entailment regime, method, expected result, comparator, command/tool version and evidence location. For SELECT specify variables, RDF-term comparison and set/bag or ordered semantics; for ASK specify the expected Boolean. Do not discard duplicate rows where multiplicity matters. For non-entailment, check consistency first and then test entailment of the explicit axiom under the declared reasoner semantics; absence from a graph is insufficient. For SHACL, record target coverage, expected conformance and expected focus node/path/constraint for malformed fixtures. For computations declare input types, precision, boundary policy and tolerance. For regression record baseline and candidate signatures. Unsupported or timed-out checks are BLOCKED, not passing.

Status vocabulary: NOT_RUN, PASS, FAIL, BLOCKED, DEFERRED, NOT_APPLICABLE. Only PASS with actual evidence counts towards acceptance. DEFERRED and NOT_APPLICABLE require an approved scope decision and rationale; they cannot waive an in-scope mandatory obligation. Keep immutable test reports tied to commit, dependency checksums and tool versions. Test the harness with deliberately failing fixtures. CI must reject missing or stale evidence, unknown requirement IDs, manifest/document drift, and failures of applicable mandatory checks. The planning JSON must remain synchronised with ORS/CQ through a deterministic generator or a comparison check; no claim that this infrastructure already exists.

## 9. First foundational release scope and acceptance

The proposed v0.1.0 foundational capability profile F is bounded by ORS §9 and the CQ planning manifest, both at 0.2.0-draft. It covers foundational categories, role and relation occurrences, atomic and compound content, qualified propositions, assertions, scientific roles, provenance, applicability, epistemic assessment, predicate registry, temporal comparison and validation. Later profile L covers broader scientific relations, executable mathematics, causal identification, financial domains, bridge semantics, extraction and Neo4j interoperability as classified in ORS. No universal domain coverage is implied.

| Scope | Requirements | Questions |
|---|---:|---:|
| F | 47 | 46 |
| F+L | — | 13 |
| L | 22 | 24 |
| Total | 69 | 83 |

The per-ID classification is recorded in `competency_manifest.json`. Mixed questions require separate foundational and later tests; deferring the later part cannot defer foundational obligations. Before normative implementation the maintainer MUST approve the scope manifest and record a rationale and intended capability for each later requirement. The existing manifest is planning-only; null fixture and evidence fields do not establish execution readiness. Before release all in-scope MUST requirements require passing evidence, SHOULD departures require rationale, and all applicable mandatory gates must pass. No open P0 decision in the selected slice is permitted. No arbitrary class-count or performance targets. Publish deferred capabilities and known limitations. AUD-08 is addressed at planning level, pending approval and executable evidence.

### 9.1 Gate register

| Gate | Rule links | Required evidence |
|---|---|---|
| G1 RDF syntax/structure | ENG-19 | Parser, import and ownership checks |
| G2 OWL profile | ENG-20 | Profile report on import closure |
| G3 Logical consistency | ENG-20 | Consistency and satisfiability reports |
| G4 SHACL | ENG-21 | Positive/negative conformance, target coverage |
| G5 Competency tests | ENG-22 | Scope-resolved manifest and expected bindings |
| G6 Entailment/non-entailment | ENG-05, ENG-10, ENG-22 | Reasoner reports and projection safeguards |
| G7 Mathematics/temporal | ENG-23 | F temporal tests; mathematical computation only when claimed in L |
| G8 Interoperability | ENG-04, ENG-23 | RDF contextual recovery in F; Neo4j only when claimed in L |
| G9 Reproducibility | ENG-13, ENG-24 | Pinned artefacts, tools, offline build and reports |
| G10 Documentation/licensing/versioning | ENG-06–09, ENG-14–18 | Namespace control, licences, ADRs, release manifest and changelog |

## 10. Traceability to existing specifications

| Governance requirement | Engineering rules | Existing CQs |
|---|---|---|
| QA-01 | ENG-01, ENG-20 | CQ-64 |
| QA-02 | ENG-10, ENG-20 | CQ-65, CQ-66 |
| QA-03 | ENG-11, ENG-21 | CQ-67 |
| QA-04 | ENG-15, ENG-22 | CQ-68 |
| QA-05 | ENG-06, ENG-09 | CQ-23 |
| QA-06 | ENG-07, ENG-17, ENG-18 | CQ-62, CQ-69 |
| QA-07 | ENG-13, ENG-14 | CQ-63 |
| QA-08 | ENG-19–ENG-24 | CQ-52, CQ-69 |
| QA-09 | ENG-22, ENG-24 | CQ-68 |
| QA-10 | ENG-11, ENG-21 | CQ-67, CQ-79 |
| QA-11 | ENG-20–ENG-24 | CQ-68, CQ-72, CQ-80 |
| MOD-01–MOD-06 | ENG-02–ENG-04, ENG-13, ENG-15–ENG-18 | CQ-17, CQ-20, CQ-60–CQ-63; other mapped CQs remain applicable |
| RDF-01–RDF-04 | ENG-01, ENG-04, ENG-05, ENG-19–ENG-23 | CQ-48, CQ-51–CQ-53, CQ-67, CQ-74, CQ-83 |

This table supplements, rather than replaces, the full requirement-to-CQ matrix. Coverage of the eleven QA requirements is a document-level mapping only; none is certified implemented by this specification.

## 11. Decisions and implementation handoff

Pending approvals: permanent namespace and its controller; initial release-scope manifest; exact module partition; selected external imports and licences; final OWL profile and toolchain; predicate designator mapping and assertion acceptance policy; expression grammar and mathematical exchange; temporal and availability policies. Record these through ADRs and resolve before the relevant release gate. Keep the previous specifications in draft status until reviewed together. The F grammar, registry, no-projection policy and temporal comparison contract are now specified in CKR 0.2.0-draft but remain subject to approval. Resolve contradictions through the consolidated remediation review, not silent precedence changes.

Phase 1.1 should start with a minimal executable vertical slice: establish the repository skeleton and test environment, draft the entity/content/assertion foundations and necessary context modules, encode the synthetic contextual fixtures, create the corresponding shapes and query expectations, and run parsing, profile, reasoning and validation checks. Expand incrementally only after that slice passes. Phase 1.2 then consolidates regression and cross-module validation; Phase 1.3 prepares the first release if the gates are satisfied.

No ontology code, CI workflow, namespace registration, external dependency import or GitHub publication is performed by this document. All engineering rules are proposed pending maintainer review.

## 12. Remediation record

All ENG-01–ENG-24 identifiers are preserved. New paragraphs refine existing rules rather than introduce a parallel rule numbering scheme.

| Audit finding | Governance disposition | Outstanding evidence |
|---|---|---|
| AUD-01–07 | §§2,4,6,8 align with revised OC/CKR; no projection in F | Approval, executable fixtures and reasoner results |
| AUD-08 | §9 scope classification and mixed-test policy | Scope approval and executable manifest |
| AUD-09–10 | §§4,8 full recovery and shape target coverage | Positive/negative conformance and recovery tests |
| AUD-11–14 | §§4,8 profile boundary and assessment policies | F provenance tests; L mathematical and comparison tests |
| AUD-15–17 | §§3,5 pinned reuse and namespace policies | Import comparison, licence clearance, namespace control and offline build |
| AUD-18 | §8.1 executable evidence contract | Harness, fixtures and reports |
| AUD-19 | §7.1 bounded regression contract | Baseline/candidate comparison |
| AUD-20–22 | §9 later profile boundary | Domain and adapter-specific acceptance decisions |

This revision is informed by lightweight governance guidance: decision rights, review thresholds and proportionate oversight. It does not certify compliance with any external governance standard. The original draft remains unchanged. Consolidated cross-document remediation review is the next step.
