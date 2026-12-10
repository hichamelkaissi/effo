# EFFO architecture reconciliation: domain boundaries and epistemic non-promotion

**Status:** Architecture review and executable structural controls; not a release approval.  
**Baseline examined:** `cc8ebad1ef14d25136e54c67617993f7b670ee38` (10 December 2026).  
**Scope:** Current 55 OWL ontology documents, 55 SHACL constraints documents, 12 profiles, repository import/validation contracts and the accounting Phase 9 integration design.

## Purpose and evidence boundaries

EFFO distinguishes a source's existence and authentication, the claim attributed to it, the structural or computational coherence of that claim, an institution's reliance on it, and the independently contestable economic situation represented. Neither verified provenance, regulatory authority, reconciliation, correct tagging, OWL consistency nor SHACL conformance implies the truth or prudence of an underlying financial position. Claims from government, firms, ratings agencies or other institutions remain attributed claims even if their formal record is authentic.

This reconciliation supplements, but does not supersede, the earlier architecture decision record, roadmap locks and the ten-candidate architecture rationalisation registry. It is an internal engineering review of the implementation and its modularity. It is neither a domain-expert audit of the ontology's economic completeness nor empirical validation of claims. The new architectural tests establish bounded structural properties, not the correctness of a model or the truth of institutional assertions. Existing OWL/HermiT, SHACL, historical regression and unified-evidence gates remain authoritative for their respective acceptance boundaries.

## Evidence-based findings

### ARCH-01 — Accounting development closure is not an accounting distribution profile

**Priority: high.** The substantive accounting modules form an import chain from `accounting-digital-interoperability` through the preceding seven accounting modules to `economic-financial-core`. Their dependency closure is conceptually accounting plus common core and foundations. It does not need the macroeconomic, microeconomic or game-theoretic specialist modules.

In contrast, `ontology/profiles/effo-accounting-phase9-closure.ttl` imports the historical Phase 8 profile. Earlier profiles inherit `effo-current-domain-closure`, which also brings in the Diamond growth and broader specialist reasoning chains. This is legitimate for the existing *whole-system regression/compatibility check*, but misleading as a standalone accounting distribution.

**Resolution:** Preserve historical Phase 2–9 artefacts and their locked hashes. Treat Phase 9 as a historical integration/test profile, not a minimal consumer import. Add a separately versioned `effo-accounting` distribution profile in a distinct, explicitly accepted change set, importing the latest substantive accounting module directly. That addition must update the specialised closure, OWL pass contract, profile locks and affected tests together. No historical module is repurposed or rewritten here.

**Executable evidence:** The architecture audit resolves OWL imports locally and checks that the substantive accounting closure is independent of unrelated specialist disciplines, and that the historical Phase 9 validation closure is strictly broader.

### ARCH-02 — Epistemic Guardian has a wide upstream dependency

**Priority: high for future modular consumption, not an immediate inconsistency.** `ontology/extensions/epistemology/epistemic-guardian.ttl` imports `effo-full-specialised-reasoning`; downstream Solow, Ramsey and other macroeconomic modules depend on it. This makes the Guardian unsuitable for lightweight reuse without a large import closure, despite its cross-cutting epistemic purpose.

**Resolution:** Investigate a narrower Guardian prerequisite profile as a versioned future migration. Do not silently change its imports: current historical locks and entailed class relationships must remain testable. The Guardian's inferential warrants, source authentication, institutional authority and reliance records must retain distinct semantics; a supported warrant is not objective truth.

### ARCH-03 — Semantic bridges are different from import-only profiles

**Priority: medium.** `effo-cross-domain-integration.ttl` contains explicit `rdfs:subClassOf` and `rdfs:subPropertyOf` alignments. Most other profiles are import-only. The bridge introduces entailments and must not be treated as a neutral packaging file. The separate opt-in `mappings/optional-model-vocabulary-alignment.ttl` likewise adds reviewed, weaker RDFS alignments and sits outside the locked ontology import closure.

**Resolution:** Keep the historical bridge intact, while recording semantic bridge policies separately from import-only distribution profiles. New cross-domain alignment axioms require a rationale, positive and non-entailment tests, and reasoning over their intended closure. Do not introduce `owl:equivalentClass` or `owl:sameAs` merely because two institutions use similar terms.

### ARCH-04 — Path and ontology IRI cannot be conflated

**Priority: medium.** `ontology/profiles/effo-integrated-epistemic.ttl` lives under `profiles/` but declares an ontology IRI under `https://w3id.org/effo/ontology/domains/`. File paths are repository organisation; ontology IRIs are semantic/versioned identifiers. Heuristic URL rewriting or inferring an import from a filename would be unsound.

**Resolution:** Resolve imports from explicit `owl:Ontology` and `owl:imports` triples, never from directory names. Preserve the current ontology IRI while historical locks depend on it. Any future canonical alias requires an explicit compatibility plan and checked migration.

### ARCH-05 — Granularity needs competency-led control

**Priority: medium.** Accounting includes distinct records for ledgers, postings, statements, reconciliations, assessment identities, advanced assessments and versioned taxonomy mapping; other domains contain similarly granular model and evidence records. This granularity is warranted only when the record has independently relevant identity, scope, provenance, lifecycle, reporting convention or competency-test behaviour. A named record should not be introduced merely to mirror the wording of a standard, source heading or model equation.

**Resolution:** Before adding a new class, require its ownership, necessary identity distinction, applicable context, source basis, associated constraints and a competency question. Prefer reuse of common core records when these requirements do not establish a substantive distinction. Flag candidate duplicates for human review; do not mechanically equate or delete published IRIs. The existing `registry/governance/architecture-rationalisation-decisions-v1.json` already preserves the decisions for ten reviewed candidates; this reconciliation retains those dispositions and does not silently expand them to every vocabulary term.

### ARCH-06 — Keep validation distinct from assertion production

**Priority: high; preventive control.** The current 55 SHACL files contain no `sh:rule`, `sh:TripleRule`, `sh:SPARQLRule` or `sh:construct` triple-materialisation declarations. This is consistent with SHACL as a validator rather than a truth-projection mechanism. It does not prove that all possible downstream consumers will avoid promoting attributed financial claims.

**Resolution:** Gate any SHACL triple-materialisation rule behind a separately reviewed profile and explicit non-entailment tests. Preserve the separation of source-authentication result, attributed proposition, measurement/reconciliation outcome, warrant/disposition, and external economic outcome. Models of low-quality lending, ratings and system-wide fragility must be able to hold superficially consistent but substantively unreliable institutional reports without automatic endorsement.

## Executable reconciliation contract

`scripts/audit_architecture.py` and `tests/test_architecture_reconciliation.py` add the following safeguards without altering existing OWL axioms or SHACL shapes:

- Every ontology has one explicit IRI and version; imports resolve only to locally declared ontology IRIs, with cycles rejected.
- Foundation and core modules cannot import specialist modules. Accounting domain modules cannot directly import unrelated specialist domains.
- The substantive accounting import closure contains only accounting, core and foundation modules, and accounting axioms may not reference a class or property exclusively declared outside that closure; the historical Phase 9 closure remains distinct and broader.
- Import-only profiles cannot acquire unnoticed domain axioms. The existing cross-domain integration bridge is an explicit exception.
- No ontology module or optional mapping can introduce `owl:sameAs` or OWL exact-equivalence assertions silently. A future reviewed alignment must update the explicit governance contract and tests.
- SHACL cannot introduce rule-based triple materialisation into the current validation profile without an explicit, reviewed contract change.
- Duplicate ownership declarations are reported for review, not automatically merged or treated as a proven semantic error.

No check caches past passes or changes the full-suite execution inventory. The structural inventory is recalculated from source files on each test invocation. A successful CI run verifies only that these controls and the other current gates passed on that commit; it does not authorise a general economic-ontology release.

## Next acceptance decisions

1. **Stable accounting distribution:** design a new import-only, accounting-specific entry point and separately reconcile its addition with the versioned OWL import closure and evidence locks. Do not use the Phase 9 testing profile as the minimal consumer entry point.
2. **Epistemic dependency minimisation:** test whether the Guardian's public vocabulary can be expressed with fewer specialist prerequisites, without changing existing meanings or silently promoting authority to truth.
3. **Cross-domain ownership and semantic redundancy:** review candidates reported by the audit using actual definitions and counterexamples, not name similarity; formalise approved alignments only in explicit bridge modules.
4. **Release and performance:** continue full historical validation for acceptance. A separate incremental development CI may eventually reuse content-addressed evidence, but it must not impersonate fresh same-run execution or bypass unified-evidence gates.
