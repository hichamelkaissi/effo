"""ML2 learning-task interoperability, open-world and epistemic competencies.

Tests distinguish explicit RDF retrieval, bounded RDFS typing, opt-in SHACL
review and full OWL entailment. All test data are synthetic and non-canonical.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, Variable
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:ml2:finance:')
U = Namespace('urn:effo:ml2:unseen:')
ONTOLOGY = E['ontology/domains/machine-learning-tasks']
PARENT = E['ontology/domains/machine-learning-activities']
MODULE = ROOT / 'ontology/domains/machine-learning/learning-tasks.ttl'
ML1 = ROOT / 'ontology/domains/machine-learning/learning-activity.ttl'
SHAPES = ROOT / 'constraints/domains/machine-learning/learning-task-review.ttl'
FINANCE = ROOT / 'tests/fixtures/domains/machine-learning/ml2_financial_learning_tasks.ttl'
NOVEL = ROOT / 'tests/fixtures/domains/machine-learning/ml2_unseen_learning_tasks.ttl'
COMPETENCIES = ROOT / 'docs/specifications/domains/machine-learning-ml2-competencies.json'
SOURCES = ROOT / 'docs/specifications/domains/machine-learning-ml2-source-map.json'
PROPERTIES = {
    'learningTask': (E.MachineLearningActivity, E.LearningTaskSpecification),
    'taskInformation': (E.LearningTaskSpecification, E.InformationContent),
    'taskTarget': (E.LearningTaskSpecification, E.InformationContent),
    'taskFeedback': (E.LearningTaskSpecification, E.Entity),
    'taskApproach': (E.LearningTaskSpecification, E.InformationContent),
    'taskAssumption': (E.LearningTaskSpecification, E.Proposition),
}


def read(path):
    return Graph().parse(path, format='turtle')


def query(g, statement, **bindings):
    sql = 'PREFIX e: <https://w3id.org/effo/>\n' + statement
    return set(map(tuple, g.query(sql, initBindings=bindings)))


def findings(data, shape, subject):
    shapes = read(SHAPES)
    results = set()
    for constraint in shapes.objects(shape, SH.sparql):
        queries = list(shapes.objects(constraint, SH.select))
        assert len(queries) == 1
        for row in data.query(str(queries[0]), initBindings={Variable('this'): subject}):
            results.add(tuple(row))
    return results


def infer_types(facts, schema):
    """Bounded RDFS inference; not a complete OWL reasoner or evidence of truth."""
    output = Graph()
    output += facts
    output += schema
    for _ in range(12):
        before = len(output)
        for s, p, o in list(output):
            for domain in schema.objects(p, RDFS.domain):
                output.add((s, RDF.type, domain))
            if isinstance(o, URIRef):
                for rng in schema.objects(p, RDFS.range):
                    output.add((o, RDF.type, rng))
            if p == RDF.type:
                for parent in schema.objects(o, RDFS.subClassOf):
                    output.add((s, RDF.type, parent))
        if len(output) == before:
            return output
    raise AssertionError('Unexpected RDFS typing iteration bound')


@pytest.fixture(scope='module')
def schema(): return read(MODULE)


@pytest.fixture(scope='module')
def ml1(): return read(ML1)


@pytest.fixture(scope='module')
def finance(): return read(FINANCE)


@pytest.fixture(scope='module')
def novel(): return read(NOVEL)


@pytest.mark.parametrize('path', [MODULE, ML1, SHAPES, FINANCE, NOVEL])
def test_all_turtle_syntax_valid(path):
    assert len(read(path)) >= 20


@pytest.mark.parametrize('path', [COMPETENCIES, SOURCES])
def test_json_artifacts_valid(path):
    assert json.loads(path.read_text(encoding='utf-8'))


def test_single_canonical_class_with_minimal_subclass(schema):
    assert set(schema.subjects(RDF.type, OWL.Class)) == {E.LearningTaskSpecification}
    assert set(schema.objects(E.LearningTaskSpecification, RDFS.subClassOf)) == {E.InformationContent}


def test_exact_six_generic_properties(schema):
    assert set(schema.subjects(RDF.type, OWL.ObjectProperty)) == {E[k] for k in PROPERTIES}
    assert not list(schema.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))


@pytest.mark.parametrize('name', list(PROPERTIES))
def test_declared_property_domain_range_and_documentation(schema, name):
    d, r = PROPERTIES[name]
    assert (E[name], RDFS.domain, d) in schema
    assert (E[name], RDFS.range, r) in schema
    assert (E[name], RDFS.label, None) in schema
    assert (E[name], RDFS.comment, None) in schema


def test_imports_only_parent_ml1(schema):
    assert set(schema.subjects(RDF.type, OWL.Ontology)) == {ONTOLOGY}
    assert set(schema.objects(ONTOLOGY, OWL.imports)) == {PARENT}
    assert (ONTOLOGY, OWL.versionIRI, E['ontology/domains/machine-learning-tasks/0.1.0-alpha.1']) in schema


def test_ml2_does_not_change_ml1_vocabulary(ml1, schema):
    for cls in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
        assert not set(schema.subjects(RDF.type, cls)) & set(ml1.subjects(RDF.type, cls))
    assert (E.MachineLearningActivity, RDFS.subClassOf, E.Occurrence) in ml1


def test_schema_is_free_of_hardcoded_instances_or_algorithm_families(schema):
    for node in schema.subjects(RDF.type, E.LearningTaskSpecification):
        pytest.fail(f'Canonical example instance: {node}')
    for concept in ('SupervisedLearning', 'UnsupervisedLearning', 'NeuralNetwork',
                    'BayesianLearning', 'ReinforcementLearning', 'CreditScoring'):
        assert not list(schema.triples((E[concept], None, None)))


@pytest.mark.parametrize('predicate', [OWL.disjointWith, OWL.equivalentClass,
    OWL.sameAs, OWL.oneOf, OWL.hasKey, OWL.propertyChainAxiom,
    OWL.cardinality, OWL.minCardinality, OWL.maxCardinality])
def test_no_premature_identity_or_closure_axiom(schema, predicate):
    assert not list(schema.triples((None, predicate, None)))


def test_no_shacl_mandatory_or_closed_world_constraints():
    shapes = read(SHAPES)
    for forbidden in (SH.minCount, SH.maxCount, SH.closed, SH['in'], SH.rule, SH.construct):
        assert not list(shapes.triples((None, forbidden, None)))
    assert set(shapes.subjects(RDF.type, SH.NodeShape)) == {
        E.ML2LearningTaskReview, E.ML2LearningActivityTaskReview}


def test_optional_shape_contents():
    g = read(SHAPES)
    assert len(set(g.subjects(SH.path, None))) == 7
    assert len(set(g.subjects(SH.select, None))) == 2
    assert all((shape, SH.severity, SH.Warning) in g for shape in
               (E.ML2LearningTaskReview, E.ML2LearningActivityTaskReview))


def test_supervised_feature_label_target_are_distinct(finance):
    assert query(finance, '''SELECT ?task ?information ?target ?feedback WHERE {
       ?run e:learningTask ?task . ?task e:taskInformation ?information ;
        e:taskTarget ?target ; e:taskFeedback ?feedback .
    }''', run=F.creditRun) == {
        (F.creditTask, F.creditFeatures, F.defaultVariable, F.creditLabels)}
    assert len({F.creditRun, F.creditTask, F.creditFeatures, F.defaultVariable, F.creditLabels}) == 5


def test_supervised_evaluation_retains_independent_source(finance):
    assert query(finance, '''SELECT ?inputSource ?labelsSource ?evalSource WHERE {
      ?run e:learningTask ?task ; e:learningEvaluation/e:statisticalEvaluationDataset/e:statisticalDatasetSource ?evalSource .
      ?task e:taskInformation/e:statisticalDatasetSource ?inputSource ;
            e:taskFeedback/e:statisticalDatasetSource ?labelsSource .
    }''', run=F.creditRun) == {(F.featuresSource, F.labelsSource, F.holdoutSource)}


def test_supervised_not_a_factual_correctness_guarantee(finance):
    assert (F.creditClaimRecord, E.assertsContent, F.creditImprovementClaim) in finance
    assert (F.creditProvenance, E.sourceVersion, F.studySource) in finance
    assert (F.creditImprovementClaim, RDF.type, E.Proposition) in finance
    assert (F.creditRun, RDF.type, E.PaymentActivity) not in finance
    assert not list(finance.triples((None, OWL.sameAs, None)))


def test_supervised_method_remains_information_content_not_run(finance):
    assert (F.creditRun, E.learningProcedure, F.creditEstimator) in finance
    assert (F.creditEstimator, RDF.type, E.StatisticalEstimator) in finance
    assert (F.creditSpec, RDF.type, E.StatisticalModelSpecification) in finance
    assert len({F.creditRun, F.creditEstimator, F.creditSpec}) == 3


def test_unsupervised_task_works_without_labels_or_target(finance):
    assert (F.flowTask, E.taskApproach, F.unsupervisedApproach) in finance
    assert (F.flowRun, E.learningOutput, F.clusterRepresentation) in finance
    assert not list(finance.objects(F.flowTask, E.taskTarget))
    assert not list(finance.objects(F.flowTask, E.taskFeedback))


def test_unsupervised_is_not_trading_activity(finance):
    assert not list(finance.triples((F.flowRun, RDF.type, E.MarketTrade)))
    assert (F.flowRun, RDF.type, E.MachineLearningActivity) in finance


def test_probabilistic_task_separates_prior_from_model_and_assumption(finance):
    assert (F.probabilisticTask, E.taskApproach, F.probabilisticApproach) in finance
    assert (F.probabilisticTask, E.taskAssumption, F.stationarityAssumption) in finance
    assert (F.posteriorModel, E.specificationComponent, F.priorDescription) in finance
    assert len({F.probabilisticTask, F.probabilisticRun, F.posteriorModel, F.priorDescription}) == 4


def test_model_comparison_is_conditional_not_model_identity(finance):
    assert query(finance, '''SELECT ?baseline ?candidate ?assumption WHERE {
        ?comparison e:comparisonBaseline ?baseline ; e:comparisonTarget ?candidate ;
            e:comparisonCondition ?assumption .
    }''', comparison=F.modelComparison) == {
        (F.alternativeModel, F.posteriorModel, F.stationarityAssumption)}
    assert not list(finance.triples((None, OWL.sameAs, None)))


def test_self_supervised_signal_explicitly_derived_from_input(finance):
    assert query(finance, '''SELECT ?input ?signal WHERE {
       ?task e:taskInformation ?input ; e:taskFeedback ?signal .
       ?signal e:statisticalDatasetDerivedFrom ?input .
    }''', task=F.selfSupTask) == {(F.transactionSequences, F.derivedTokens)}


def test_two_approaches_same_task_are_not_disjoint(finance):
    assert set(finance.objects(F.selfSupTask, E.taskApproach)) == {
        F.selfSupervisedApproach, F.representationApproach}
    assert len(set(finance.objects(F.hybridTask, E.taskApproach))) == 3


def test_hybrid_task_can_have_multiple_nonexclusive_paradigms(finance):
    assert {F.supervisedApproach, F.representationApproach, F.probabilisticApproach} == {
        x for x in finance.objects(F.hybridTask, E.taskApproach)}
    assert (F.hybridRun, E.learningOutput, F.hybridModel) in finance


def test_reinforcement_task_is_not_an_executed_market_action(finance):
    assert (F.policyTask, E.taskFeedback, F.rewardObservations) in finance
    assert (F.policyRun, E.learningOutput, F.learnedPolicy) in finance
    assert (F.policyTask, E.taskTarget, F.policyObjective) in finance
    assert (F.policyRun, RDF.type, E.PaymentActivity) not in finance
    assert (F.policyRun, RDF.type, E.MarketTrade) not in finance


def test_novel_approach_remains_local_and_reusable(finance, schema):
    assert (F.UnanticipatedApproach, RDFS.subClassOf, E.InformationContent) in finance
    assert (F.novelTask, E.taskApproach, F.newApproach) in finance
    assert (F.newApproach, RDF.type, F.UnanticipatedApproach) in finance
    assert not list(schema.triples((F.newApproach, None, None)))


def test_information_and_feedback_not_exhaustively_enumerated(finance):
    assert len(set(finance.objects(F.policyTask, E.taskInformation))) == 1
    assert not list(finance.objects(F.flowTask, E.taskFeedback))
    assert (F.novelTask, E.taskTarget, None) not in finance


@pytest.mark.parametrize('task', [F.creditTask, F.flowTask, F.probabilisticTask,
    F.selfSupTask, F.hybridTask, F.policyTask, F.novelTask])
def test_each_financial_task_is_a_specification(finance, task):
    assert (task, RDF.type, E.LearningTaskSpecification) in finance


@pytest.mark.parametrize('subject', [F.creditRun, F.flowRun, F.probabilisticRun,
    F.selfSupRun, F.hybridRun, F.policyRun, F.novelRun])
def test_each_financial_learning_occurrence_is_distinct_from_spec(finance, subject):
    assert (subject, RDF.type, E.MachineLearningActivity) in finance
    assert (subject, RDF.type, E.LearningTaskSpecification) not in finance


def test_shacl_warning_derived_feedback_is_review_not_invalidity(finance):
    assert findings(finance, E.ML2LearningTaskReview, F.selfSupTask) == {
        (F.selfSupTask, F.transactionSequences, F.derivedTokens)}
    assert not findings(finance, E.ML2LearningTaskReview, F.flowTask)


def test_shacl_warning_evaluation_related_to_task_feedback(finance):
    assert findings(finance, E.ML2LearningActivityTaskReview, F.selfSupRun) == {
        (F.selfSupRun, F.derivedTokens, F.derivedTokens)}
    assert not findings(finance, E.ML2LearningActivityTaskReview, F.creditRun)


def test_new_approach_can_be_added_without_any_ontology_mutation(finance, schema):
    before = set(schema)
    f = Graph()
    f += finance
    new = F['future-invention']
    f.add((new, RDF.type, E.InformationContent))
    f.add((F.novelTask, E.taskApproach, new))
    assert new in set(f.objects(F.novelTask, E.taskApproach))
    assert set(schema) == before


def test_rdfs_rule_from_learning_task_property(ml1, schema):
    g = Graph()
    g.add((U.unnamedRun, E.learningTask, U.untypedTask))
    result = infer_types(g, ml1 + schema)
    assert (U.unnamedRun, RDF.type, E.MachineLearningActivity) in result
    assert (U.untypedTask, RDF.type, E.LearningTaskSpecification) in result
    assert (U.untypedTask, RDF.type, E.InformationContent) in result
    assert (U.unnamedRun, RDF.type, E.Occurrence) in result


@pytest.mark.parametrize('property,subject,obj,domain,rng', [
    (E.taskInformation, U.xInformation, U.yInformation, E.LearningTaskSpecification, E.InformationContent),
    (E.taskTarget, U.xTarget, U.yTarget, E.LearningTaskSpecification, E.InformationContent),
    (E.taskFeedback, U.xFeedback, U.yFeedback, E.LearningTaskSpecification, E.Entity),
    (E.taskApproach, U.xApproach, U.yApproach, E.LearningTaskSpecification, E.InformationContent),
    (E.taskAssumption, U.xAssumption, U.yAssumption, E.LearningTaskSpecification, E.Proposition),
])
def test_bounded_rdfs_domain_range_typing(schema, property, subject, obj, domain, rng):
    facts = Graph()
    facts.add((subject, property, obj))
    output = infer_types(facts, schema)
    assert (subject, RDF.type, domain) in output
    assert (obj, RDF.type, rng) in output
    assert (subject, RDF.type, E.InformationContent) in output


def test_no_default_class_inference_from_approach_description(ml1, schema):
    g = Graph()
    g.add((U.task, E.taskApproach, U.unknownMethod))
    closed = infer_types(g, schema + ml1)
    assert (U.task, RDF.type, E.LearningTaskSpecification) in closed
    assert (U.unknownMethod, RDF.type, E.InformationContent) in closed
    for name in ('SupervisedLearning', 'ReinforcementLearning', 'SuccessfulPredictor'):
        assert (U.task, RDF.type, E[name]) not in closed


def test_unseen_science_task_uses_same_canonical_relations(novel):
    assert query(novel, '''SELECT ?task ?input ?feedback ?output WHERE {
        ?run e:learningTask ?task ; e:learningOutput ?output .
        ?task e:taskInformation ?input ; e:taskFeedback ?feedback .
    }''', run=U.plumeRun) == {
        (U.plumeTask, U.fieldObservations, U.syntheticObservations, U.plumeSpecification)}


def test_unseen_provenance_and_provisional_evidence(novel):
    assert (U.interpretationRecord, E.assertsContent, U.apparentFit) in novel
    assert (U.reviewProvenance, E.sourceVersion, U.paperVersion) in novel
    assert (U.challenge, E.defeaterTargetAssessment, U.plumeReview) in novel
    assert (U.apparentFit, RDF.type, E.Proposition) in novel
    assert not list(novel.triples((None, OWL.sameAs, None)))


def test_unseen_feedback_dependency_is_reviewable(novel):
    assert findings(novel, E.ML2LearningTaskReview, U.plumeTask) == {
        (U.plumeTask, U.fieldObservations, U.syntheticObservations)}
    assert findings(novel, E.ML2LearningActivityTaskReview, U.plumeRun) == {
        (U.plumeRun, U.syntheticObservations, U.syntheticObservations)}


def test_unseen_targetless_novel_approach_and_nonfinancial_scope(novel):
    assert (U.newRun, E.learningTask, U.novelSpec) in novel
    assert (U.novelSpec, E.taskApproach, U.rareProcedure) in novel
    assert (U.rareProcedure, RDF.type, U.NovelFieldProcedure) in novel
    assert not list(novel.objects(U.novelSpec, E.taskFeedback))
    assert not list(novel.objects(U.novelSpec, E.taskTarget))
    assert not list(novel.triples((None, RDF.type, E.FinancialInstrument)))


def test_unexecuted_task_must_not_be_assumed_to_have_a_run(novel):
    assert (U.unexecutedTask, RDF.type, E.LearningTaskSpecification) in novel
    assert not list(novel.subjects(E.learningTask, U.unexecutedTask))


def test_unseen_claim_never_materialises_unscoped_causal_fact(novel):
    assert (U.interpretationRecord, E.assertsContent, U.apparentFit) in novel
    assert (U.plumeReview, E.statisticalEvaluationCondition, U.proposedConstraint) in novel
    assert (U.proposedConstraint, RDF.type, E.Proposition) in novel
    assert (U.plumeRun, RDF.type, E.PaymentActivity) not in novel


def test_sources_cover_all_eight_attached_references_and_limits():
    obj = json.loads(SOURCES.read_text(encoding='utf-8'))
    assert obj['phase'] == 'ML2'
    assert len(obj['references']) == 8
    assert len({r['id'] for r in obj['references']}) == 8
    assert all(r.get('located_section') and r.get('supports') and r.get('does_not_justify') for r in obj['references'])
    assert len(obj['design_principles']) >= 4


def test_competencies_have_distinct_ids_and_traceable_test_names():
    obj = json.loads(COMPETENCIES.read_text(encoding='utf8'))
    qs = obj['competency_questions']
    assert obj['phase'] == 'ML2'
    assert len(qs) >= 30
    assert len({q['id'] for q in qs}) == len(qs)
    assert all(q['question'] and q['test'] and q['source_ids'] for q in qs)
    source = Path(__file__).read_text(encoding='utf8')
    assert all('def ' + q['test'] + '(' in source for q in qs)


def test_local_ontology_import_can_be_resolved_when_full_repo_available():
    if not (ROOT / 'ontology/effo.ttl').exists():
        pytest.skip('Full repository checkout required; GitHub Actions will execute')
    from scripts.inspect_ontology_modules import inventory, plan
    entries = plan(inventory(ROOT), (str(ONTOLOGY),))
    found = {x['iri'] for x in entries}
    assert str(ONTOLOGY) in found and str(PARENT) in found
    assert E['ontology/domains/statistical-estimation'] in {URIRef(x) for x in found}
    assert E['ontology/domains/statistical-evaluation'] in {URIRef(x) for x in found}


def test_live_ontology_has_no_vocabulary_collisions_if_full_repo_available():
    if not (ROOT / 'ontology/effo.ttl').exists():
        pytest.skip('Full repository checkout required; GitHub Actions will execute')
    from scripts.inspect_ontology_modules import inventory
    all_modules = inventory(ROOT)
    new = {s for kind in (OWL.Class, OWL.ObjectProperty) for s in read(MODULE).subjects(RDF.type, kind)}
    for iri, item in all_modules.items():
        if iri == str(ONTOLOGY):
            continue
        other = read(ROOT / item['path'])
        other_vocabulary = {s for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
                            for s in other.subjects(RDF.type, kind)}
        assert not new & other_vocabulary, iri


def test_real_pyshacl_optional_review_warning():
    pyshacl = pytest.importorskip('pyshacl', reason='pySHACL not installed locally')
    conform, report, _ = pyshacl.validate(
        data_graph=read(FINANCE), shacl_graph=read(SHAPES),
        inference='none', advanced=True, allow_warnings=True,
    )
    assert conform  # Warnings are non-blocking in this optional review profile.
    assert list(report.subjects(RDF.type, SH.ValidationResult))
    assert not list(report.subjects(SH.resultSeverity, SH.Violation))
