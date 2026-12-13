# EFFO: repository-wide evaluation and reasoning-improvement programme

**Snapshot assessed:** `hichamelkaissi/effo`, `main`, commit `3f8df211d04512f4e850ac9a2e9fb3bab3f4f041`, 13 December 2026.

**Evaluation status:** substantial evidence-based architectural and semantic review, **not** a completed independent scientific benchmark or certified exhaustive validation of every test and SHACL constraint. A reproducible read-only baseline tool and independent benchmark contract accompany this report.

## 1. Executive judgement

The attached twelve-point proposal correctly identifies the next major development objective: move from increasing breadth to **demonstrating sound, domain-general inference under uncertainty**. I agree with all twelve directions, but recommend an adjusted order: first freeze and measure; then correct shared semantic and provenance boundaries; then evaluate genuinely new conclusions; only then introduce narrowly justified new OWL axioms or mappings. Unconditional global axioms about theories, regulations, monetary policy, contracts or scientific truth would damage generality rather than improve it.

EFFO has substantial implemented foundations. It is **not** merely a taxonomy or a collection of SPARQL joins: it has an opt-in, model-scoped conditional consequence engine (`scripts/scoped_conditional_reasoning.py`), reified assertions and evidence, explicit temporal and provenance structures, targeted OWL restrictions in financial-network modules, SHACL review policies, and independent HermiT checks. Conversely, those capabilities have **not** yet been validated by an independent, adversarial suite of post-freeze research problems. Domain-module counts are not a quality metric.

**Current release decision:** continue alpha; do not claim broad unseen-paper competence, automatic evaluation of knowledge, verified causal inference, superior coverage to FIBO, or full mathematical reasoning. The repaired MEC7 acceptance gate now passes, as do the sampled other workflow gates; this is genuine positive engineering evidence, not a substitute for independent knowledge evaluation.

## 2. Evidence and reproducibility

### Directly inspected

1. Complete GitHub repository recursive tree: **1,386 tree entries, including 1,125 file objects** (no tree truncation); **129 ontology Turtle files**, **143 constraints Turtle files**, **210 Python test files**. A tree count is not a count of reasoning assertions or executed tests.
2. **All 129 ontology Turtle source files** were retrieved and inspected for named ontology identity and principal OWL/RDFS axiom forms, grouped by repository area. This was a source-level census of vocabulary/axiom patterns, not a full OWL entailment run of every possible combination.
3. Selected foundation, core, domain, governance, reasoning, evidence, cross-domain mapping, test and CI files were read in detail, including all four ontology foundation files, all nine core ontology files, the scoped inference script, epistemic guardian/evaluation vocabulary, architecture and generality audits, selected acceptance tests, the optional alignment mapping and current README.
4. GitHub workflow run evidence at the pinned commit, including successful MEC7 HermiT import-closure and logic acceptance and successful Foundation **OWL** job. Foundation's separate Python/SHACL job remained in progress at the last check; final run-level success was **not** established.
5. The supplied 12-point proposal, the previously provided Nagel (*Knowledge: A Very Short Introduction*) and Godfrey-Smith (*Theory and Reality*) books (opened from locally available EPUB copies), and selected dated official BoE, Federal Reserve, BCBS, W3C and EDM Council/FIBO references.

### Not completed / explicitly unproven

- The complete, newly frozen EFFO repository was not available as a mounted checkout in the local container. The full independent evaluator therefore **has not yet run on all 1,125 files** in that environment. All 143 constraint files and 210 test files were **located and categorised**, not all examined semantically line-by-line. Samples and existing CI evidence were inspected.
- No independent, post-freeze paper set has yet been selected, annotated and executed. Prior synthetic unseen fixtures are useful regressions but not unbiased held-out generalisation evidence.
- No full, matched, version-controlled FIBO comparison or external XBRL mapping round-trip was performed.
- No global causal identification or theorem proving claim follows from these observations.

The accompanying offline evaluator gives a transparent route to obtaining the complete local structural inventory without mutating the ontology or presenting inventory as research validation.

## 3. Architectural census: what the ontology actually expresses

The 129 ontology sources include foundations (`entity`, `relation`, `context`, `epistemology`), nine core modules, domain ontologies across accounting, asset pricing, banking, corporate finance, derivatives, financial institutions and regulation, financial instruments/markets, financial networks, financial support, fixed income/credit, game theory, machine learning, macroeconomics, market microstructure, microeconomics, monetary economics, public economics, risk management and statistics; and multiple specialised closure/integration profiles.

The inspected source-level axiom pattern is highly consistent:

- Widespread `rdfs:subClassOf` and `rdfs:domain`/`rdfs:range` declarations, often for contextual **information records** rather than unqualified economic facts.
- Carefully selected `owl:disjointWith` assertions in core, several economics domains, asset pricing and financial networks.
- Very little general property-level inference. The inspected sources contain approximately **14 explicit `rdfs:subPropertyOf` declarations** (four in a FIR module, one in a derivatives module and nine in the optional cross-domain game-theory profile), **no `owl:inverseOf` declarations** and **no `owl:propertyChainAxiom`**. Source inspection showed **one `owl:equivalentClass`** assertion in national accounts; this scarcity is not inherently incorrect.
- A small set of genuine anonymous OWL restrictions in financial-network clearing and strategic repayment (five `owl:Restriction` occurrences across the two files); many newer modules, such as PET1–PET6 and MEC1–MEC6, deliberately add one broad specification class and typed properties per phase.
- Several integration profiles intentionally declare **zero vocabulary** and only import compatible modules.

**Interpretation:** EFFO is currently strongest as an epistemically cautious *semantic representation and composition layer*, with selected reasoning and validation mechanisms. Much domain-level inference is classification and graph navigation. This is an important architectural design choice, but more ambitious claims about substantive deduction must be tested separately. Simply adding a high count of OWL restrictions, equivalent classes or property chains would not constitute improvement.

### Notable existing strengths

**Foundations.** `ontology/foundations/context.ttl` contains a broad temporal/provenance/science model (54 source-declared OWL classes; extensive object and datatype properties), including source versions, observation/publication/recording times, revisions, evidence, scientific models, applications and results. `entity.ttl` distinguishes occurrences from information content. `epistemology.ttl` distinguishes propositions, expressions, assertions and reporting acts. These are a plausible general substrate for unfamiliar cases.

**Economic reality versus descriptions.** Core modules separate contractual rights from agreement documents, payment occurrences from plans, monetary amounts from utility, forecasts from observed outcomes, and empirical data from model claims. This is a real epistemic and modelling strength.

**Scoped inference.** `scripts/scoped_conditional_reasoning.py` performs a finite positive fixed-point deduction across explicitly nominated rules and premises that match one model and context. It returns new `ScientificResult` records rather than changing the input or asserting unconditional real-world facts. This is an existing genuine inference capability worth expanding and benchmarking.

**Mathematical/financial depth.** `scripts/validate_inference.py` performs conditional finite-probability mass validation, exact rational expectation and variance calculations, and bounded optimisation/inference structure checks. This is different from OWL reasoning; the distinction is documented and should be preserved. Financial-network modules contain richer typed numeric/model representations and selected OWL restrictions.

**Epistemic guardian.** Evidence use, source dependence, defeaters, authority scopes, review status and belief-revision accountability already have dedicated vocabulary and SHACL/SPARQL controls. Reuse before adding another global epistemology engine.

**Validation infrastructure.** The repo includes an offline import planner, architecture audit, model vocabulary audit, domain-specific OWL/SHACL competency tests, a cross-domain integration bridge, multiple CI workflows and a 'unified evidence' aggregation script that distinguishes partial coverage from release approval.

### Significant architectural risks

1. **Descriptive link saturation.** A collection of broad `InformationContent`-subclass specifications with 10–20 typed edges can connect things, but may support few new nontrivial entailments. Measure inferential gains, not link counts.
2. **RDFS domain/range are inference, not input validation.** A badly attributed edge can *classify* both endpoints rather than reject incorrect data. Check potentially dangerous uses, and put completeness/shape requirements in optional SHACL.
3. **Context collision.** A global OWL property bridge can export a relation beyond its original source/model/temporal scope. Prefer source-qualified records and explicit opt-in bridges unless the relationship is logically invariant.
4. **Monotonicity.** OWL will not automatically withdraw an old conclusion when a scientific model is amended. Snapshot-scoped derivation and explicit versioned recomputation are needed; do not represent this as magical non-monotonic OWL.
5. **Evidence independence.** Repeated descriptions of the same result or two documents using the same underlying dataset are not independent corroboration. Existing Guardian constraints should be tested against this risk on held-out documents.
6. **Ontology version versus dependency identity.** The earlier MEC6 failure demonstrated how path-shaped import guesses can break an import closure. Its targeted repair is committed and MEC7 CI is green; still require repository-wide offline inventory and change-impact review.
7. **Benchmark leakage.** Tests authored alongside classes can be excellent regressions but cannot show independent transfer performance.

## 4. Evaluation of the twelve proposals

The following labels mean **Implemented**, **Partially demonstrated**, or **Unassessed/insufficient evidence**, not an invented quantitative quality score.

### 01. Symbolic reasoning — **Agree; critical. Partially demonstrated.**

A robust core finite conditional engine exists. OWL subclass, domain/range, disjointness and some restrictions also give real logical consequences. Missing evidence is *independently verified domain-relevant* novel conclusions on unseen inputs. Build a benchmark that separates: (a) HermiT OWL entailment; (b) explicit scoped conditional deduction; (c) data retrieval via SPARQL; (d) graph validation via SHACL; (e) mathematical computation and causal inference outside OWL. The positive example must not already state the expected conclusion. Audit all proposed axioms with positive, near-miss and forbidden counterexamples before adoption.

**Acceptance:** 100% of a predeclared core soundness set, no forbidden real-world promotion, clear derivation provenance and computational reproducibility. Unseen-task performance is measured independently, not defined post hoc.

### 02. Genuine generality — **Agree; critical. Only partially demonstrated.**

EFFO already has good 'unseen' synthetic fixtures and abstract model/source infrastructure. They do not constitute independent scientific generalisation. Freeze a stable commit, obtain independently selected papers and deliberately unfamiliar interdisciplinary problems, and annotate them *before* further ontology tuning. Record percentage representable without vocabulary additions, required ad hoc workarounds, and expert-rated meaning preservation. Blind reviewers should be able to say a problem is not yet representable.

**Acceptance:** report both successful representations and explicit failures; any new vocabulary must address a repeatable semantic deficit across several unrelated cases, not one benchmark paper.

### 03. Epistemological reasoning — **Agree; critical. Partially implemented.**

Do not confuse 'hasEvidence' with 'warranted'. Existing source versions, independent assessments, Guardian defeaters, dependence and revision controls are relevant. The missing benchmark is an end-to-end trace: which conclusion was supported by which independent inputs, under which model, and why its status changes when evidence is withdrawn or a source is superseded. Avoid selecting any single philosophical definition of knowledge as an OWL theorem; Nagel makes the contested nature of justification/reliability salient, while Godfrey-Smith stresses model, observation, inference and scientific disagreement.

**Acceptance:** claim-specific dependency traces, distinction between support/refutation/irrelevance/unknown, transparent competing assessments, and versioned recomputation without automatically declaring any scientific assertion true.

### 04. Cross-domain integration — **Agree; high. Partially demonstrated.**

Profiles such as `effo-cross-domain-integration` and the MEC/PET integration modules are real evidence of composability. But many exemplary SPARQL queries require exceptionally aligned contexts and explicitly linked records. Make a *partial-composition* benchmark: join finance, statistics, games and regulatory evidence that legitimately have different source versions and possibly different models. Use typed source relationships, not forced identical-source equality. Verify both inferential soundness and semantic fidelity when adding a third discipline.

**Acceptance:** three-domain chains with documented new consequences, no spurious context transfer, and no universal property bridge merely to make one query pass.

### 05. Economic and financial depth — **Agree; high, evidence driven. Uneven.**

Some older game-theory, macroeconomic, accounting and financial-network modules have substantial specialist vocabulary and modelling checks; newer PET/MEC/FIR specifications are intentionally thin and relational. Depth must be evaluated against independent competency questions covering obligations, accounting identity, risk, money creation, welfare, contracts, game equilibria, empirical identification, and regulatory interpretation. An inability to compute a result is not necessarily an ontology defect if an external solver can receive the correctly specified model. Do not reproduce textbook chapter hierarchies.

**Acceptance:** faithful representation of problem semantics, meaningful formal inference when justified, and explicit distinction between representation and external numerical solution.

### 06. Temporal and contextual reasoning — **Agree; foundational. Vocabulary relatively strong; behaviour needs proof.**

`context.ttl` already distinguishes many of the necessary time and source relationships. Test event time versus recording time versus publication time; historical rule versions; corrections; hypothetical versus realised outcomes; changes in institutional role; and overlap between incompatible source/model contexts. Existing SHACL as-of reviews show useful beginnings, not a universal temporal theorem engine.

**Acceptance:** no leap from past or hypothetical to current factual applicability, correct comparison of two source editions and preservation of archival truth about what was previously claimed.

### 07. Mathematical and causal representation — **Agree, but do not make OWL a solver. Partially implemented.**

There is already a mathematical expression vocabulary, finite numerical validator, macro model specifications, probability support, causal identification vocabulary and economic mechanism records. The gap is formal traceability from model premises through mathematics and methodological assumptions to a claimed conclusion, alongside practical integrations with numerical/statistical tools. Represent external solver outputs as attributed, versioned computational results with input hashes; require identification assumptions for claims of causal effects.

**Acceptance:** a worked mathematical problem can be transferred to a suitable external engine, recomputed and reconnected to its source and premises without claiming that OWL performed the computation or proved causal truth.

### 08. OWL correctness — **Agree; critical. Current formal foundation is real but expressivity selective.**

The source census shows few equivalences/property chains/inverses; this is neither good nor bad in isolation. Check whether there are **safe** missing relations that make independently defined domain concepts interoperate. For each candidate axiom, give one positive entailment and at least one adversarial counterexample and verify class satisfiability under relevant partial unions. Avoid making information descriptions equivalent to events, outcomes, binding obligations or reliable evidence. Inspect domain/range-induced classifications.

**Acceptance:** stable OWL 2 DL profile, consistency and satisfiability across supported closures, zero forbidden entailments in benchmark contracts, no unscoped assertion promotion.

### 09. Interoperability — **Agree; currently largely unassessed.**

A small optional internal `mappings/optional-model-vocabulary-alignment.ttl` provides conservative local RDFS alignment, and accounting has generic versioned digital-taxonomy concepts. These do **not** establish a comprehensive FIBO alignment or a lossless XBRL mapping. Compare **matching expert tasks and real capabilities**—FIBO's financial contract precision, legal entities, securities lifecycle, identifiers, products and regulatory data; EFFO's scientific claims, models, assessments and cross-domain epistemic structures. Map compatible terms with justified scoped `subClassOf`/`subPropertyOf` or explicit mapping records; avoid `owl:sameAs` and misleading equivalence.

**Acceptance:** versioned mapping, provenance, negative correspondences, round-trip semantic checks, paired independent task results. 'EFFO beats FIBO' is not supportable before these comparisons.

### 10. Independent adversarial benchmarks — **Strongly agree; promote to early P0. Not yet independently demonstrated.**

Design holdout tests **before changing the ontology**, not after. Use independent research papers, wrong-direction obligations, non-identical model assumptions, contradictory documents, missing evidence, stale regulations, unexplained numeric equality, unfamiliar non-financial scenarios, and multi-source graphs. Report false positives and skipped/unsupported cases, not just successful joins. Separate authored-regression results from blinded evaluation. Require repeatable environment lock and version hash.

**Acceptance:** pre-registered suite, human gold annotations, no leakage from development fixtures, measured inferential accuracy, semantic fidelity, coverage, runtime and memory, meaningful confidence intervals for comparisons.

### 11. Modularity and maintainability — **Strongly agree; move import integrity to P0. Partially implemented.**

The repository already contains `scripts/inspect_ontology_modules.py`, architecture audits and selective profiles. The earlier MEC6 broken import proves that these checks need a stable repository-wide gate independent of individual module gate choice. Consolidate boilerplate validators only when they have genuinely identical semantics; retain domain-specific acceptance boundaries. Add ontology IRI uniqueness checks, deprecation/change-impact reports, term ownership and suspicious label-collision prompts. Avoid a large 'one README per phase' documentation sprawl.

**Acceptance:** no dangling internal import, no accidental IRI change, explicit dependency lock and change-impact on affected profiles; any restructuring has a regression proof.

### 12. KG and LLM interoperability — **Agree; representation groundwork exists, application proof missing.**

Keep a quarantined candidate-assertion graph separate from the ontology TBox, with source version, locator, extraction model and confidence/review metadata. Separate extraction evidence from trusted facts and preserve mutually incompatible claims. Incrementally recompute *assessments*, do not overwrite historical records. Evaluate on real financial filings, academic papers and regulatory documents against human annotators. Store source text only as legally permitted; keep ontology neutral about the LLM vendor.

**Acceptance:** provenance-preserving extraction benchmark, measured precision/recall, no unapproved promotion to legal/regulatory/economic truth and safe reprocessing after a corrected document.

## 5. Cross-cutting priority decisions

I accept all twelve but propose this precedence:

**Gate 0 — Baseline and independent design (begin immediately):** freeze commit and semantic interfaces, inventory all ontology/constraint/test files, record validated workflow artefacts, pre-register independent tasks and gold annotation protocol. Includes #8, #10 and dependency integrity of #11. No ontological vocabulary expansion.

**Gate 1 — Shared inference and epistemic architecture:** #1, #3, #4 and #6. Exercise the existing scoped conditional engine and Guardian, add only independently justified shared inference bridges, and test snapshot-based dependency/revision behaviour. Treat a SPARQL join, an OWL entailment, an assessment and a numerical calculation as different evidence types.

**Gate 2 — Domain depth and scientific-model validation:** #2, #5 and #7. Blindly selected paper problems and multi-domain cases should determine where refinements are needed, not intuition about more classes.

**Gate 3 — Interoperability and applied use:** #9 and #12. Match FIBO's expertise and actual XBRL data contracts; test production-like candidate graphs. Do not claim external superiority before the benchmarks.

**Continuous:** runtime, scalability, versioning, data provenance, regression maintenance and updated source-version records. This includes #11 throughout rather than postponing it to the end.

## 6. Permanent five-test gate, plus two applied tracks

The accompanying `effo-independent-benchmark-contract.json` defines seven benchmark families, the first five directly implementing the supplied proposal. Every result is **unassessed** until independent data and gold judgments are obtained:

1. **Unseen-paper:** pre-freeze independent authoring, post-freeze test sampling; record representation amendments and expert semantic fidelity.
2. **New inference:** positive derived conclusion not in the input, proof/dependency trace, and blocked unjustified entailments; HermiT, conditional engine and SPARQL recorded separately.
3. **Disagreement:** mutually incompatible attributed claims with separate evidence; the ontology remains coherent without endorsing either.
4. **Interdisciplinary:** three or more independently authored domain inputs plus unfamiliar-world variation, supporting incomplete graphs and multi-source contexts.
5. **Revision:** withdraw a source premise or update a model; recompute model-scoped results, retain historic statements, and document which derivations no longer hold. This is a versioned external workflow, not non-monotonic OWL truth maintenance.
6. **External round-trip:** versioned FIBO/XBRL alignment, expert negative mappings and semantic-loss check.
7. **LLM-to-KG:** candidate extraction, review and provenance quarantine with contradiction handling and measured precision/recall.

For each family record: sources, hashes, version, competency, model applicability, antecedents, expected entailments, forbidden outcomes, expected unknowns, timing and resource usage, ontology additions, manual intervention and expert judgement. Distinguish unsupported from failed. Repeated runs use a common environment and frozen datasets; a model's success rate should never be silently substituted for EFFO's reasoning competence.

## 7. Three architecture rules worth preserving verbatim

- **Ontology, not populated graph.** EFFO defines reusable conceptual contracts; application KGs, extracted records and generated examples remain separate.
- **Model inference, not unqualified scientific truth.** Derivations are scoped to adopted premises, methods, model and context. Evidence can warrant an assessment without establishing universal knowledge.
- **Generality through composition, not vagueness or premature closure.** A concept can be precise without being narrowly institutional. Formal axioms should assert only genuinely invariant relations; unknown information remains unknown.

## 8. Selected official and standards references

- W3C, *OWL 2 Web Ontology Language Document Overview (Second Edition)*: https://www.w3.org/TR/owl-overview/ — profile choice is a trade-off between expressivity and computational properties; SHACL data-graph validation is a different task from DL entailment.
- Bank of England, McLeay, Radia and Thomas, *Money creation in the modern economy*, 14 March 2014: https://www.bankofengland.co.uk/quarterly-bulletin/2014/q1/money-creation-in-the-modern-economy — real-world monetary descriptions have institutional and temporal scope.
- Federal Reserve, FOMC *Statement on Longer-Run Goals and Monetary Policy Strategy*, amended 22 August 2025 and reaffirmed January 2026: https://www.federalreserve.gov/monetarypolicy/monetary-policy-strategy-tools-and-communications-statement-on-longer-run-goals-monetary-policy-strategy-2025.htm — historically versioned policy commitments, not mathematical axioms.
- Basel Committee, *Core Principles for Effective Banking Supervision*, 25 April 2024: https://www.bis.org/publications/202404-standards-core-principles-effective-banking-supervision — supervisory standards should be qualified by authority and context.
- EDM Council, *Financial Industry Business Ontology*: https://edmcouncil.org/frameworks/industry-models/fibo/ and https://github.com/edmcouncil/fibo — financial semantic interoperability and formal governance benchmark; no blanket equivalence with EFFO.
- Jennifer Nagel, *Knowledge: A Very Short Introduction* (user-provided). Key relevant philosophical issues include the distinction between justified belief and knowledge, testimony, reliabilism and epistemic defeaters. These are **contested** issues, not an OWL axiomatisation of truth.
- Peter Godfrey-Smith, *Theory and Reality: An Introduction to the Philosophy of Science*, 2nd ed. (user-provided). Relevant distinctions include theories, models, observations, inference, underdetermination, scientific disagreement and change; no one philosophical doctrine should be imposed unconditionally.

## 9. Concrete work completed in this evaluation

- Inspected the current GitHub tree and all ontology TTL file names/axiom-form sources; reviewed representative constraints, tests, scripts and exact CI evidence.
- Verified that the repaired MEC7 GitHub HermiT gate succeeded; verified the separate Foundation OWL job succeeded while overall Foundation validation remained in progress at last check.
- Produced a small **offline, read-only, repository-wide evaluation baseline** (`scripts/evaluation_baseline.py`) that inventories ontology IRIs/imports, term ownership, axiom distributions, SHACL profiles, test functions and fixtures, and clearly labels findings as static evidence rather than scientific validation. No TBox changes.
- Added three independent passing unit tests for the baseline tool (`tests/test_evaluation_baseline.py`).
- Created a versioned seven-family independent benchmark contract with every benchmark honestly labelled **unassessed** until separately executed.

**Limits:** The evaluator was run on a local *partial staged subset* (20 ontology and 20 constraint TTL files parsed in that subset), not the full GitHub checkout. That stage is not a substitute for a complete baseline on the current repository. Uploading the optional overlay and running the command in a complete checkout is the required next evidence-producing step.

## 10. Acceptance and next deliverable

Run on the full checkout at the snapshot commit:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_evaluation_baseline.py
python -m scripts.evaluation_baseline --root . --output validation-results/effo-evaluation-baseline.json --strict
```

Review the complete JSON, share the resulting inventory and full Foundation validation outcome, and freeze benchmark inputs prior to any conceptual repair. **Do not treat the `--strict` inventory's success as a scientific reasoner success.**

Only after the baseline and benchmark protocol are established should we proceed with targeted foundational OWL axiom or inference engine changes. Each change must have an independent positive consequence, an adversarial forbidden consequence, a domain-general reuse case and a verification path.
