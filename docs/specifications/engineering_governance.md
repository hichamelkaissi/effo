# EFFO — Engineering and Governance Specification

**Identifier:** EFFO-EGS-001  
**Version:** 0.1.0-draft  
**Status:** Proposed for review  
**Phase:** 0.6  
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
| ENG-05 | Assertions, atomic content, contexts and predicate designators MUST follow the contextual representation specification. Unconditional projection MUST NOT occur merely because an assertion is stored. | Positive and negative entailment tests. |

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
  scripts/
  .github/workflows/
  README.md
  LICENSE
  CONTRIBUTING.md
  CHANGELOG.md
```

Only existing specification documents are assumed to exist. Other paths are planned. The root ontology is an import entry point; release distributions may additionally contain a documented merged export. Module import edges point from dependent to dependency. Foundations may depend on explicitly approved external artefacts or lower foundational modules; core depends on foundations; domains depend on core/foundations; bridges depend on the modules they connect. Mapping modules are opt-in unless explicitly approved. No cyclic internal imports are permitted in the initial engineering profile. Cross-domain references that induce dependencies must be declared. Test fixtures and SHACL graphs remain separate from the normative OWL ontology.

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

Predicate designators are controlled individuals linked to their intended predicate IRIs via a documented registry. They are not executable properties simply because a mapping exists. Any projection to asserted RDF triples requires explicit acceptance, scope and polarity checks; preserve original assertion records. Mathematical payload formats and external computation remain subject to the decisions in the preceding specifications.

## 5. Dependency and licensing policy

ENG-13: External imports MUST be pinned, reviewed and reproducible. ENG-14: Original EFFO content MUST be separated from third-party content whose licence or redistribution obligations differ. Maintain an import manifest with the source URL, ontology IRI, version IRI or release tag, checksum, transitive imports, licence, attribution, selected terms, reuse mode, reviewer and compatibility report. Reuse modes are direct vocabulary reuse, approved import, mapping, adaptation, or interoperability only. Never automatically import an entire vocabulary merely because its namespace is used.

Candidate standards and their intended roles remain as stated in the standards assessment. Build and test against pinned local copies or an explicit resolver; CI must not silently fetch mutable upstream content. Preserve licence notices. Verify redistribution rights for examples, imported axioms, datasets and documentation independently. MIT does not relicense third-party artefacts. Use synthetic fixtures by default; do not commit proprietary corpus text, confidential financial data, credentials or personal information. Record rejected dependencies and the reason for rejection.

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

## 7. Versioning, deprecation and release integrity

ENG-17: Releases MUST be immutable, identifiable and accompanied by a semantic change log. ENG-18: Breaking changes MUST have migration guidance and regression evidence.

Adopt a proposed SemVer-inspired policy: MAJOR for incompatible public semantic changes, MINOR for compatible extensions, PATCH for corrections that preserve the documented contract. Pre-1.0 releases may introduce incompatible changes, but must flag them explicitly. Class additions can change entailments through axioms; compatibility must be evaluated semantically, not inferred from file diffs or version labels. Use prerelease tags for drafts and release candidates. Do not reuse a release tag or overwrite published release artefacts.

Deprecate obsolete terms with `owl:deprecated true` where appropriate, a human-readable reason, a replacement link if one exists, and migration instructions. Never declare equivalence solely because a replacement exists. Keep historical IRIs resolvable and retain a record of their original meaning. Distinguish ontology release dates from economic validity dates, model versions and publication dates.

Each public ontology release should contain canonical Turtle modules, root import entry point, shapes, version and dependency manifests, documentation, licence notices, changelog, competency-test report, known limitations and checksums. A machine-readable manifest records the commit and tool versions. GitHub tags are proposed release anchors; permanent resolution must be checked independently.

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

## 9. First foundational release scope and acceptance

The proposed v0.1.0 scope is a minimal foundation rather than comprehensive economics and finance coverage: identity/category primitives, temporal context, scientific content and model specification, assertion and provenance, applicability and epistemic distinctions, and the contextual representation. Small synthetic examples in lending, model assumptions and historical observations exercise the foundation without implying complete domain coverage. Mathematical interchange, broad financial domains and Neo4j projection may be deferred through explicit scope decisions; no blanket waiver of existing requirements is created.

Before implementation, approve a release-scope manifest with every requirement and CQ classified as in scope, deferred with rationale, or not applicable to the release with rationale. Every in-scope MUST needs an executable test or documented review criterion. Before release, all applicable mandatory gates must pass, open semantic blockers must be resolved, and limitations must be published. Do not set arbitrary class-count or performance targets. Track results as passed, failed, blocked, deferred or not run. Only executed passing checks count as passes.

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
| MOD-01–MOD-06 | ENG-02–ENG-04, ENG-13, ENG-15–ENG-18 | CQ-17, CQ-20, CQ-60–CQ-63; other mapped CQs remain applicable |
| RDF-01–RDF-03 | ENG-01, ENG-04, ENG-05, ENG-19–ENG-23 | CQ-48, CQ-51–CQ-53, CQ-67 |

This table supplements, rather than replaces, the full requirement-to-CQ matrix. Coverage of the eight QA requirements is a document-level mapping only; none is certified implemented by this specification.

## 11. Decisions and implementation handoff

Pending approvals: permanent namespace and its controller; initial release-scope manifest; exact module partition; selected external imports and licences; final OWL profile and toolchain; predicate designator mapping and assertion acceptance policy; expression grammar and mathematical exchange; temporal and availability policies. Record these through ADRs and resolve before the relevant release gate. Keep the previous specifications in draft status until reviewed together.

Phase 1.1 should start with a minimal executable vertical slice: establish the repository skeleton and test environment, draft the entity/content/assertion foundations and necessary context modules, encode the synthetic contextual fixtures, create the corresponding shapes and query expectations, and run parsing, profile, reasoning and validation checks. Expand incrementally only after that slice passes. Phase 1.2 then consolidates regression and cross-module validation; Phase 1.3 prepares the first release if the gates are satisfied.

No ontology code, CI workflow, namespace registration, external dependency import or GitHub publication is performed by this document. All engineering rules are proposed pending maintainer review.
