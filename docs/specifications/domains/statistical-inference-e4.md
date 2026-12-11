# E4 — Statistical inference and uncertainty

Status: development alpha, optional domain-neutral ontology. No release certification.

## Scope

The module `https://w3id.org/effo/ontology/domains/statistical-inference` imports only the five-document foundation (`ontology/effo`). Statistical data (E2), estimation (E3), epistemic evaluation and all economic and financial domains remain independently selectable. E4 adds one class, `StatisticalInferenceResult`, and nine optional object properties. No method-specific classes, datatype properties, fixed confidence thresholds, mandatory hypotheses, numerical calculations or production individuals are introduced.

The foundation already distinguishes `StatisticalInference`, `StatisticalEstimate`, `UncertaintyDescription`, `AssessmentMethod`, `ModelApplication`, `Proposition`, `AssertionRecord` and `EvidenceAssessment`. E4 adds the missing general connection between a recorded inferential output, its procedure, its explicit application (if known), its source and its attributed interpretation. A result can contain a scalar estimate, interval, distribution, set, qualitative conclusion or other information content. Uncertainty descriptions use the existing `uncertaintyTarget`, `uncertaintyKind` and `uncertaintyMethod` relations, with optional E4 links to procedure, representation and source. Confidence intervals, credible intervals, prediction intervals, sensitivity sets and other uncertainty representations are not interchangeable; their interpretation depends on the method and assumptions recorded. No particular probability interpretation is inferred.

## Epistemic commitments

Jennifer Nagel, *Knowledge: A Very Short Introduction*, chapters 4 and 6 (Gettier and testimony), and Peter Godfrey-Smith, *Theory and Reality*, second edition, chapters 3, 4 and 12 (induction, conjecture and refutation, Bayesian evidence), motivate the separation of evidential support from deductive entailment. These are design commitments, not an OWL encoding of one philosophical account of knowledge. Casella and Berger's *Statistical Inference* and Wasserman's *All of Statistics* motivate the distinction between inferential procedure, output and uncertainty. A statistically significant result, a posterior probability or a non-rejection is not a general-purpose truth certificate. A reported result is not an occurrence; its representation does not assert that its proposition is true or that its method is reliable. The ontology does not automatically infer that two results are independent, equivalent, mutually exclusive or correct. Missing information is not falsehood.

Existing `assertsContent`, `stance`, `assessmentTarget`, `hasEvidence` and `evidenceSource` can associate a result with source-attributed claims and evaluations without collapsing them. The optional epistemic-evaluation extension supplies defeaters, context-specific method reliability and recorded evidence dependence. These evaluations are separate from the inferential output and can be revised without rewriting the statistical ontology. An application may combine E3 and E4 to connect an output to an estimand or estimator. No such import is compulsory.

## Competency boundaries

- A novel statistical method is represented as a method resource, not a new TBox class. A new paper can report an unfamiliar output, with no mandatory scalar or probability field.
- Distinct reports may advance different stances toward one proposition and draw on shared evidence. Retrieval preserves both reports and their source lineage; it does not resolve the dispute.
- A reported result can be represented without a known run, dataset, hypothesis, source or uncertainty description. The optional structural profile checks types of supplied links; it is not a completeness or mathematical-validity test.
- Formal modular competency selections exercise positive domain/range entailment, the result/occurrence disjointness, and non-entailment of inappropriate assertion, proposition, assessment or application types. The original 16 selections remain intact; three E4 selections are added.
- Synthetic examples concern financial forecasting, material fatigue and labour markets. They demonstrate reuse of the same schema for unfamiliar methods and claims, not validation of real papers or automatic extraction. The ontology is a TBox for symbolic reasoning and downstream knowledge-graph construction; all example ABox data remain in tests.

OWL entailment is conditional on the represented axioms and assertions. Neither OWL nor SHACL alone calculates statistical uncertainty, establishes empirical truth, resolves conflicting testimony or automatically revises a knowledge graph. An application must separately perform statistical computation, extraction, evidence evaluation and any nonmonotonic revision policy. The existing historical 55-document closure and all prior ontology source bytes remain unchanged.

## Evidence integration

E3 Foundation OWL and Python/SHACL passed, but unified evidence rejected the six new E3 OWL pass entries because the exact pass contract still expected the earlier 206 entries. E4 retains all 206 original entries and the original question/requirement mappings, adds the six observed E3 entries and five explicit E4 controls (217 total), and preserves the prior contract and test sources as non-executable byte-identical snapshots. The strict evidence parser is unchanged: missing, duplicate, unexpected or failed controls still fail acceptance. The E3 modular workflow encountered a Maven Central HTTP 429 before HermiT execution; this is not a semantic validation result.
