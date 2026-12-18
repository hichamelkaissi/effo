"""ML7: reference-grounded unseen-paper and KG acceptance competencies.

All sources and research are fictional ABox data. Tests distinguish direct RDF
retrieval, bounded RDFS typing, conditional model reasoning and SHACL review.
The absence of world-level event triples is an explicit-data non-projection test,
NOT proof of OWL non-entailment or empirical falsehood.
ML6 is deliberately not treated as complete by this suite.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, Variable
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.scoped_conditional_reasoning import derive_model_results  # noqa: E402

E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:ml7:finance:')
U = Namespace('urn:effo:ml7:unseen:')
A = Namespace('urn:effo:ml7:ambiguous:')
FILES = {
    'finance': 'tests/fixtures/domains/machine-learning/ml7_new_financial_papers.ttl',
    'unseen': 'tests/fixtures/domains/machine-learning/ml7_unseen_field_research.ttl',
    'ambiguous': 'tests/fixtures/domains/machine-learning/ml7_ambiguous_knowledge.ttl',
    'review': 'constraints/domains/machine-learning/unseen-paper-acceptance-review.ttl',
}
COMP = 'docs/specifications/domains/machine-learning-ml7-competencies.json'
SOURCES = 'docs/specifications/domains/machine-learning-ml7-source-map.json'


def load(name):
    return Graph().parse(ROOT / FILES[name], format='turtle')


def clone(g):
    new = Graph()
    new += g
    return new


def rows(g, query, **bindings):
    return {tuple(row) for row in g.query('PREFIX e: <https://w3id.org/effo/>\n' + query, initBindings=bindings)}


def conclusions(g, application):
    results = derive_model_results(g)
    return {claim for result in results.subjects(E.resultApplication, application)
            for claim in results.objects(result, E.resultContent)}


def warnings(g, focus):
    schema = load('review')
    out = []
    for shape in schema.subjects(RDF.type, SH.NodeShape):
        for sparql in schema.objects(shape, SH.sparql):
            text = str(schema.value(sparql, SH.select))
            if rows(g, text, **{'this': focus}):
                out.append(str(schema.value(sparql, SH.message)))
    return out


@pytest.fixture(scope='module')
def finance():
    return load('finance')


@pytest.fixture(scope='module')
def unseen():
    return load('unseen')


@pytest.fixture(scope='module')
def ambiguous():
    return load('ambiguous')


@pytest.mark.parametrize('kind', tuple(FILES))
def test_ml7_turtle_parses(kind):
    assert len(load(kind)) >= 30


@pytest.mark.parametrize('file', (COMP, SOURCES))
def test_ml7_metadata_parses(file):
    doc = json.loads((ROOT / file).read_text())
    assert doc['phase'] == 'ML7'


@pytest.mark.parametrize('kind', ('finance', 'unseen', 'ambiguous'))
def test_fixture_contains_no_canonical_ontology_axioms(kind):
    g = load(kind)
    assert not list(g.subjects(RDF.type, OWL.Ontology))
    assert not list(g.subjects(RDF.type, OWL.Class))
    assert not list(g.subjects(RDF.type, OWL.ObjectProperty))
    assert not list(g.triples((None, OWL.sameAs, None)))


@pytest.mark.parametrize('kind', ('finance', 'unseen', 'ambiguous'))
def test_no_direct_world_facts_synthesised_from_papers(kind):
    g = load(kind)
    for cls in (E.PaymentActivity, E.FinancialLossEvent, E.MarketTransaction):
        assert not list(g.subjects(RDF.type, cls))


@pytest.mark.parametrize('kind,expect', [
    ('finance', F.claim), ('unseen', U.studyClaim), ('ambiguous', A.claim)
])
def test_paper_reports_remain_attributed_records(kind, expect):
    g = load(kind)
    assert set(g.subjects(E.assertsContent, expect))
    assert (expect, RDF.type, E.Proposition) in g
    assert (expect, RDF.type, E.ScientificResult) not in g


def test_two_versions_are_one_work_not_independent_papers(finance):
    assert set(finance.objects(F.paperV1, E.sourceWork)) == {F.workingPaper}
    assert set(finance.objects(F.paperV2, E.sourceWork)) == {F.workingPaper}
    assert F.paperV1 != F.paperV2


def test_truly_distinct_research_work_is_preserved(finance):
    assert (F.replicationV1, E.sourceWork, F.replicationWork) in finance
    assert F.replicationWork != F.workingPaper


def test_old_paper_is_retained_after_revision(finance):
    assert (F.claimRevised, E.supersedes, F.claimOld) in finance
    assert (F.claimOld, E.assertsContent, F.claim) in finance
    assert (F.claimRevised, E.assertsContent, F.claim) in finance


def test_revised_paper_and_independent_replication_disagree(finance):
    assert (F.claimRevised, E.stance, E.Questioned) in finance
    assert (F.claimReplication, E.stance, E.Denied) in finance
    assert (F.claimOld, E.stance, E.Affirmed) in finance


def test_claim_sources_join_through_provenance(finance):
    found = rows(finance, '''SELECT ?record ?source WHERE {
       ?record e:assertsContent ?claim ; e:hasProvenance/e:sourceVersion ?source .
    }''', claim=F.claim)
    assert found == {(F.claimOld, F.paperV1), (F.claimRevised, F.paperV2),
                     (F.claimReplication, F.replicationV1), (F.claimNews, F.newsSource)}


def test_news_report_does_not_imply_independent_confirming_study(finance):
    assert (F.claimNews, E.stance, E.Reported) in finance
    assert (F.newsSource, RDF.type, E.SourceVersion) in finance
    assert not list(finance.objects(F.newsSource, E.sourceWork))


def test_joint_factual_and_model_claim_are_different_types(finance):
    assert F.claim != F.conditionalStress
    assert (F.claim, RDF.type, E.Proposition) in finance
    assert (F.conditionalStress, RDF.type, E.Proposition) in finance


def test_financial_network_to_liquidity_scenario_join(finance):
    assert (F.bankA, F.modelA, F.assumption) in rows(finance, '''
      SELECT ?bank ?model ?condition WHERE {
         ?network e:financialNetworkSnapshotModel ?model ; e:financialNetworkSnapshotMember ?bank .
         ?liquidity e:liquidityScenarioSubject ?bank ; e:liquidityScenarioModel ?model ;
                    e:liquidityScenarioCondition ?condition .
      }''')


def test_financial_network_bilateral_liability_is_not_stress_event(finance):
    assert (F.bankA, F.bankB) in rows(finance, '''SELECT ?debtor ?creditor WHERE {
      ?entry e:financialNetworkLiabilityEntryDebtor ?debtor ; e:financialNetworkLiabilityEntryCreditor ?creditor . }''')
    assert (F.liability, RDF.type, E.FinancialNetworkLiabilityEntry) in finance
    assert (F.liability, RDF.type, E.FinancialLossEvent) not in finance


def test_derivative_valuation_does_not_imply_a_trade(finance):
    assert (F.derivative, F.modelA) in rows(finance, '''SELECT ?instrument ?model WHERE {
      ?valuation e:valueSubject ?instrument ; e:valuationSpecification ?model . }''')
    assert (F.derivative, RDF.type, E.MarketTransaction) not in finance


def test_one_learning_task_uses_network_liquidity_and_derivative(finance):
    assert {F.network, F.liquidityScenario, F.derivativePayoff} <= set(finance.objects(F.task, E.taskInformation))


def test_competing_models_can_share_target_without_identity(finance):
    assert (F.comparison, E.comparisonBaseline, F.modelA) in finance
    assert (F.comparison, E.comparisonTarget, F.modelB) in finance
    assert (F.modelA, OWL.sameAs, F.modelB) not in finance


def test_support_and_challenge_can_coexist_as_assessments(finance):
    assert (F.evaluationA, E.assessmentConclusion, E.Supports) in finance
    assert (F.evaluationB, E.assessmentConclusion, E.Challenges) in finance
    assert (F.evaluationA, E.assessmentTarget, F.modelA) in finance
    assert (F.evaluationB, E.assessmentTarget, F.modelB) in finance


def test_supporting_evidence_source_need_not_match_test_dataset(finance):
    assert (F.sourceEvidence, E.evidenceSource, F.paperV1) in finance
    assert (F.holdout, E.statisticalDatasetSource, F.replicationV1) in finance


def test_new_financial_paper_model_scoped_inference(finance):
    assert conclusions(finance, F.application) == {F.conditionalStress, F.conditionalLiquidity}


def test_wrong_model_blocks_financial_inference(finance):
    assert conclusions(finance, F.wrongApplication) == set()


@pytest.mark.parametrize('removed', (F.networkPremise, F.liquidityPremise))
def test_financial_inference_requires_all_premises(finance, removed):
    g = clone(finance)
    g.remove((F.application, E.applicationPremise, removed))
    assert not conclusions(g, F.application)


def test_financial_inference_requires_exact_context(finance):
    g = clone(finance)
    g.remove((F.application, E.applicationContext, F.caseContext))
    g.add((F.application, E.applicationContext, F.otherContext))
    assert not conclusions(g, F.application)


def test_scoped_results_are_not_unqualified_world_facts(finance):
    out = derive_model_results(finance)
    assert len(out) == 8
    assert set(out.subjects(RDF.type, E.ScientificResult))
    assert not list(out.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(out.subjects(E.hasProvenance, None))
    assert not list(out.subjects(E.assertsContent, None))


def test_inference_does_not_modify_source_graph(finance):
    before = set(finance)
    derive_model_results(finance)
    assert before == set(finance)


def test_inference_deterministic_on_repetition(finance):
    assert set(derive_model_results(finance)) == set(derive_model_results(finance))


def test_unseen_paper_revisions_preserved(unseen):
    assert (U.revision, E.supersedes, U.original) in unseen
    assert (U.original, E.assertsContent, U.studyClaim) in unseen


def test_unseen_different_studies_have_separate_work_iris(unseen):
    assert (U.paperTwo, E.sourceWork, U.studyWork) in unseen
    assert (U.independentPaper, E.sourceWork, U.independentWork) in unseen
    assert U.studyWork != U.independentWork


def test_unseen_model_and_rival_are_not_equated(unseen):
    assert (U.comparison, E.comparisonBaseline, U.modelInitial) in unseen
    assert (U.comparison, E.comparisonTarget, U.modelRival) in unseen


def test_unseen_cause_is_not_established_by_observation(unseen):
    assert (U.stableSensorAssumption, RDF.type, E.Proposition) in unseen
    assert (U.defeater, E.defeaterTargetAssessment, U.evaluation) in unseen
    assert (U.defeater, E.assessmentTarget, U.stableSensorAssumption) in unseen


def test_unseen_training_and_simulation_kept_separate(unseen):
    assert (U.plan, E.validationTrainingData, U.dataset) in unseen
    assert (U.plan, E.validationAssessmentData, U.simulation) in unseen


def test_unseen_field_results_remain_inconclusive(unseen):
    assert (U.evaluation, E.assessmentConclusion, E.Inconclusive) in unseen
    assert (U.evidence, E.evidenceSource, U.independentPaper) in unseen


def test_unseen_model_scoped_rule_chain(unseen):
    assert conclusions(unseen, U.application) == {U.conditionalResponse, U.conditionalPolicy}


@pytest.mark.parametrize('removed', (U.premiseA, U.premiseB))
def test_unseen_missing_premise_blocks_conclusion(unseen, removed):
    g = clone(unseen)
    g.remove((U.application, E.applicationPremise, removed))
    assert not conclusions(g, U.application)


def test_unseen_decision_proposal_does_not_prove_execution(unseen):
    assert (U.interaction, E.interactionProposedAlternative, U.choice) in unseen
    assert (U.interaction, RDF.type, E.LearningInteractionRecord) in unseen
    assert not list(unseen.subjects(RDF.type, E.PaymentActivity))


def test_unseen_no_finance_specific_classes(unseen):
    for cls in (E.FinancialNetworkLiabilityEntry, E.ValuationRecord, E.FinancialInstrument):
        assert not list(unseen.subjects(RDF.type, cls))


def test_ambiguous_studies_do_not_imply_independent_confirmation(ambiguous):
    assert (A.versionOne, E.sourceWork, A.work) in ambiguous
    assert (A.versionTwo, E.sourceWork, A.work) in ambiguous
    assert (A.reportedOne, E.assertsContent, A.claim) in ambiguous
    assert (A.reportedTwo, E.assertsContent, A.claim) in ambiguous


def test_ambiguous_validation_known_derived_data(ambiguous):
    assert (A.assessmentData, E.statisticalDatasetDerivedFrom, A.training) in ambiguous
    assert (A.evaluation, E.assessmentConclusion, E.Supports) in ambiguous


@pytest.mark.parametrize('focus,minimum', [
    (A.reportedOne, 1), (A.reportedTwo, 1),
    (F.claimRevised, 1), (F.claimOld, 1), (A.evaluation, 2),
])
def test_opt_in_review_warns_on_explicit_evidence_concern(finance, ambiguous, focus, minimum):
    g = ambiguous if str(focus).startswith(str(A)) else finance
    assert len(warnings(g, focus)) >= minimum


def test_unseen_independent_data_not_automatically_warned(unseen):
    assert not warnings(unseen, U.evaluation)


def test_warning_review_changes_no_source_claim_status(ambiguous):
    before = set(ambiguous)
    warnings(ambiguous, A.evaluation)
    assert set(ambiguous) == before


def test_optional_shape_is_open_and_not_global():
    s = load('review')
    assert len(set(s.subjects(RDF.type, SH.NodeShape))) == 2
    assert not list(s.triples((None, SH.closed, None)))
    assert not list(s.triples((None, SH.minCount, None)))
    assert not list(s.triples((None, SH.maxCount, None)))
    assert set(s.objects(None, SH.severity)) == {SH.Warning}


def test_schema_contains_no_new_owl_vocab():
    s = load('review')
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual):
        assert not list(s.subjects(RDF.type, kind))


def test_owl_rdfs_range_entailment_for_unseen_ml_task():
    schema = Graph()
    schema.parse(ROOT / 'ontology/domains/machine-learning/learning-tasks.ttl')
    data = Graph()
    data.add((U.newTask, E.taskTarget, U.unfamiliarRepresentation))
    assert (U.newTask, RDF.type, E.LearningTaskSpecification) not in data
    for _ in range(4):
        triples = set(data)
        for subject, predicate, obj in triples:
            for d in schema.objects(predicate, RDFS.domain):
                data.add((subject, RDF.type, d))
            if isinstance(obj, URIRef):
                for r in schema.objects(predicate, RDFS.range):
                    data.add((obj, RDF.type, r))
            if predicate == RDF.type:
                for superclass in schema.objects(obj, RDFS.subClassOf):
                    data.add((subject, RDF.type, superclass))
    assert (U.newTask, RDF.type, E.LearningTaskSpecification) in data
    assert (U.newTask, RDF.type, E.InformationContent) in data
    assert (U.unfamiliarRepresentation, RDF.type, E.InformationContent) in data
    assert (U.newTask, RDF.type, E.MachineLearningActivity) not in data


def test_source_map_covers_all_attached_reference_families():
    doc = json.loads((ROOT / SOURCES).read_text())
    assert len(doc['references']) == 8
    assert len({x['id'] for x in doc['references']}) == 8
    assert all(x['located_section'] and x['supports'] and x['does_not_justify'] for x in doc['references'])


def test_ml6_not_silently_certified_as_complete():
    doc = json.loads((ROOT / COMP).read_text())
    assert doc['ml6_status'] == 'not_implemented_or_not_accepted'
    assert doc['acceptance_status'] == 'ML7-local-implementation-only'


def test_competency_mappings_point_to_real_tests():
    doc = json.loads((ROOT / COMP).read_text())
    import inspect
    names = {n for n, value in globals().items()
             if n.startswith('test_') and inspect.isfunction(value)}
    questions = doc['competency_questions']
    assert len(questions) >= 36
    assert len({q['id'] for q in questions}) == len(questions)
    assert all(q['test'] in names and q['question'] and q['source_ids'] for q in questions)


def test_full_repository_module_inventory_when_available():
    from pathlib import Path
    root = ROOT
    if not (root / 'scripts/inspect_ontology_modules.py').exists():
        pytest.skip('Full repository module planner is not mounted in local staging')
    from scripts.inspect_ontology_modules import inventory, plan
    all_modules = inventory(root)
    plan(all_modules, all_modules)
    ml_iris = {
        'https://w3id.org/effo/ontology/domains/machine-learning-activities',
        'https://w3id.org/effo/ontology/domains/machine-learning-tasks',
        'https://w3id.org/effo/ontology/domains/machine-learning-validation',
        'https://w3id.org/effo/ontology/domains/machine-learning-sequential-decisions',
    }
    assert ml_iris <= set(all_modules)


def test_optional_pyshacl_executable_when_installed():
    pyshacl = pytest.importorskip('pyshacl')
    data = load('ambiguous')
    conforms, report, _ = pyshacl.validate(data, shacl_graph=load('review'), advanced=True,
                                            abort_on_first=False, allow_warnings=False)
    assert not conforms
    assert (None, SH.resultSeverity, SH.Warning) in report
