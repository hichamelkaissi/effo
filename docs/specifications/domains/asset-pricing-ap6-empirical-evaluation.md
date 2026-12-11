# AP6 — Empirical pricing and model limitations

## Scope and reuse decision

AP6 adds no ontology terms, axioms, SHACL constraints, ontology imports or production individuals. The existing statistical evaluation, inference, intertemporal and epistemic evaluation modules are sufficient for the bounded competencies below. The pricing mechanism module is selected only for the financial case. This is a composition and validation increment, not a new theory of asset pricing or a knowledge graph of published results.

| Need | Existing representation |
| --- | --- |
| Model-dependent test | ModelSpecification, ScientificRoleAssignment, StatisticalInference |
| Compound hypothesis | Proposition, AndExpression, operands (ordered RDF list) |
| Reported result | StatisticalInferenceResult, statResultAssertion, AssertionRecord, stance |
| Conditions and benchmark | statEvaluationCondition, statEvaluationReference, assessmentTarget |
| Evidence and provenance | EvidenceItem, hasEvidence, hasProvenance, SourceVersion |
| Alternative interpretations | Separate StatisticalEvaluation records and EpistemicEvaluationContext |
| Model limitation or challenge | DefeaterAssessment, defeaterTargetAssessment, assessmentCaveat |
| Information considered at a time | IntertemporalRelationSpecification, intertemporalInformationBasis; availability evidence remains separate |
| Optional financial mechanism | PricingMechanismRecord, pricingAssessment, competingMechanism |

## Epistemic commitments

The joint-hypothesis problem illustrates the distinction between a model-dependent empirical result and the truth of a proposition. A market-efficiency test may depend on an expected-return benchmark and on the specified information set. A rejection of the joint hypothesis does not by itself identify the failing component. Even a deductive negation of a conjunction does not imply negation of each conjunct. Statistical rejection is not automatically deductive negation. A non-rejection is not verification. An anomaly is not automatically an exploitable arbitrage or proof of irrationality. A model's success does not establish the correctness of its explanation.

An assertion record with Denied stance is an attributed position, not an OWL negative property assertion. The fixture's Denied and Affirmed stances are synthetic reported interpretations of the joint proposition, not a prescribed encoding of every statistical decision. A test decision may instead be represented as its own proposition or recorded output. The ontology does not convert a p-value, a threshold, a report or a source's status into a truth judgement. Separate evaluation contexts can adopt different assumptions. Shared evidence can be explicitly retrieved; a second report does not establish independent confirmation. A defeater targets a particular assessment and does not automatically invalidate every other assessment of the same proposition. Missing information remains open.

These choices follow the project's epistemological guidance from Nagel's discussion of Gettier cases and testimony, and Godfrey-Smith's discussion of holism about testing, underdetermination and evidence. They do not encode a universal philosophical theory of knowledge or require scepticism about every source.

## Competency scenarios

The Python fixture for financial research describes a joint market-efficiency/benchmark hypothesis, with two separately attributed interpretations, a shared evidence item, a targeted methodological caveat and a novel application-local method subclass. Its conjunction uses an explicit RDF operand list, and its quoted application relation is not asserted as an application fact. The engineering fixture reuses the same joint-test structure for sensor calibration and fatigue prediction, with an alternative benchmark and dataset, without financial imports. Both fixtures are synthetic and belong to tests, not ontology modules. They demonstrate RDF retrieval and serialisation, not empirical validity.

The formal HermiT adapter builds separate bounded ABoxes for the financial and non-financial selections. It checks OWL 2 DL, consistency, named-class satisfiability, positive classification, scope of assumption and result links, non-projection of quoted relations and reported denial, local defeater scope, coexistence of competing assessments, and consistency after an explicit application link is added. The formal ABoxes use a joint proposition and separate condition links; they do not attempt to interpret the RDF operand list as an OWL logical connective. The RDF test independently checks preservation of the conjunction structure. No OWL proof of the statistical or economic hypothesis is claimed.

The non-financial selection consists of statistical evaluation, statistical inference, intertemporal specification and epistemic evaluation plus their foundational imports. The financial selection adds the pricing mechanism module and its core imports. Neither selection changes the imports of any existing ontology. No global ontology closure or compulsory cross-domain profile is introduced.

## Validation and evidence

The four AP6 pass entries are additive to the 258 AP5 entries. The existing strict evidence reader continues to reject missing, duplicate or unexpected pass entries. Prior adapter and evidence-contract bytes are archived under `docs/validation/archive/asset-pricing-ap6/pre-integration` and checked by their Git blob fingerprints. The formal adapter prints its four controls only after both selections and the open-world extensions have succeeded. Existing modular competency selections and offline validation remain unchanged.

Bounded competency results do not demonstrate arbitrary unseen-paper generalisation, extraction accuracy, mathematical proof checking, statistical computation or autonomous belief revision. Those remain distinct application responsibilities. EFFO supplies the semantic vocabulary and formal constraints that can support such applications.

## References used for the design

- Campbell, J. Y., Lo, A. W., and MacKinlay, A. C. (1997). *The Econometrics of Financial Markets*, section 1.5.2, market efficiency testability.
- Campbell, J. Y. (2018). *Financial Decisions and Markets: A Course in Asset Pricing*, section 5.1, market efficiency and the joint-hypothesis problem.
- Cochrane, J. H. (2005). *Asset Pricing*, revised edition, discussion of irrationality and the joint hypothesis.
- Nagel, J. (2014). *Knowledge: A Very Short Introduction*, chapters 4–6.
- Godfrey-Smith, P. (2021). *Theory and Reality: An Introduction to the Philosophy of Science*, second edition, discussion of holism about testing and section 10.6.
