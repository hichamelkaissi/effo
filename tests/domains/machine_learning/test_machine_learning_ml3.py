"""ML3: optional, reference-grounded validation and generalisation competencies.

Synthetic instances are not production ontology assertions. Distinguish SPARQL
retrieval, bounded RDFS inferences, potential-leakage diagnostics and OWL
entailment. An absent triple is unknown in OWL, not an asserted negative fact.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, Variable, XSD
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:ml3:finance:')
U = Namespace('urn:effo:ml3:unseen:')
ONTOLOGY = E['ontology/domains/machine-learning-validation']
PARENT = E['ontology/domains/machine-learning-tasks']
FILES = {
    'ml1': 'ontology/domains/machine-learning/learning-activity.ttl',
    'ml2': 'ontology/domains/machine-learning/learning-tasks.ttl',
    'ml3': 'ontology/domains/machine-learning/validation-and-generalisation.ttl',
    'shapes': 'constraints/domains/machine-learning/validation-review.ttl',
    'finance': 'tests/fixtures/domains/machine-learning/ml3_financial_validation.ttl',
    'unseen': 'tests/fixtures/domains/machine-learning/ml3_unseen_validation.ttl',
}
COMPETENCIES = ROOT / 'docs/specifications/domains/machine-learning-ml3-competencies.json'
SOURCES = ROOT / 'docs/specifications/domains/machine-learning-ml3-source-map.json'
PROPERTIES = {
    'validationTask': (E.LearningValidationPlan, E.LearningTaskSpecification),
    'validationTrainingData': (E.LearningValidationPlan, E.Entity),
    'validationAssessmentData': (E.LearningValidationPlan, E.Entity),
    'validationMethod': (E.LearningValidationPlan, E.InformationContent),
    'validationCutoff': (E.LearningValidationPlan, E.TemporalContext),
    'validationAudience': (E.LearningValidationPlan, E.Entity),
    'validationAssumption': (E.LearningValidationPlan, E.Proposition),
    'validationEvaluation': (E.LearningValidationPlan, E.EvidenceAssessment),
}
QUERY_NAMES = {'dependence': E.ML3ValidationDesignReview,
               'availability': E.ML3TemporalEvidenceReview,
               'horizon': E.ML3TemporalEvidenceReview}


def read(key):
    return Graph().parse(ROOT / FILES[key], format='turtle')


def clone(g):
    x = Graph()
    x += g
    return x


def queries():
    """Return review queries in stable lexical order of their displayed semantics."""
    g = read('shapes')
    records = {}
    for shape, name in [(E.ML3ValidationDesignReview, 'dependence'),
                        (E.ML3TemporalEvidenceReview, 'availability'),
                        (E.ML3TemporalEvidenceReview, 'horizon')]:
        for node in g.objects(shape, SH.sparql):
            message = str(g.value(node, SH.message))
            if name == 'dependence' and 'derivation path' in message:
                records[name] = str(g.value(node, SH.select))
            elif name == 'availability' and "recorded availability" in message:
                records[name] = str(g.value(node, SH.select))
            elif name == 'horizon' and "outcome interval" in message:
                records[name] = str(g.value(node, SH.select))
    assert set(records) == set(QUERY_NAMES), records
    return records


def warnings(g, subject):
    return {key: set(map(tuple, g.query(sql, initBindings={Variable('this'): subject})))
            for key, sql in queries().items()}


def warning_keys(g, subject):
    return {key for key, v in warnings(g, subject).items() if v}


def bounded_typing(facts, schema):
    """Domain/range/subclass consequences, not an OWL non-entailment proof."""
    out = clone(facts)
    out += schema
    for _ in range(6):
        before = len(out)
        for s, p, o in list(out):
            for domain in schema.objects(p, RDFS.domain):
                out.add((s, RDF.type, domain))
            if isinstance(o, URIRef):
                for rng in schema.objects(p, RDFS.range):
                    out.add((o, RDF.type, rng))
            if p == RDF.type:
                for parent in schema.objects(o, RDFS.subClassOf):
                    out.add((s, RDF.type, parent))
        if len(out) == before:
            return out
    raise AssertionError('Unexpected RDFS iteration bound')


@pytest.fixture(scope='module')
def ontology():
    return read('ml3')


@pytest.fixture(scope='module')
def finance():
    return read('finance')


@pytest.fixture(scope='module')
def unseen():
    return read('unseen')


@pytest.mark.parametrize('key', list(FILES))
def test_turtle_files_parse(key):
    assert len(read(key)) > 15


@pytest.mark.parametrize('path', [COMPETENCIES, SOURCES])
def test_json_files_parse(path):
    assert json.loads(path.read_text(encoding='utf-8'))


def test_one_new_class_no_instances(ontology):
    assert set(ontology.subjects(RDF.type, OWL.Class)) == {E.LearningValidationPlan}
    assert (E.LearningValidationPlan, RDFS.subClassOf, E.InformationContent) in ontology
    assert not list(ontology.subjects(RDF.type, OWL.NamedIndividual))


def test_exact_eight_object_properties_no_datatypes(ontology):
    assert set(ontology.subjects(RDF.type, OWL.ObjectProperty)) == {E[p] for p in PROPERTIES}
    assert not list(ontology.subjects(RDF.type, OWL.DatatypeProperty))


@pytest.mark.parametrize('name', list(PROPERTIES))
def test_reused_semantics_property_contracts(ontology, name):
    domain, rng = PROPERTIES[name]
    p = E[name]
    assert (p, RDFS.domain, domain) in ontology
    assert (p, RDFS.range, rng) in ontology
    assert (p, RDFS.label, None) in ontology
    assert (p, RDFS.comment, None) in ontology


def test_imports_only_ml2(ontology):
    assert set(ontology.subjects(RDF.type, OWL.Ontology)) == {ONTOLOGY}
    assert set(ontology.objects(ONTOLOGY, OWL.imports)) == {PARENT}
    assert (ONTOLOGY, OWL.versionIRI,
            E['ontology/domains/machine-learning-validation/0.1.0-alpha.1']) in ontology


def test_existing_ml_vocabulary_unmodified_and_no_duplicate_terms(ontology):
    old = read('ml1') + read('ml2')  # rdflib Graph union, not OWL inference
    for kind in [OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty]:
        assert not set(ontology.subjects(RDF.type, kind)) & set(old.subjects(RDF.type, kind))
    assert (E.MachineLearningActivity, RDFS.subClassOf, E.Occurrence) in old
    assert (E.LearningTaskSpecification, RDFS.subClassOf, E.InformationContent) in old


@pytest.mark.parametrize('predicate', [OWL.disjointWith, OWL.sameAs,
    OWL.equivalentClass, OWL.equivalentProperty, OWL.oneOf, OWL.hasKey,
    OWL.propertyChainAxiom, OWL.cardinality, OWL.maxCardinality,
    OWL.minCardinality])
def test_no_premature_closed_world_constraints(ontology, predicate):
    assert not list(ontology.triples((None, predicate, None)))


def test_no_algorithm_specific_or_exhaustive_taxonomy(ontology):
    for term in ('PurgedKFold', 'Embargo', 'RollingWindow', 'FinancialReturn',
                 'BacktestSuccess', 'LeakedSample', 'TrainTestSplit'):
        assert not list(ontology.triples((E[term], None, None)))


def test_two_optional_warning_shapes_only():
    shapes = read('shapes')
    assert set(shapes.subjects(RDF.type, SH.NodeShape)) == {
        E.ML3ValidationDesignReview, E.ML3TemporalEvidenceReview}
    assert all((shape, SH.severity, SH.Warning) in shapes
               for shape in shapes.subjects(RDF.type, SH.NodeShape))
    assert not list(shapes.triples((None, SH.closed, None)))
    assert not list(shapes.triples((None, SH.minCount, None)))
    assert not list(shapes.triples((None, SH.maxCount, None)))
    assert not list(shapes.triples((None, SH.rule, None)))
    assert not list(shapes.triples((None, SH['in'], None)))
    assert len(list(shapes.subject_objects(SH.property))) == 8
    assert len(list(shapes.subject_objects(SH.sparql))) == 3


def test_review_queries_do_not_assert_truth_or_force_a_leakage_type():
    shapes = read('shapes')
    for query in queries().values():
        assert 'SELECT $this' in query
        assert 'INSERT' not in query
        assert 'CONSTRUCT' not in query
    assert not list(shapes.triples((None, SH.targetClass, E.StatisticalDataset)))
    assert (E.LearningValidationPlan, RDF.type, OWL.Class) not in shapes


def test_plan_is_not_model_activity_by_bounded_inference(ontology, finance):
    # The candidate is deliberately untyped to test actual domain entailment.
    data = Graph()
    data.add((F.newPlan, E.validationTask, F.creditTask))
    closure = bounded_typing(data, ontology)
    assert (F.newPlan, RDF.type, E.LearningValidationPlan) in closure
    assert (F.newPlan, RDF.type, E.InformationContent) in closure
    assert (F.creditTask, RDF.type, E.LearningTaskSpecification) in closure
    # Not a claim of OWL non-entailment under arbitrary unknown extensions.
    assert (F.newPlan, RDF.type, E.MachineLearningActivity) not in closure


@pytest.mark.parametrize('name', list(PROPERTIES))
def test_property_infers_expected_range(ontology, name):
    data = Graph()
    data.add((F.proposed, E[name], F.object))
    result = bounded_typing(data, ontology)
    assert (F.proposed, RDF.type, E.LearningValidationPlan) in result
    assert (F.object, RDF.type, PROPERTIES[name][1]) in result


def test_financial_plan_connects_task_dataset_and_evaluation(finance):
    q = '''PREFIX e: <https://w3id.org/effo/>
        SELECT ?task ?training ?test ?evaluation WHERE {
          ?plan e:validationTask ?task ; e:validationTrainingData ?training ;
                e:validationAssessmentData ?test ; e:validationEvaluation ?evaluation .
          ?evaluation e:statisticalEvaluationDataset ?test .
        }'''
    rows = set(map(tuple, finance.query(q, initBindings={'plan': F.cleanPlan})))
    assert rows == {(F.creditTask, F.training2019, F.test2020, F.publishedEvaluation)}


def test_two_competing_evaluations_retain_distinct_assumptions_and_sources(finance):
    q = '''PREFIX e: <https://w3id.org/effo/>
      SELECT ?plan ?assumption ?assertion ?source WHERE {
        ?plan e:validationAssumption ?assumption ; e:validationEvaluation ?evaluation .
        ?evaluation e:statisticalEvaluationConclusionRecord ?assertion .
        ?assertion e:hasProvenance/e:sourceVersion ?source .
      }'''
    rows = set(map(tuple, finance.query(q)))
    assert (F.cleanPlan, F.asOfAssumption, F.positiveAssessment, F.paperV1) in rows
    assert (F.alternativePlan, F.retrospectiveCondition, F.negativeAssessment, F.paperV2) in rows
    assert F.paperV1 != F.paperV2


def test_asserted_scientific_report_does_not_reify_as_truth(finance):
    assert (F.positiveAssessment, E.assertsContent, F.reportedImprovement) in finance
    assert (F.negativeAssessment, E.supersedes, F.positiveAssessment) in finance
    assert (F.reportedImprovement, RDF.type, E.RealisedOutcomeRecord) not in finance
    assert (F.cleanPlan, E.learningOutput, None) not in finance
    assert (F.cleanPlan, RDF.type, E.MachineLearningActivity) not in finance


@pytest.mark.parametrize('plan,expected', [
    (F.cleanPlan, set()),
    (F.coupledPlan, {'dependence'}),
    (F.futurePlan, {'availability', 'horizon'}),
    (F.differentAudiencePlan, {'horizon'}),
    (F.unknownPlan, set()),
    (F.civilPlan, set()),
    (F.alternativePlan, set()),
])
def test_financial_review_flags_only_explicitly_evidenced_conditions(finance, plan, expected):
    assert warning_keys(finance, plan) == expected


def test_planned_training_and_assessment_are_not_automatically_disjoint(finance):
    assert (F.derivedAssessment, E.statisticalDatasetDerivedFrom, F.intermediateSet) in finance
    assert 'dependence' in warning_keys(finance, F.coupledPlan)
    assert (F.coupledPlan, E.assessmentConclusion, E.Challenges) not in finance
    assert (F.coupledPlan, RDF.type, E.LeakedValidationPlan) not in finance


def test_no_false_dependence_without_recorded_edges(finance):
    altered = clone(finance)
    altered.remove((F.intermediateSet, E.statisticalDatasetDerivedFrom, F.training2019))
    assert 'dependence' not in warning_keys(altered, F.coupledPlan)
    assert 'dependence' in warning_keys(finance, F.coupledPlan)


def test_source_availability_needs_evidenced_audience(finance):
    rows = warnings(finance, F.futurePlan)['availability']
    assert len(rows) == 1
    assert next(iter(rows))[1] == F.lateSource
    assert not warnings(finance, F.differentAudiencePlan)['availability']


def test_source_availability_not_equal_to_observation_time(finance):
    assert (F.historySource, E.hasAvailability, F.historyAvailability) in finance
    assert (F.historyAvailability, E.availabilityTime, F.beforeCutoff) in finance
    assert not list(finance.triples((F.historySource, E.observationTime, None)))
    assert not warnings(finance, F.cleanPlan)['availability']


def test_challenging_date_order_does_not_require_dedicated_method(finance):
    changed = clone(finance)
    changed.remove((F.afterPoint, E.endpointValue,
                    Literal('2020-03-05T13:00:00Z', datatype=XSD.dateTime)))
    changed.add((F.afterPoint, E.endpointValue,
                 Literal('2020-02-25T13:00:00Z', datatype=XSD.dateTime)))
    assert 'availability' not in warning_keys(changed, F.futurePlan)
    assert 'horizon' in warning_keys(changed, F.futurePlan)


def test_time_comparison_requires_explicit_exact_offsetinstant(finance):
    altered = clone(finance)
    altered.remove((F.afterPoint, E.endpointMode, E.Exact))
    assert not warnings(altered, F.futurePlan)['availability']
    altered = clone(finance)
    altered.remove((F.decisionCutoff, E.temporalDomain, E.OffsetInstant))
    assert not warnings(altered, F.futurePlan)['availability']
    assert not warnings(altered, F.futurePlan)['horizon']


def test_label_horizon_different_from_release_or_publication(finance):
    assert (F.lateOutcomeLabel, E.referencePeriod, F.lateHorizon) in finance
    assert 'horizon' in warning_keys(finance, F.futurePlan)
    altered = clone(finance)
    altered.remove((F.lateOutcomeLabel, E.referencePeriod, F.lateHorizon))
    assert 'horizon' not in warning_keys(altered, F.futurePlan)
    assert 'availability' in warning_keys(altered, F.futurePlan)


def test_no_warning_when_evidence_missing_means_unknown_not_safe(finance):
    assert warning_keys(finance, F.unknownPlan) == set()
    assert not list(finance.objects(F.unknownTrain, E.statisticalDatasetSource))
    assert (F.unknownPlan, E.assessmentConclusion, E.Supports) not in finance


def test_unseen_case_uses_same_graph_queries_and_vocab(unseen):
    assert warning_keys(unseen, U.fieldPlan) == set()
    assert warning_keys(unseen, U.dependentPlan) == {'dependence'}
    assert warning_keys(unseen, U.novelPlan) == set()
    assert (U.novelPlan, E.validationMethod, U.novelMethod) in unseen
    for forbidden in (E.FinancialInstrument, E.FinancialDebtObligation, E.PaymentActivity):
        assert not list(unseen.subjects(RDF.type, forbidden))


def test_unseen_scientific_source_revisions_and_evidence_separated(unseen):
    assert (U.amendedResult, E.supersedes, U.reportedResult) in unseen
    assert (U.reportedResult, E.assertsContent, U.effectivenessClaim) in unseen
    assert (U.amendedResult, E.assertsContent, U.qualifiedClaim) in unseen
    assert U.effectivenessClaim != U.qualifiedClaim
    assert (U.fieldPlan, RDF.type, E.MachineLearningActivity) not in unseen


def test_novel_validation_study_can_omit_every_optional_link_except_method(unseen):
    assert set(unseen.predicates(U.novelPlan)) == {
        RDF.type, E.validationTask, E.validationMethod, E.validationAssumption,
        E.validationTrainingData, E.validationAssessmentData}
    assert (U.fieldStream, RDF.type, E.Entity) in unseen
    assert (U.simulationEnvironment, RDF.type, E.Entity) in unseen


def test_warning_queries_do_not_modify_input_graph(finance):
    before = set(finance)
    for p in [F.cleanPlan, F.coupledPlan, F.futurePlan]:
        warning_keys(finance, p)
    assert set(finance) == before


def test_source_map_covers_all_eight_attached_references():
    source_map = json.loads(SOURCES.read_text(encoding='utf-8'))
    ids = {row['id'] for row in source_map['references']}
    assert ids == {'GYORFI_2012', 'LOPEZ_DE_PRADO_2018',
                   'CAPPONI_LEHALLE_2023', 'LAI_XING_2025',
                   'DIXON_HALPERIN_BILOKON_2020', 'LIU_2023',
                   'NAGEL', 'GODFREY_SMITH'}
    assert all(row['located_section'] and row['supports'] and row['does_not_justify']
               and row['competencies'] for row in source_map['references'])
    assert source_map['phase'] == 'ML3'


def test_competencies_all_have_tests_sources_and_unique_ids():
    spec = json.loads(COMPETENCIES.read_text(encoding='utf-8'))
    source_map = json.loads(SOURCES.read_text(encoding='utf-8'))
    cqs = spec['competency_questions']
    assert spec['phase'] == 'ML3'
    assert len(cqs) >= 28
    ids = {row['id'] for row in cqs}
    assert len(ids) == len(cqs)
    sources = {row['id'] for row in source_map['references']}
    test_source = Path(__file__).read_text(encoding='utf-8')
    assert all(row['question'] and row['test'] in test_source
               and set(row['references']) <= sources for row in cqs)
    assert all(row['id'] in ids for ref in source_map['references']
               for row in [{'id': c} for c in ref['competencies']])


def test_full_repo_import_closure_and_no_vocab_collision():
    if not (ROOT/'ontology/foundations/context.ttl').exists():
        pytest.skip('Full repository not present in local staging')
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    ml1 = str(E['ontology/domains/machine-learning-activities'])
    ml2 = str(PARENT)
    ml3 = str(ONTOLOGY)
    closure = lambda *roots: {x['iri'] for x in plan(modules, roots)}
    assert closure(ml2) == closure(ml1) | {ml2}
    assert closure(ml3) == closure(ml2) | {ml3}
    assert ml3 not in closure(ml2)
    assert ml2 not in closure(ml1)
    # Both older statistical modules remain standalone-importable even when
    # ML1 legitimately uses them as dependencies.
    data = str(E['ontology/domains/statistical-data'])
    estimation = str(E['ontology/domains/statistical-estimation'])
    evaluation = str(E['ontology/domains/statistical-evaluation'])
    base = str(E['ontology/effo'])
    assert {estimation, evaluation} <= closure(ml1)
    assert modules[estimation]['imports'] == [data]
    assert modules[evaluation]['imports'] == [base]
    assert closure(estimation) == closure(data) | {estimation}
    assert len(closure(estimation)) == 7
    assert closure(evaluation) == closure(base) | {evaluation}
    assert len(closure(evaluation)) == 6
    terms = {s for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
             for s in ontology_terms(read('ml3'), kind)}
    for iri, entry in modules.items():
        if iri != ml3:
            graph = Graph().parse(ROOT/entry['path'], format='turtle')
            for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
                assert not terms & ontology_terms(graph, kind), iri


def ontology_terms(g, kind):
    return set(g.subjects(RDF.type, kind))


def test_reused_terms_exist_in_full_repo():
    if not (ROOT/'ontology/foundations/context.ttl').exists():
        pytest.skip('Full repository not present in local staging')
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    g = Graph()
    for entry in plan(modules, [str(ONTOLOGY)]):
        g.parse(ROOT/entry['path'], format='turtle')
    for name, (domain, rng) in PROPERTIES.items():
        assert (domain, RDF.type, OWL.Class) in g
        assert (rng, RDF.type, OWL.Class) in g
    for p in ('statisticalDatasetDerivedFrom','statisticalDatasetSource','statisticalDatasetDatum',
              'hasAvailability','availabilityTime','audience','referencePeriod',
              'startEndpoint','endEndpoint','endpointMode','endpointValue',
              'temporalDomain','temporalKind','assertsContent','supersedes'):
        assert (E[p], RDF.type, OWL.ObjectProperty) in g or (
            E[p], RDF.type, OWL.DatatypeProperty) in g, p



def test_ml1_ml2_foundation_validator_repairs_keep_e3_e6_evidence_contracts():
    java = (ROOT/'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java').read_text(encoding='utf-8')
    python = (ROOT/'tests/test_specialised_reasoning_closure.py').read_text(encoding='utf-8')
    for label in ('E3: statistical estimation head and data dependency',
                  'E6: independent statistical evaluation head',
                  'E3: independent statistical import closures',
                  'E6: independent six-document evaluation closure'):
        assert label in java
    assert 'heads.remove(estimationIRI) &&' not in java
    assert 'heads.remove(evaluationIRI)' in java
    assert 'documents.containsKey(evaluationIRI) && heads.remove(evaluationIRI)' not in java
    for text in ('assert len(estimation) == 7', 'assert len(evaluation) == 6'):
        assert text in python
    # Test the independent closures themselves. Comparing the literal source of
    # a global-head set is brittle when another domain legitimately imports E5
    # or a standalone support module.
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    for iri, count in (
        ('https://w3id.org/effo/ontology/domains/statistical-estimation', 7),
        ('https://w3id.org/effo/ontology/domains/statistical-evaluation', 6),
    ):
        assert len(plan(modules, [iri])) == count


def test_optional_pyshacl_review_reports_warnings_without_falsity(finance, unseen):
    pyshacl = pytest.importorskip('pyshacl', reason='Optional full SHACL engine unavailable')
    from rdflib import BNode
    for case, subjects in [(finance, (F.coupledPlan, F.futurePlan)),
                           (unseen, (U.dependentPlan,))]:
        conforms, report_graph, report_text = pyshacl.validate(
            case, shacl_graph=read('shapes'), inference='none',
            advanced=True, allow_warnings=True, meta_shacl=False)
        assert conforms, report_text
        results = set(report_graph.subjects(RDF.type, SH.ValidationResult))
        assert results, report_text
        assert all((item, SH.resultSeverity, SH.Warning) in report_graph for item in results)
        flagged = {x for result in results for x in report_graph.objects(result, SH.focusNode)}
        assert set(subjects) <= flagged
