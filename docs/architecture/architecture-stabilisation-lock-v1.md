# EFFO architecture stabilisation: baseline v1.0.0

**Status:** architecture contract adopted for future development; subject to GitHub CI acceptance.  
**Reference implementation:** GitHub `hichamelkaissi/effo`, commit `410b07af57a71b4bb8def56db6b2f114024fdd39` (Phase 2 plus accounting foundation; all three Foundation validation jobs passed).  
**Applies to:** EFFO foundational ontology, all present and future economic and financial domains, their evidence/epistemic validation, and optional interoperability profiles.

This is an **architecture lock, not a completeness claim, theory catalogue, or prohibition on new vocabulary**. The baseline records verified compatibility of 40 existing published OWL documents (including the accounting module and current-release aggregation profile) and five reviewed, *opt-in* cross-domain RDFS alignments. New ontology modules and concepts are permitted after the admission checks below; they must never require rewriting an unrelated textbook ontology merely to be represented. The already merged accounting foundation and the **identities and ordering** of the 14 committed specialist-domain workstreams are included in the locked baseline; their progress statuses and descriptive notes can be updated without altering the architecture. Other specialised domains may be added as independent, versioned modules after this architecture package passes CI.

## Layer boundaries (normative)

1. **Foundation:** economical, general and persistent entities, relations, economic agents, resources, rights, monetary value, scientific model/specification, assumptions, propositions, contexts and evidence.
2. **Specialised domain OWL:** reusable distinctions that are *invariant across a useful class of domain cases*, with clear competency questions. A domain module imports its actual dependencies, not another domain merely because that domain is the latest import-closure head.
3. **Conditional validation profiles:** SHACL checks of universally meaningful structural consistency belong in domain constraints. Completeness of a particular textbook, accounting regime, derivatives convention or published model belongs in an **explicitly selected benchmark/standards profile**.
4. **Data and examples:** individual papers, named formulations, historical sources, equations and calibrations, real institutions, parameter values and particular observations normally belong in reference datasets or knowledge graphs using the ontology. They are not automatically new OWL classes.
5. **Interoperability:** FIBO, IFRS/XBRL, statistical vocabularies and other external standards are evaluated through independently versioned alignments. Never assert `owl:equivalentClass`, `owl:equivalentProperty` or `owl:sameAs` based on naming similarity.

## Invariants: model openness and epistemic precision

- Model identity, model specification, version and family membership are different concepts. A new model may have no known family or parent. A hybrid may have any justified number of families. All models, not only growth models, can relax, replace, strengthen, retain or introduce assumptions.
- A lineage, revision or inheritance relation **never transfers the truth of a theorem**, satisfaction of an equilibrium condition or empirical validity to the new specification without an assessment scoped to its changed assumptions.
- An equilibrium *candidate* is not a proved equilibrium *solution*; an inference warrant is not an authenticated source assertion; an agent's reliance is not its inference being correct.
- Authenticity records, publication provenance, current evidence-backed support, conflicting/withdrawn warrants and archived beliefs remain distinct. An authentic source can report a claim without establishing its causal or empirical truth. Neither reputation nor citation count is a universal truth oracle.
- In default SHACL, do not impose textbook-specific equation sets, parameter lists, household structures, production functions or model-family enumerations on new model specifications. Optional benchmark profiles may require such particulars *only when selected by the consumer*.
- A support claim must remain auditable at the proposition/inquiry-context/evidence level. Keep existing Guardian and model-evolution regression suites; future changes must not silently weaken them.

## Rationalisation closure

`registry/governance/architecture-rationalisation-decisions-v1.json` closes the ten candidates in `registry/governance/model-vocabulary-alignment.json`. Closing a decision is **not** deleting its term or asserting equivalence. The decisions are intentionally conservative:

- **Legacy, avoid new specialisations:** `SolowGrowthParameter`, `RamseyParameter`; an unfamiliar model parameter can be supplied through general `ModelSpecification` components without expanding EFFO's OWL class inventory.
- **Retain distinct semantics:** `ConsumerParameterSpecification`, `EconomicModelRevision`, `EconomicModelEquivalenceAssessment`, `MacroEquilibriumCandidate`, `GameEquilibriumCandidate`, `GuardianInferenceWarrant`. They answer different competency questions from the suggested generic concepts. Do not collapse revisions into comparisons, warrants into propositions, or candidates into solutions.
- **Already subsumed:** `MacroeconomicModelCase`, `MicroeconomicModelSpecification` are already subclasses of `ModelSpecification` and require no duplicate axioms.

The five safe mappings in the existing Phase 2 registry remain optional. The five forbidden mappings remain prohibited, especially `mmFamily rdfs:subPropertyOf memberOfFamily`: its range/domain consequences would classify a specification as the disjoint `ScientificModel` class. Future reviewers may amend an individual decision only through a new version of the architecture contract with a documented competency question, rationale, proof of consistency and regression tests.

## Compatibility and change-control policy

**Published IRIs** are public identifiers: do not rename, reuse, silently repurpose or delete them. Previously released locked Turtle files are immutable under this architecture baseline; corrections require a new versioned module or a documented major compatibility migration. Deprecations are additive: annotate in a new version or migration registry, explain the replacement and mapping limitations, and retain old identifiers for existing consumers. No claim of equivalence is implied by deprecation.

**Versioning:** baseline v1.0.0 protects the architectural contract, not each future domain feature. Adding a new domain module and its optional profiles is normally *compatible* and does not require changing this architecture lock. A change to the governed mappings/decisions, a relaxation of a protected invariant or a replacement of a baseline module requires a reviewed *new* lock version and an explicit migration plan. Never rewrite the v1 baseline lock to match a broken implementation without explaining why the contract changed.

**Before a new domain or term is admitted:** first obtain and scope the primary academic references and applicable official standards; distinguish descriptive economics, normative reporting requirements and framework-specific law. Then (a) document at least one distinct competency question; (b) search for existing EFFO and FIBO/relevant-standard semantics; (c) state whether the concept belongs in OWL, a conditional validation profile or application data; (d) describe source texts and assumptions; (e) check class/property domain, range and disjointness consequences; (f) make the new module independently importable and assign a version IRI; (g) add positive and adversarial SHACL tests, including novel variants and epistemic context where appropriate; (h) verify historical locks, strict Python/pySHACL, OWL/HermiT and unified evidence on the same commit.

**Do not freeze epistemology by hash alone:** the baseline checker verifies the existence of essential validation guards, but real behaviour is established by the original adversarial tests and the GitHub strict pipeline. An ontology can be syntactically consistent without its claims being true. It cannot demonstrate improved LLM reasoning until an independent controlled experiment is performed.

## Reproduction and scope

```bash
python -m scripts.check_architecture_baseline --check --json
python -m scripts.audit_model_vocabulary --check --json
python -m pytest -q tests/test_architecture_baseline_lock.py
```

`docs/validation/architecture-baseline-lock-v1.json` contains checksums for the 40 existing published OWL modules, the 40-module closure lock, the earlier 38-module Diamond lock, the optional alignment, the vocabulary decisions and the fourteen-domain scope identities and priorities (not mutable implementation statuses). The checker intentionally **allows additional ontology files** after the baseline, provided they have distinct ontology IRIs. It also permits existing workstream statuses and descriptions to evolve, while protecting the fourteen committed workstream identities and ordering. It rejects edits to the locked modules and governing alignment contract, accidental legacy IRI collisions, removal of protected SHACL evidence guards, and relocating textbook-only requirements into the general validators. These checks are necessary safeguards, not substitutes for formal reasoning or empirical validation.

**Acceptance:** this document is provisionally adopted as the architecture contract in the delivered ZIP. It is operationally locked only after the exact package passes the three GitHub Foundation validation jobs. Do not claim CI acceptance from local skipped `pySHACL` tests.
