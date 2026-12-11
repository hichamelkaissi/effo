# EFFO E1 — Statistical foundations and vocabulary reuse

**Status:** development design and source audit, not a release or a new OWL module.  
**Reviewed repository:** `hichamelkaissi/effo`, commit `b216f3b66877da9badecf5d0549aa14880897853`.  
**Scope:** domain-neutral statistical semantics for symbolic reasoning, with econometrics as an application. This is an ontology, not a populated knowledge graph, a catalogue of estimators, a statistical software package or a truth engine.

## 1. Design decision

Reuse the existing foundation and independently selectable epistemic evaluation extension. A future statistical module should depend only on the necessary domain-neutral foundations, not on accounting, microeconomics, financial networks, or any particular economic theory. This is a proposed refinement of the earlier DOM-05 dependency plan, not a rewrite of the historical architecture document. Applications may combine statistical and economic modules explicitly. Do not make the integrated epistemic/microeconomic profile a compulsory prerequisite.

The current E1 patch introduces no OWL classes, properties, axioms, import roots, controlled individuals or SHACL constraints. It does not change the historical Alpha 11 ontology bytes, prior acceptance records, README or namespace configuration. The broader aim is extensibility across disciplines, not a claim that all tasks can already be expressed or solved.

## 2. Existing vocabulary audit

The following is a targeted review of the named source files at the reviewed commit, not an exhaustive repository-wide absence/duplication proof. A future addition must first search the full live ontology inventory and check whether the intended meaning is already represented.

| Conceptual need | Existing canonical vocabulary | E1 disposition / residual |
|---|---|---|
| Mathematical objects and scoped notation | `MathematicalObject`, `MathematicalSymbol`, `symbolScope`, `MathematicalExpressionRecord` | Reuse. A symbol is not a measured characteristic or its value; equal glyphs do not establish identity. |
| Probability | `ProbabilitySpace`, `RandomVariable`, `randomSpace`, `FiniteProbabilitySpace`, `FiniteRandomVariable`, `ProbabilityAtom`, `OutcomeValue` | Reuse. Finite explicit masses and real-valued finite variables are special cases, not a universal probability representation. General distribution/measure and stochastic-process descriptions need a targeted review in E3. |
| Data | `StatisticalDataset`, `InformationContent`, `InformationArtefact`, `SourceVersion`, `TemporalContext`, `QuantityValue` | Reuse. Dataset content is not the population, sampling frame, file format or a world-level observation. Explicit population, sample, observation-unit, variable/measurement and lineage semantics need E2 review. |
| Scientific models and assumptions | `ScientificModel`, `ModelFamily`, `ModelSpecification`, `specificationComponent`, `ScientificRoleAssignment`, `roleContent`, `roleContext` | Reuse. Do not create a new model hierarchy for every regression family. Assess whether a general statistical-model distinction enables a real competency before adding it. |
| Inference and estimation | `StatisticalInference`, `inferenceDataset`, `inferenceTarget`, `inferenceMethod`, `StatisticalEstimate`, `estimateProcedure`, `estimateQuantity` | Reuse. Current inference target is a `MathematicalSymbol`; current bounded validator recognises point estimation, interval estimation and hypothesis testing, and its estimate check handles point estimates only. The procedure specification is not a run, and an estimate is not the estimand. E3/E4 must address these distinctions without changing old profile semantics. |
| Method, result and application | `AssessmentMethod`, `ScientificInvestigation`, `ModelApplication`, `ScientificResult`, `resultContent`, `resultSpecification`, `DerivationActivity` | Reuse where meanings match. Do not force every estimation algorithm into an evidence-assessment method if its intended role differs. Review versioned procedure identity and execution/result links. |
| Uncertainty and evidence | `UncertaintyDescription`, `uncertaintyTarget`, `uncertaintyKind`, `uncertaintyMethod`, `EvidenceAssessment`, `assessmentKind`, `assessmentScale`, `assessmentValue`, `assessmentConclusion` | Reuse. Distinguish sampling uncertainty, model uncertainty, source reliability and extraction confidence. Confidence intervals, credible intervals and p-values have different interpretations; no conversion to a universal confidence score. |
| Causal reasoning | `CausalGraph`, `CausalEdge`, `CausalQuery`, `InterventionAssignment`, `queryObservation`, `queryIntervention` | Reuse. The graph is a declared model, not an established causal structure. Identification conditions, estimands and supporting evidence need review in E5. Do not impose DAGs universally: the existing graph profiles include feedback. |
| Epistemic evaluation | `EpistemicEvaluationContext`, `EvidenceBearingAssessment`, `MethodReliabilityAssessment`, `EvidenceDependenceRecord`, `DefeaterAssessment` | Reuse the existing independent extension. Do not create statistical versions of these classes. |
| Economic measurements and forecasts | `EconomicMeasurementRecord`, `MeasurementBasis`, `EconomicForecastRecord`, `RealisedOutcomeRecord` | Reuse when an application selects the economic core. Do not require economic or monetary measurements for a generic statistical analysis. |

### Current validation boundary

`ontology/foundations/context.ttl` already contains the probability, inference and causal vocabulary. `scripts/validate_inference.py` computes exact expectation, variance and event probability for a finite explicit probability space, and checks a limited inference/estimate record contract. `constraints/inference.ttl` targets finite probability spaces, probability atoms and optimisation records; it is not a universal statistical validation profile. The Python validator's restricted method enumeration and single target/dataset assumptions are bounded executable choices, not requirements for all future statistical methods. Preserve them for historical consumers; any wider executable contract must be explicitly selectable, separately versioned and tested. The E1 audit does not claim continuous-distribution computation, Bayesian updating, arbitrary model estimation, or causal identification is implemented.

### Inspected repository anchors (Git blob identifiers)

| Path | Blob SHA |
|---|---|
| `ontology/foundations/context.ttl` | `be7102c335bbec8711a161a90d8fca9e12145293` |
| `ontology/foundations/epistemology.ttl` | `ecd0d011a26acb99ac9b47c8407533bd036c8f8e` |
| `ontology/foundations/entity.ttl` | `0bc6d5aaf8d1cd9deaba00694850909b808d68c9` |
| `ontology/extensions/epistemology/epistemic-evaluation.ttl` | `a25758f12485bf9b49addf27750dd829ffac4cbe` |
| `ontology/core/measurement.ttl` | `02862504fc97f8be71328d1f18e7934751555eae` |
| `ontology/core/decisions.ttl` | `a36cf8dd620c5335d9abdb14bcff19ec48c9b6df` |
| `scripts/validate_inference.py` | `9eccbc29a7be64849f8a24875d5b92ef204157b9` |
| `constraints/inference.ttl` | `6ca56a09529b143aef4c60527e493efd29b8a820` |
| `tests/test_inference.py` | `b1b9dd608ade577b06c3b621b16cc6f531709` |
| `tests/fixtures/inference_positive.ttl` | `4246717f98aac27c7847aa40ee2626bd522d5f1c` |
| `docs/reviews/2026-12-09-philosophy-epistemology-review.md` | `2f6dfc7bf9bbd1d9d6a8d644f22b21e318abf1f9` |

These are historical review anchors, not new immutable locks. Do not change a previous ontology version in place to meet a future test.

## 3. Epistemological continuity

Retain the existing philosophy review and epistemic extension. The following are engineering consequences drawn from the supplied sources, not philosophical propositions that EFFO asserts as universal facts.

- Evidence can support or challenge a claim without logically establishing it. Statistical significance, good fit and non-rejection are not truth or knowledge. A counterexample to a model prediction may depend on auxiliary assumptions and measurement; do not infer the unique failed premise automatically.
- A published or institutionally authorised source may be authentic while its data, methods or conclusions are misleading. Keep source authenticity, provenance, method reliability, independence, defeaters and assessment conclusions separate. Neither blanket distrust nor blanket trust is an ontology axiom. Shared reporting lineage is not independent confirmation.
- Model-local assumptions, results, empirical observations and forecasts retain distinct identities. A mathematically correct consequence is conditional on its premises. Statistical associations, predictive relationships and causal effects require different claims and evidence.
- Frequentist and Bayesian interpretations remain selectable. A p-value is not a posterior probability of a hypothesis; a credible interval is not a frequentist confidence interval. Probability of an event under a model, degree of belief, source reliability and extraction confidence are not interchangeable.
- Incomplete information and competing assessments must remain representable. Do not infer zero, falsehood, absence of an effect, identification, or independence from missing data. Do not force unknown fields to be populated in the OWL schema; explicit validation of a claimed complete profile is a separate operation.

For symbolic reasoning, distinguish OWL entailment/non-entailment from explicit RDF retrieval, SHACL conformance and external mathematical or statistical calculation. An inference engine may derive what follows from a declared theory; the ontology must not turn that derivation into an unconditional empirical claim.

## 4. Reference ledger (selected sections inspected)

| Reference | Inspected scope | Design use |
|---|---|---|
| Chris Brooks, *Introductory Econometrics for Finance*, 4th ed., Cambridge University Press (2019), DOI `10.1017/9781108524872` | Sections 1.3 (including Fig. 1.1), 2.1–2.4, 3.2, 3.8; contents for later chapters | Iterative model/data/method/evaluation workflow; population/sample; probability; descriptive and inferential statistics; alternative inference frameworks. No compulsory linear workflow or regression hierarchy. |
| Stan Hurn, Vance Martin, Peter Phillips and Jun Yu, *Financial Econometric Modelling*, supplied working document, November 2015 | Sections 8.5, 9.5, 10.3; contents for broader coverage | Weak instruments as methodological limitations; sample versus population moments and conditional estimator properties; likelihood under alternative distribution/dependence assumptions. Do not assert estimator properties universally. |
| Ran Tao and Chris Brooks, *Python Guide to Accompany Introductory Econometrics for Finance*, 4th ed. (2019), SSRN `3475303` | Sections 2.6–2.8; contents for estimation, diagnostics and simulation examples | Data import, summary, transformation and missingness; distinguish data, procedure and software representation. No pandas, Python, Stata or other implementation-specific ontology classes. |
| Jennifer Nagel, *Knowledge: A Very Short Introduction*, Oxford University Press (2014) | Chapters 4 and 6, Gettier challenge and testimony; contents for contextualism and justification | Evidence/justification does not automatically establish knowledge; testimony requires a separate assessment of epistemic warrant. Do not impose a particular theory of testimony or knowledge. |
| Peter Godfrey-Smith, *Theory and Reality: An Introduction to the Philosophy of Science*, 2nd ed., University of Chicago Press (2021) | Chapters 3, 4, 11, 12, evidence/induction, Popper, causal explanation and Bayesian evidence | Confirmation versus proof; limits of refutation; causal versus associational reasoning; evidence conditional on hypotheses. Do not encode a single philosophy as universal ontology semantics. |

Only selected sections were inspected for this increment; this is not a claim of exhaustive reading or comprehensive statistical coverage. The supplied Hurn file identifies itself as a 2015 working document, so it is not treated as the final published edition. No textbook pages, source datasets or code are redistributed. For later phases, a general mathematical statistics reference (e.g. Casella and Berger, *Statistical Inference*, or Wasserman, *All of Statistics*) would help ensure that the vocabulary is not biased towards financial time series or classical regression. A causal inference reference will be useful in E5.

## 5. Competency-driven roadmap

| Phase | General capability | Representative competency (not a new class list) |
|---|---|---|
| E1 | Audit and reuse | Can the foundation and epistemic extension be selected without any economic domain? Can two distinct model-scoped estimates and their evidence be retrieved using existing terms? |
| E2 | Data and measurement | Can an observed, sampled, simulated or transformed dataset be related to its target population, observation units, measurement and selection process without assuming representativeness or a tabular format? |
| E3 | Statistical models and estimation | Can different model specifications, estimands, estimators, assumptions and realised estimates be represented separately, including nonparametric or distributional targets? |
| E4 | Inference and uncertainty | Can frequentist and Bayesian outputs, uncertainty, diagnostics and conflicting evidence coexist without implying truth or comparing incompatible scales? |
| E5 | Identification and causality | Can a causal estimand and its identifying assumptions be distinguished from an association, prediction or an estimated coefficient? Can alternative identification assumptions be challenged? |
| E6 | Methods and evaluation | Can the same pattern express regression, time series, panels, simulation, machine learning and other methods without requiring an ontology class for each technique? Can out-of-sample validation be distinguished from external validity? |
| E7 | Independent and optional joint reasoning | Can statistical semantics be used without economics, then composed with finance or another domain as needed? Do formal positive and negative controls preserve the epistemic boundaries and prior import closures? |

E2–E7 are proposed increments, not a quota for new classes or a claim of completion. Merge phases if existing vocabulary already suffices. Reuse existing scientific roles rather than making dependent/explanatory/instrument variables rigid classes. No mandatory financial model, parametric family, data shape, estimator, independence assumption, stationarity assumption or causal framework. Add a term only when a concrete competency cannot be met with an existing semantically appropriate term, and the distinction is reusable beyond one method or discipline. Named methods may be separately described using the general vocabulary; EFFO does not ship a catalogue of empirical studies.

## 6. E1 validation and upload

New file `tests/test_econometrics_e1_reuse.py` has five cases: three source/closure checks against the live repository and two synthetic explicit RDF retrieval cases (credit-default probability and equipment-failure probability). The latter share the same semantic pattern and deliberately contain different model scopes, estimates and assessments with common-source evidence. They are not real observations, validated statistical results or full approved assertion records. No formal OWL non-entailment or SHACL conformance is claimed by these fixture tests; the formal reasoner checks are a separate regime.

Local environment: Python 3.13, RDFLib 7.5.0, pytest 9.0.2. Both synthetic retrieval cases passed; three live repository checks remain unexecuted locally because direct repository cloning is unavailable. Existing pySHACL and HermiT validation is not rerun locally. The full existing repository and both workflows are the acceptance environment. Do not treat this patch as a new certified release.

Extract the ZIP at the repository root, preserving both paths. Add only these two files; do not replace or delete anything. Confirm the A1 handoff commit's Foundation and Modular competency workflows pass before uploading. Suggested commit message:

`test: audit reusable statistical foundations and epistemic boundaries`

Run `python -m pytest -q tests/test_econometrics_e1_reuse.py` in the complete checkout, then both existing GitHub Actions workflows. The three source checks must execute, not be skipped. The new tests do not modify the existing requirement manifest or acceptance status. If a test fails, inspect the real semantic discrepancy before altering any source. E2 follows after green CI; public namespace extension and release remain deferred.
