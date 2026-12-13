# EFFO IEF1–IEF6: comprehensive engineering and scientific-readiness audit

**Date:** 13 December 2026  
**Live repository baseline:** `hichamelkaissi/effo`, main commit `7848a86ed01231e562ebe2fb159b7176cd1c2129` (2026-12-13 23:22:07 UTC).  
**Scope:** Six international economics/finance ontology modules, six SHACL review files, the six authored fixtures, tests, competency scripts, repository-level dependencies, and selected GitHub Actions jobs and failure logs. This is not a full content-level audit of all 1,227 files in the public repository.

## 1. Executive judgement

IEF1–IEF6 is a conceptually disciplined and reusable suite of **ontology modules**, not a populated knowledge graph. Its classes represent descriptions, models, assessment candidates and epistemically qualified relations rather than asserting actual economic events. The principal weaknesses are: (i) a confirmed SHACL severity bug across all six review files, (ii) absence of an IEF1–IEF6 import entry point including the IEF2 production branch, (iii) incomplete full-OWL and full-repository acceptance, and (iv) no independently adjudicated demonstration of unseen-paper symbolic generalisation.

**Recommendation:** Apply the narrowly targeted engineering repair below, check GitHub CI and offline imports, then perform a genuinely independent benchmark; do **not** expand economic classes merely for completeness.

## 2. Verified inventory and local test evidence

The six IEF ontology files each parsed as Turtle and together contain **880 triples, 48 declared classes, 119 object properties, 15 datatype properties, and 182 distinct, non-redeclared vocabulary terms**. The imported integration profile in this repair adds six triples, no new terms. No `owl:sameAs`, `owl:equivalentClass`, `owl:equivalentProperty`, `owl:propertyChainAxiom`, `owl:inverseOf` or OWL named individual was found within the six IEF TBoxes; this is a syntactic check and not proof of overall OWL 2 DL coherence.

The public repository tree contained **135 ontology Turtle files, 149 constraint Turtle files and 226 `tests/test_*.py` files** at the inspected commit. Tests are file counts, not test-case counts. All **115 original IEF1–IEF6 authored Python tests passed** in a locally reconstructed subset of the repository. After implementing this overlay, **122/122 passed** (seven new tests). The local subset included the G5 matcher needed by the IEF1/IEF2 tests. Local pySHACL and a full imported HermiT reasoner were not available; GitHub CI must confirm those checks.

### Per-stage vocabulary review

| Stage | New classes | Object properties | Datatype properties | Important semantic boundary |
|---|---:|---:|---:|---|
| IEF1 | 9 | 21 | 0 | A cross-area description is not a proven transaction or an established residence classification. |
| IEF2 | 7 | 18 | 0 | Directed production dependencies and sourcing records do not imply comparative-advantage theorems or a realised supply disruption. |
| IEF3 | 7 | 19 | 7 | External stocks, flows, revaluations and other adjustments are distinct; a balanced arithmetic record is not source-data validation. |
| IEF4 | 7 | 12 | 8 | Spot, forward, expectation, CIP, UIP, PPP and hypothetical conversion cycles remain separate and conditional. |
| IEF5 | 10 | 24 | 0 | Scoped paths are generic network patterns, not legal liabilities, contagion or completed fund transfers. |
| IEF6 | 8 | 25 | 0 | Crisis, disturbance, intervention and policy-effect assessment remain hypotheses and descriptions, not actual events. |
| **Total** | **48** | **119** | **15** | **No universal causal or parity laws asserted by the new modules.** |

## 3. Confirmed issues and gaps

### P0 — SHACL review-severity failure across every IEF module

All six files in `constraints/domains/international-economics-finance/` declare parent `sh:NodeShape` severity `sh:Warning`, but **none of their 41 nested `sh:property` shapes declares severity**. SHACL property shapes do not inherit the parent's severity and default to `sh:Violation`. Consequently, the code advertises an advisory quality check but may produce violations. In the live IEF1 workflow, run [49178237423](https://github.com/hichamelkaissi/effo/actions/runs/49178237423), the tests and import inspection passed, while the pySHACL warning-severity assertion failed. That is an observed CI failure, not speculation.

**Targeted fix:** The overlay adds `sh:severity sh:Warning` to **each of the 41 nested property shapes** and leaves all validation paths, minimum counts, maximum counts, messages and data types unchanged. This repairs what the existing design *already intended*: warnings about application-level completeness, not closed-world OWL constraints.

### P1 — No complete IEF1–IEF6 imported ontology profile

The existing IEF6 import chain is `IEF6 → IEF5 → IEF4 → IEF3 → IEF1 → EFFO context`; **IEF2 is a sibling of IEF1, not on that chain**. This means selecting IEF6 does not itself select the trade-production semantics of IEF2, despite IEF6 being described as interdisciplinary integration.

**Targeted fix:** Add a standalone, optional `international-economics-finance-integration-profile.ttl` importing IEF6 *and* IEF2. The profile adds **zero new domain classes, predicates, instances or causal axioms** and does not alter individual modules. The new cross-module runner validates that all six modules are present and free of duplicate declarations.

### P1 — The scientific-generalisation evidence is still absent

All 115 original tests and seven new tests use authored fixture problems and local RDF/RDFS or small bounded structural pattern matching. These verify engineering behaviour but **do not demonstrate** independent extraction from a new paper, scientifically justified new conclusions, correct rejection of ungrounded mechanisms, or quantitative performance outside prepared test families. Cross-domain examples use known two-link graph structures. They support a limited structural-transfer claim, not universal general intelligence.

**Needed:** Independent, blinded paper selection and gold annotation, frozen ontology/code/manifest, proof-witness checks, assumption tracking, epistemic defeaters, temporal isolation, negative controls, false-fact-promotion metrics, abstention quality and provenance-carrying KG export. Use G8–G10's frozen challenge protocols without silently adapting the ontology or scoring rules to observed answers.

### P1 — Full imported OWL 2 DL coherence remains unchecked here

The stage-local RDF/RDFS closure scripts are not complete OWL 2 DL reasoners and test only selected consequences. Combined IEF1–IEF6 tests reduce the cross-stage blind spot but cannot rule out unexpected entailments under all external imports. The accompanying GitHub workflow validates *offline import discovery* and real pySHACL. It does **not** perform independent HermiT reasoning over the complete IEF integration-profile closure. This remains an explicit gate to add or execute with the repository's Java validation facility.

### P2 — Formal network candidate versus causal reasoning

IEF5's `two_step_candidates` and IEF6's `evaluate` preserve scoped witnesses, but a path is not a transmission hypothesis, and a hypothesis is not a warranted empirical result. Neither of these specific diagnostics automatically performs G3/G9 epistemic adjudication, G5 adopted-warrant review, probabilistic contagion analysis, or G7 missing-assumption evaluation. Reuse existing EFFO engines when an application requires those capabilities rather than adding unrestricted `owl:propertyChainAxiom` or `owl:equivalentClass` claims. The pairwise link scan is also unbounded in candidate count and not performance-certified for large real KGs.

### P2 — Numeric declarations are conditional, not externally validated

IEF3's stock-flow comparison assumes a declared common unit and convention; IEF4's exchange/parity arithmetic assumes the supplied rate direction, horizon, context and comparison convention. Satisfying a formula does not independently authenticate time alignment, measurement quality, executable prices or absent transaction costs. Preserve explicit unknowns, source/version context and methodological uncertainty; never promote arithmetic residuals directly to empirical knowledge or arbitrage conclusions.

### P2 — Historical G2 benchmark failing after legitimate ontology growth

A separate live Actions failure, G2 run [49178237315](https://github.com/hichamelkaissi/effo/actions/runs/49178237315), comes from the workflow checking whether *all current `ontology/` files* match a historical frozen G1 commit. Subsequent legitimate ontology additions break that equality. **Do not "fix" this by changing the frozen baseline or gold labels.** Run the original G2 benchmark against its original historical revision in an isolated checkout and introduce separately versioned contemporary challenges for the current ontology. This is independent of the IEF repairs and is deliberately **not modified** in this overlay.

### P2 — Wider interoperability and knowledge-graph readiness

IEF enables qualified RDF/KG construction but does not yet guarantee external crosswalks (e.g., BPM, SNA, FIBO, XBRL), entity identity resolution or automated, reliable extraction from new papers. Such mappings must be source- and framework-specific and independently reviewed. Avoid wholesale term cloning or globally asserting equivalence between different accounting or economic definitions.

## 4. Scope of the targeted ZIP overlay

- **Six corrected existing SHACL review files** (all 41 property shapes now explicitly `sh:Warning`); no changes to the IEF1–IEF6 ontology TBoxes.
- **One new OWL integration profile** importing all six stages through two dependencies.
- **One new `scripts/ief_comprehensive_acceptance.py`**, read-only, checking imports, duplicate terms, cautious axioms, combined RDFS typing, all warning declarations, candidate paths, and input preservation.
- **Seven new regression tests**, including cross-module type checks, warning severity, forbidden world-fact promotion and invalid import rejection.
- **One comprehensive GitHub Actions workflow** for all IEF tests, full-repository offline import discovery and actual pySHACL checks, producing evidence artifacts.
- **This audit report**. No README changes, populated KG, domain-specific causal theory, or automatic repo write.

## 5. How to verify

```bash
python -m pytest -q tests/test_ief*.py --strict-markers -o xfail_strict=true
python -m scripts.ief_comprehensive_acceptance --root . --strict --output validation-results/ief-integrated-acceptance.json
python -m scripts.inspect_ontology_modules --repo . --select https://w3id.org/effo/ontology/domains/international-economics-finance/international-economics-finance-integration-profile
```

After uploading the overlay, verify the **IEF1** and new **IEF1–IEF6 comprehensive** Actions runs on the same commit. A green local 122-test suite is necessary but not enough to claim repo-wide HermiT or scientific acceptance. The G2 historical failure must be addressed separately without destroying the baseline lock.

## 6. Necessary independent scientific acceptance protocol

Prepare genuinely unseen research challenges in: (a) trade, external positions, FX and multinational finance; (b) interdisciplinary finance/economics, such as currency mismatch + network contagion + sovereign policy; and (c) non-financial scientific systems requiring the same structural abstractions. Use multiple independent domain reviewers; freeze gold interpretations before examining predictions; distinguish a valid formal consequence from a scientifically warranted proposition. Report new deductions, missed deductions, unsupported conclusions, missing-premise proposals, defeaters, context leakage, abstention and graph/provenance quality, with denominator, uncertainty and failure examples. No single sample or score warrants an absolute universal-competence claim.

This follows the philosophical guidance of Nagel's *Knowledge: A Very Short Introduction*—justification, testimony and reliable methods are not interchangeable—and Godfrey-Smith's *Theory and Reality*—models, assumptions, evidence, criticism and scientific change must be distinguished. EFFO is an ontology supporting symbolic inference and knowledge-graph construction, **not** a populated KG or independent oracle of economic truth.

## Verdict

**Structurally promising; local regression strong; current CI and integrated-import defects confirmed; complete scientific and independent OWL acceptance not yet achieved.** Implement the surgical repairs, confirm the new CI run, then concentrate on blinded generalisation, epistemic review and real cross-domain graph interoperability, rather than adding more narrow vocabulary.
