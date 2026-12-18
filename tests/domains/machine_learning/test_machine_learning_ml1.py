"""ML1: source-led, minimal, open-world machine-learning ontology competencies.

Fixtures are synthetic research examples, never production facts or textbook claims.
RDF retrieval and bounded RDFS typing are not presented as complete OWL reasoning.
Optional SHACL is reviewed rather than adopted as default mandatory completeness.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, URIRef, Variable
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:ml1:finance:')
N = Namespace('urn:effo:ml1:unseen:')
MODULE = ROOT / 'ontology/domains/machine-learning/learning-activity.ttl'
SHAPES = ROOT / 'constraints/domains/machine-learning/learning-review.ttl'
FINANCE = ROOT / 'tests/fixtures/domains/machine-learning/ml1_learning_cases.ttl'
NOVEL = ROOT / 'tests/fixtures/domains/machine-learning/ml1_unseen_cross_domain.ttl'
REFERENCE = ROOT / 'docs/specifications/domains/machine-learning-reference-register.json'
COMPETENCE = ROOT / 'docs/specifications/domains/machine-learning-ml1-competencies.json'
ONTOLOGY = E['ontology/domains/machine-learning-activities']
IMPORTED = {E['ontology/domains/statistical-estimation'],
            E['ontology/domains/statistical-evaluation']}
NEW_CLASS = E.MachineLearningActivity
PROPERTIES = {
    'learningProcedure': E.InformationContent,
    'learningInput': E.Entity,
    'learningOutput': E.InformationContent,
    'learningObjective': E.InformationContent,
    'learningCondition': E.Proposition,
    'learningEvaluation': E.StatisticalEvaluation,
}


def read(path):
    return Graph().parse(path, format='turtle')


def query(g, text, **bindings):
    prefix = 'PREFIX e: <https://w3id.org/effo/>\n'
    return set(map(tuple, g.query(prefix + text, initBindings=bindings)))


def review_findings(g, shape, focus):
    shapes = read(SHAPES)
    results = []
    for node in shapes.objects(shape, SH.sparql):
        sql = list(shapes.objects(node, SH.select))
        assert len(sql) == 1
        for row in g.query(str(sql[0]), initBindings={Variable('this'): focus}):
            results.append((node, tuple(row)))
    return results


def simple_rdfs_types(graph, schema):
    """Only domain/range + named-subclass typing, without OWL identity claims."""
    g = Graph()
    g += graph
    g += schema
    added = True
    while added:
        before = len(g)
        for s, p, o in list(g):
            for d in schema.objects(p, RDFS.domain):
                g.add((s, RDF.type, d))
            if isinstance(o, URIRef):
                for r in schema.objects(p, RDFS.range):
                    g.add((o, RDF.type, r))
            if p == RDF.type:
                for sup in schema.objects(o, RDFS.subClassOf):
                    g.add((s, RDF.type, sup))
        added = len(g) > before
    return g


@pytest.fixture(scope='module')
def schema(): return read(MODULE)


@pytest.fixture(scope='module')
def finance(): return read(FINANCE)


@pytest.fixture(scope='module')
def novel(): return read(NOVEL)


@pytest.mark.parametrize('file', [MODULE, SHAPES, FINANCE, NOVEL])
def test_all_turtle_parse(file):
    assert len(read(file)) > 20


@pytest.mark.parametrize('file', [REFERENCE, COMPETENCE])
def test_json_files_parse(file):
    assert json.loads(file.read_text(encoding='utf8'))


def test_single_new_canonical_class(schema):
    assert set(schema.subjects(RDF.type, OWL.Class)) == {NEW_CLASS}
    assert (NEW_CLASS, RDFS.subClassOf, E.Occurrence) in schema


def test_only_six_generic_object_properties(schema):
    assert set(schema.subjects(RDF.type, OWL.ObjectProperty)) == {E[x] for x in PROPERTIES}
    assert not list(schema.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))


def test_property_contracts(schema):
    for prop, rng in PROPERTIES.items():
        name = E[prop]
        assert set(schema.objects(name, RDFS.domain)) == {NEW_CLASS}
        assert set(schema.objects(name, RDFS.range)) == {rng}
        assert (name, RDFS.comment, None) in schema
        assert (name, RDFS.label, None) in schema


def test_no_closed_world_or_identity_axioms(schema):
    for forbidden in (OWL.equivalentClass, OWL.sameAs, OWL.hasKey,
                      OWL.cardinality, OWL.maxCardinality,
                      OWL.minCardinality, OWL.propertyChainAxiom,
                      OWL.oneOf, OWL.disjointWith):
        assert not list(schema.triples((None, forbidden, None))), forbidden


def test_imports_are_selective(schema):
    assert set(schema.subjects(RDF.type, OWL.Ontology)) == {ONTOLOGY}
    assert set(schema.objects(ONTOLOGY, OWL.imports)) == IMPORTED
    assert (ONTOLOGY, OWL.versionIRI, E['ontology/domains/machine-learning-activities/0.1.0-alpha.2']) in schema


def test_schema_is_instance_free(schema):
    assert not list(schema.subjects(RDF.type, NEW_CLASS))
    assert not list(schema.subjects(RDF.type, E.MarketTrade))
    assert not list(schema.subjects(RDF.type, E.StatisticalDataset))


def test_explicit_learning_pipeline(finance):
    expected = {(F.forecastingRun, F.trainData, F.forecastSpecification, F.heldoutReview)}
    assert query(finance, '''SELECT ?run ?training ?output ?evaluation WHERE {
        ?run e:learningInput ?training ; e:learningOutput ?output ;
             e:learningEvaluation ?evaluation .
    }''', run=F.forecastingRun) == expected


def test_training_and_evaluation_sources_are_retrievable(finance):
    assert query(finance, '''SELECT ?trainingSource ?reviewSource WHERE {
      ?run e:learningInput/e:statisticalDatasetSource ?trainingSource ;
           e:learningEvaluation/e:statisticalEvaluationDataset/e:statisticalDatasetSource ?reviewSource .
    }''', run=F.forecastingRun) == {(F.trainSource, F.laterSource)}


def test_learned_specification_can_be_applied_without_conflating_run_and_result(finance):
    assert (F.forecastingRun, E.learningOutput, F.forecastSpecification) in finance
    assert (F.forecastApplication, E.usesSpecification, F.forecastSpecification) in finance
    assert (F.forecastResult, E.resultSpecification, F.forecastSpecification) in finance
    assert (F.forecastResult, E.resultContent, F.forecastPrediction) in finance
    assert len({F.forecastingRun, F.forecastApplication, F.forecastResult,
                F.forecastSpecification, F.forecastPrediction}) == 5
    assert (F.forecastPrediction, RDF.type, E.Proposition) in finance


def test_training_and_evaluation_are_distinct_records(finance):
    assert len({F.forecastingRun, F.trainData, F.heldoutData,
                F.forecastSpecification, F.heldoutReview, F.reviewClaim}) == 6
    assert (F.forecastingRun, RDF.type, E.MachineLearningActivity) in finance
    assert (F.heldoutReview, RDF.type, E.StatisticalEvaluation) in finance
    assert (F.forecastSpecification, RDF.type, E.StatisticalModelSpecification) in finance


def test_evaluation_criterion_and_baseline(finance):
    assert query(finance, '''SELECT ?metric ?reference ?condition WHERE {
       ?eval e:statisticalEvaluationCriterion ?metric ; e:statisticalEvaluationReference ?reference ;
             e:statisticalEvaluationCondition ?condition .
    }''', eval=F.heldoutReview) == {(F.forecastMetric, F.baselineSpecification,
                                    F.stabilityAssumption)}


def test_competing_evaluations_are_distinct(finance):
    assert set(finance.subjects(E.assessmentTarget, F.forecastSpecification)) == {
        F.heldoutReview, F.alternateReview}
    assert not list(finance.triples((None, OWL.sameAs, None)))


def test_claim_provenance_is_source_qualified(finance):
    assert query(finance, '''SELECT ?claim ?source WHERE {
       ?evaluation e:statisticalEvaluationConclusionRecord ?record .
       ?record e:assertsContent ?claim ; e:hasProvenance/e:sourceVersion ?source .
    }''', evaluation=F.heldoutReview) == {(F.claimedAdvantage, F.reviewSource)}


def test_claim_does_not_assert_observed_model_superiority(finance):
    assert (F.claimedAdvantage, RDF.type, E.Proposition) in finance
    assert (F.reviewClaim, E.assertsContent, F.claimedAdvantage) in finance
    assert (F.forecastingRun, RDF.type, E.PaymentActivity) not in finance
    assert (F.forecastingRun, RDF.type, E.ModelSpecification) not in finance


def test_financial_fixture_does_not_introduce_canonical_instances(finance):
    assert not list(finance.subjects(RDF.type, OWL.Ontology))
    assert not list(finance.subjects(RDF.type, OWL.NamedIndividual))
    assert not any(str(s).startswith('https://w3id.org/effo/') and
                   (s, RDF.type, E.MachineLearningActivity) in finance for s in finance.subjects())


def test_untrained_model_is_valid_without_training(finance):
    assert (F.untrainedCandidate, RDF.type, E.ModelSpecification) in finance
    assert not list(finance.subjects(E.learningOutput, F.untrainedCandidate))


def test_unseen_algorithm_family_can_be_local(finance):
    assert (F.UnseenPredictiveProcedure, RDFS.subClassOf, E.AssessmentMethod) in finance
    assert (F.newProcedure, RDF.type, F.UnseenPredictiveProcedure) in finance
    assert not list(read(MODULE).subjects(RDF.type, F.UnseenPredictiveProcedure))


def test_rdfs_subclass_entailment_on_unseen_activity(novel, schema):
    closure = simple_rdfs_types(novel, schema)
    assert (N.surveyLearning, RDF.type, E.Occurrence) in closure
    assert (N.representationLearning, RDF.type, E.Occurrence) in closure


def test_rdfs_domain_and_range_on_untyped_new_case(schema):
    new = Graph()
    node = URIRef('urn:effo:ml1:novel:learning')
    output = URIRef('urn:effo:ml1:novel:policy')
    new.add((node, E.learningOutput, output))
    closure = simple_rdfs_types(new, schema)
    assert (node, RDF.type, E.MachineLearningActivity) in closure
    assert (node, RDF.type, E.Occurrence) in closure
    assert (output, RDF.type, E.InformationContent) in closure
    assert (output, RDF.type, E.ModelSpecification) not in closure


def test_unfamiliar_nonfinancial_model_and_data(novel):
    assert (N.surveyLearning, E.learningOutput, N.habitatModel) in novel
    assert (N.surveyLearning, E.learningInput, N.simulationEnvironment) in novel
    assert (N.simulationEnvironment, RDF.type, E.Entity) in novel
    assert (N.surveyEvaluation, E.statisticalEvaluationDataset, N.heldoutObservations) in novel


def test_nonfinancial_learning_output_need_not_be_model(novel, schema):
    closure = simple_rdfs_types(novel, schema)
    assert (N.learnedRepresentation, RDF.type, E.InformationContent) in closure
    assert (N.learnedRepresentation, RDF.type, E.ModelSpecification) not in closure


def test_unseen_multiple_inputs_and_no_mandatory_labelling(novel, schema):
    assert set(novel.objects(N.surveyLearning, E.learningInput)) == {
        N.historicalObservations, N.simulationEnvironment}
    assert not list(schema.triples((None, OWL.someValuesFrom, None)))
    assert not list(schema.triples((None, OWL.allValuesFrom, None)))


def test_nonfinancial_research_claims_are_versioned(novel):
    assert query(novel, '''SELECT ?claim ?source WHERE {
        ?record e:assertsContent ?claim ; e:hasProvenance/e:sourceVersion ?source .
    }''', record=N.newClaimRecord) == {(N.ecologicalClaim, N.paperVersionOne)}
    assert (N.revisedClaimRecord, E.supersedes, N.newClaimRecord) in novel
    assert (N.ecologicalClaim, RDF.type, E.Proposition) in novel


def test_evidence_assessment_does_not_overwrite_claim(novel):
    assert (N.evidenceAssessment, E.assessmentConclusion, E.Inconclusive) in novel
    assert (N.evidenceAssessment, E.hasEvidence, N.evaluationEvidence) in novel
    assert (N.newClaimRecord, E.assertsContent, N.ecologicalClaim) in novel
    assert (N.revisedClaimRecord, E.assertsContent, N.revisedEcologicalClaim) in novel
    assert N.ecologicalClaim != N.revisedEcologicalClaim


def test_finance_clean_holdout_does_not_trigger_review(finance):
    assert review_findings(finance, E.ML1LearningReview, F.forecastingRun) == []


def test_lineage_and_shared_source_both_require_review(finance):
    findings = review_findings(finance, E.ML1LearningReview, F.reusedDataRun)
    assert len(findings) == 2  # exactly two independent review concerns


def test_remove_lineage_but_keep_shared_source(finance):
    copy = Graph(); copy += finance
    copy.remove((F.derivedData, E.statisticalDatasetDerivedFrom, F.originalData))
    assert len(review_findings(copy, E.ML1LearningReview, F.reusedDataRun)) == 1


def test_remove_shared_source_but_keep_lineage(finance):
    copy = Graph(); copy += finance
    copy.remove((F.derivedData, E.statisticalDatasetSource, F.sharedSource))
    assert len(review_findings(copy, E.ML1LearningReview, F.reusedDataRun)) == 1


def test_review_is_read_only(finance):
    before = set(finance)
    review_findings(finance, E.ML1LearningReview, F.reusedDataRun)
    assert set(finance) == before


def test_review_warning_not_asserted_invalidity(finance):
    assert not list(finance.triples((F.reusedDataRun, E.assessmentConclusion, None)))
    assert (F.reusedReview, RDF.type, E.StatisticalEvaluation) in finance
    assert (F.reusedDataRun, RDF.type, E.MachineLearningActivity) in finance


def test_optional_review_shapes_are_open():
    g = read(SHAPES)
    assert set(g.subjects(RDF.type, SH.NodeShape)) == {
        E.ML1LearningReview, E.ML1EvaluationReview}
    for forbidden in (SH.closed, SH.minCount, SH.maxCount, SH['in'], SH.rule):
        assert not list(g.triples((None, forbidden, None))), forbidden
    assert len(list(g.objects(E.ML1LearningReview, SH.sparql))) == 2
    for q in g.objects(E.ML1LearningReview, SH.sparql):
        assert (q, SH.severity, SH.Warning) in g


def test_optional_review_property_count():
    g = read(SHAPES)
    assert len(list(g.objects(E.ML1LearningReview, SH.property))) == 6
    assert len(list(g.objects(E.ML1EvaluationReview, SH.property))) == 5


def test_optional_pyshacl_execution_when_available(finance):
    pyshacl = pytest.importorskip('pyshacl')
    conforms, result_graph, result_text = pyshacl.validate(
        data_graph=finance,
        shacl_graph=read(SHAPES),
        inference='none',
        advanced=True,
        allow_warnings=True,
        meta_shacl=False,
    )
    assert conforms, result_text
    assert len(list(result_graph.subjects(RDF.type, SH.ValidationResult))) >= 2


def test_opt_in_not_in_production_ontology(schema):
    assert not list(schema.triples((None, RDF.type, SH.NodeShape)))
    assert not list(schema.triples((None, SH.targetClass, None)))


def test_reference_register_contains_all_six_uploaded_books_and_two_philosophy_works():
    content = json.loads(REFERENCE.read_text(encoding='utf8'))
    ids = [x['id'] for x in content['references']]
    assert len(ids) == len(set(ids)) == 8
    assert 'NAGEL' in ids and 'GODFREY_SMITH' in ids
    assert {x['id'] for x in content['references'] if x['id'] not in {'NAGEL','GODFREY_SMITH'}} == {
        'GYORFI_2012', 'LOPEZ_DE_PRADO_2018', 'CAPPONI_LEHALLE_2023',
        'LAI_XING_2025', 'DIXON_HALPERIN_BILOKON_2020', 'LIU_2023'}
    assert all(x['ml1_sections'] and x['ml1_role'] and x['later_revisit']
               for x in content['references'])


def test_staged_reference_review_is_an_explicit_future_obligation():
    content = json.loads(REFERENCE.read_text(encoding='utf8'))
    assert [x['id'] for x in content['planned_stages']] == [f'ML{x}' for x in range(1,8)]
    assert content['planned_stages'][0]['status'] == 'implemented-in-package'
    assert all(x['status'] for x in content['planned_stages'][1:])
    assert 'revisit' in content['future_stage_reference_clause'].lower()


def test_competencies_are_unique_and_accountable():
    content = json.loads(COMPETENCE.read_text(encoding='utf8'))
    ids = [q['id'] for q in content['competencies']]
    assert ids == [f'ML1-Q{i:02d}' for i in range(1,33)]
    assert len(set(ids)) == 32
    refs = {x['id'] for x in json.loads(REFERENCE.read_text(encoding='utf8'))['references']}
    assert all(q['primary_reference'] in refs for q in content['competencies'])
    assert set(q['test_kind'] for q in content['competencies']) >= {
        'rdfs','retrieval','generalisation','open-world-guard','review'}


def test_reuse_contract_and_absence_of_unjustified_new_owl_features():
    spec = json.loads(COMPETENCE.read_text(encoding='utf8'))
    assert spec['new_class_names'] == ['MachineLearningActivity']
    assert set(spec['new_object_property_names']) == set(PROPERTIES)
    assert spec['production_named_individual_count'] == 0


def test_local_module_imports_against_real_repository_when_available():
    if not (ROOT / 'scripts/inspect_ontology_modules.py').exists():
        pytest.skip('Full repository not in local staging tree: GitHub Actions will run')
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    closure = {x['iri'] for x in plan(modules, [str(ONTOLOGY)])}
    assert str(ONTOLOGY) in closure
    assert {str(x) for x in IMPORTED} <= closure
    assert len(closure) == len(set(closure))
    assert str(E['ontology/domains/financial-network-clearing']) not in closure
    assert str(E['ontology/profiles/effo-accounting']) not in closure
    for name in ('MachineLearningActivity', 'learningProcedure', 'learningInput',
                 'learningOutput', 'learningObjective','learningCondition','learningEvaluation'):
        ident = E[name]
        owners = []
        for iri, entry in modules.items():
            g = read(ROOT / entry['path'])
            if (ident, RDF.type, OWL.Class) in g or (ident, RDF.type, OWL.ObjectProperty) in g:
                owners.append(iri)
        assert owners == [str(ONTOLOGY)], (name, owners)


def test_all_declared_reused_classes_resolve_in_real_ontology_when_available():
    if not (ROOT / 'scripts/inspect_ontology_modules.py').exists():
        pytest.skip('Full repository not in local staging tree: GitHub Actions will run')
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    graph = Graph()
    for entry in plan(modules, [str(ONTOLOGY)]):
        graph.parse(ROOT / entry['path'], format='turtle')
    for term in (E.Occurrence, E.Entity, E.InformationContent, E.Proposition,
                 E.StatisticalEvaluation, E.StatisticalDataset, E.StatisticalModelSpecification):
        assert (term, RDF.type, OWL.Class) in graph, term
    assert (E.StatisticalEvaluation, RDFS.subClassOf, E.EvidenceAssessment) in graph


def test_reference_policy_does_not_rename_existing_roadmap():
    assert 'machine-learning-economics-finance' == json.loads(REFERENCE.read_text(encoding='utf8'))['workstream']
    roadmap = ROOT/'registry/governance/specialised-domain-roadmap-v1.1.json'
    if roadmap.exists():
        data = json.loads(roadmap.read_text(encoding='utf8'))
        assert any(x['id'] == 'machine-learning-economics-finance' for x in data['workstreams'])
