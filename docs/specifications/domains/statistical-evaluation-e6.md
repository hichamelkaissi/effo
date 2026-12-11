# E6 — Statistical methods and model evaluation

Status: optional development module, not a release or a populated knowledge graph.

## Scope

One new class, `StatisticalEvaluation`, is an attributed evaluation record and a kind of existing `EvidenceAssessment` and `InformationContent`. It is not an occurrence. Five optional object properties describe the criterion, evaluation dataset, conditioning proposition, reference and attributed conclusion. Existing `assessmentTarget`, `assessmentMethod`, `assessor`, `hasEvidence`, `assessmentScale`, `assessmentValue` and `assessmentConclusion` remain available. The target and the evaluation method are different roles, not necessarily different individuals. Existing `UncertaintyDescription` and `uncertaintyTarget` can describe uncertainty about the evaluation. Provenance and stance are recorded through the existing `AssertionRecord`, `hasProvenance`, `sourceVersion`, `assertsContent` and `stance` vocabulary. A `ModelComparison` can be used as a reference without replacing its own comparison semantics.

The module imports only the five-document foundation. The data, estimation, inference, causal identification, economic domains and epistemic evaluation extension are independently selectable. When the epistemic extension is selected, its existing defeater, method-reliability and evidence-dependence vocabulary can qualify an evaluation. E6 does not duplicate those concepts or infer that every evaluation is a reliability assessment.

## Epistemic commitments

Inspired by Jennifer Nagel, *Knowledge: A Very Short Introduction*, chapters 4 (Gettier) and 6 (testimony), and Peter Godfrey-Smith, *Theory and Reality*, chapter 3 (evidence and induction): evidence and justification do not by themselves establish truth or knowledge. These are engineering commitments, not an endorsement of a single philosophical account. Predictive performance, robustness, fit, diagnostic outcomes and causal identification are different tasks. A criterion and its score do not establish universal superiority; an adverse diagnostic does not identify which auxiliary assumption failed. Multiple reports can share evidence. Unfamiliar methods and missing information do not imply invalidity.

No method enumeration, mandatory completeness, universal threshold, ranking, source-trust rule, numerical computation or world-level causal inference is introduced. Evaluation criteria are information content specifying the criterion, rather than a mathematical function or a measured score itself. The benchmark is an explicitly identified reference, not necessarily truth. Optional SHACL checks present links and the record/occurrence distinction, not scientific validity. A consumer using the structural profile must supply the relevant class hierarchy or explicitly typed data; no unrestricted materialisation is needed.

## Competency boundaries

Synthetic fixtures cover novel methods in credit risk, climate modelling and labour markets; they retain two conflicting reports and their provenance, shared evidence, a separate evaluator, a model evaluation and an incomplete record. These fixtures are tests, not claims about the world or evidence of generalisation to arbitrary papers. The modular HermiT selections check inferred types, consistency, satisfiability and selected non-entailments; they do not prove that a statistical result is true. Extraction, calculation, semantic mapping of unfamiliar text, and defeasible evidence revision remain application responsibilities.

E6 retains the prior 22 competency selections and 222 Foundation pass controls, adds three optional selections and five explicit Foundation controls, and preserves the E5 validation adapters as byte-identical historical snapshots. No existing ontology sources or SHACL profiles are changed.
