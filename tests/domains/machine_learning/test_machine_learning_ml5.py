"""ML5 integration: real cross-domain RDF joins plus model-scoped consequences.

All ABoxes are synthetic, no new world facts or ontology terms. A source, label,
forecast, modelled contagion, assessment or rule conclusion is not an event.
SPARQL and bounded RDFS tests do not claim full OWL DL entailment.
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
from scripts.scoped_conditional_reasoning import derive_model_results
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:ml5:finance:')
U = Namespace('urn:effo:ml5:unseen:')
A = Namespace('urn:effo:ml5:ambiguous:')
P = 'tests/fixtures/domains/machine-learning/'
S = 'constraints/domains/machine-learning/cross-domain-reasoning-review.ttl'
FILES = {'finance': P+'ml5_financial_network_liquidity_valuation.ttl',
         'unseen': P+'ml5_unseen_science.ttl', 'ambiguous': P+'ml5_ambiguous_evidence.ttl', 'shapes': S}
COMP = ROOT/'docs/specifications/domains/machine-learning-ml5-competencies.json'
SRC = ROOT/'docs/specifications/domains/machine-learning-ml5-source-map.json'

def graph(name):
    return Graph().parse(ROOT/FILES[name], format='turtle')

def clone(g):
    out=Graph();out+=g;return out

def query(g, text):
    return {tuple(x) for x in g.query('PREFIX e: <https://w3id.org/effo/>\n'+text)}

def inferred_types(data,schema):
    """Bounded local RDFS materialisation only, not a general OWL reasoner."""
    g=clone(data);g+=schema
    for _ in range(12):
        n=len(g)
        for s,p,o in list(g):
            for d in schema.objects(p,RDFS.domain):g.add((s,RDF.type,d))
            if isinstance(o,URIRef):
                for r in schema.objects(p,RDFS.range):g.add((o,RDF.type,r))
            if p==RDF.type:
                for parent in schema.objects(o,RDFS.subClassOf):g.add((s,RDF.type,parent))
        if len(g)==n:return g
    raise AssertionError('RDFS closure did not stabilise within twelve iterations')

def conclusions(data, app):
    out=derive_model_results(data)
    return {claim for result in out.subjects(E.resultApplication,app)
                  for claim in out.objects(result,E.resultContent)}

def review_subject(data,subject):
    shapes=graph('shapes'); result=[]
    for shape in shapes.subjects(RDF.type,SH.NodeShape):
        for item in shapes.objects(shape,SH.sparql):
            text=str(shapes.value(item,SH.select)); name=str(shapes.value(item,SH.message))
            rows={tuple(r) for r in data.query(text,initBindings={Variable('this'):subject})}
            if rows:result.append((name,rows))
    return result

@pytest.fixture(scope='module')
def finance():return graph('finance')
@pytest.fixture(scope='module')
def unseen():return graph('unseen')
@pytest.fixture(scope='module')
def ambiguous():return graph('ambiguous')

@pytest.mark.parametrize('name',sorted(FILES))
def test_all_ml5_turtle_files_parse(name):assert len(graph(name))>=18

@pytest.mark.parametrize('file', (COMP,SRC))
def test_ml5_documented_json_parse(file):assert json.loads(file.read_text())['phase']=='ML5'

@pytest.mark.parametrize('name', ('finance','unseen','ambiguous'))
def test_fixtures_are_not_ontology_modules(name):
    g=graph(name)
    assert not list(g.subjects(RDF.type,OWL.Ontology))
    assert not list(g.subjects(RDF.type,OWL.Class))
    assert not list(g.subjects(RDF.type,OWL.ObjectProperty))

@pytest.mark.parametrize('name', ('finance','unseen','ambiguous'))
def test_fixtures_never_assert_sameas_or_world_truth(name):
    g=graph(name)
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert not list(g.subjects(RDF.type,E.PaymentActivity))
    assert not list(g.subjects(RDF.type,E.FinancialLossEvent))


def test_financial_network_join(finance):
    assert (F.network,F.liability,F.bankA,F.bankB) in query(finance,'''SELECT ?network ?entry ?debtor ?creditor WHERE {
        ?network e:financialNetworkSnapshotEntry ?entry . ?entry e:financialNetworkLiabilityEntryDebtor ?debtor ; e:financialNetworkLiabilityEntryCreditor ?creditor . }''')


def test_financial_network_report_source(finance):
    assert (F.liability,F.sourceReport) in query(finance,'''SELECT ?entry ?source WHERE {
        ?network e:financialNetworkSnapshotEntry ?entry ; e:financialNetworkSnapshotSource ?source . }''')


def test_financial_network_stress_is_distinct(finance):
    assert (F.liability,F.bankB,F.bankA) in query(finance,'''SELECT ?entry ?from ?to WHERE {
        ?hypothesis e:financialNetworkStressTransmissionHypothesisEntry ?entry ; e:financialNetworkStressTransmissionHypothesisFrom ?from ; e:financialNetworkStressTransmissionHypothesisTo ?to . }''')
    assert (F.stress,RDF.type,E.FinancialNetworkStressTransmissionHypothesis) in finance
    assert (F.stress,RDF.type,E.FinancialLossEvent) not in finance


def test_liquidity_scenario_combines_network_model(finance):
    assert (F.bankA,F.networkModel,F.collateralPressure) in query(finance,'''SELECT ?bank ?model ?condition WHERE {
       ?scenario e:liquidityScenarioSubject ?bank ; e:liquidityScenarioModel ?model ;
                 e:liquidityScenarioCondition ?condition .
       ?snapshot e:financialNetworkSnapshotModel ?model ; e:financialNetworkSnapshotMember ?bank . }''')


def test_derivative_payoff_and_valuation_join(finance):
    assert (F.derivative,F.payoff,F.valuationModel) in query(finance,'''SELECT ?instrument ?payoff ?model WHERE {
       ?valuation e:valueSubject ?instrument ; e:valuationPayoff ?payoff ;
                  e:valuationSpecification ?model .
       ?instrument a e:ForwardArrangement . }''')


def test_two_competing_valuations_and_no_equivalence(finance):
    assert set(finance.subjects(E.valueSubject,F.derivative))=={F.valuation,F.valuationAlternative}
    assert (F.comparison,E.comparisonBaseline,F.valuationModel) in finance
    assert (F.comparison,E.comparisonTarget,F.alternativeModel) in finance
    assert (F.valuationModel,OWL.sameAs,F.alternativeModel) not in finance


def test_corporate_valuation_scenario_reuses_condition(finance):
    assert (F.project,F.collateralPressure,F.valuation) in query(finance,'''SELECT ?project ?condition ?valuation WHERE {
       ?scenario e:scenarioSubject ?project ; e:scenarioCondition ?condition ; e:scenarioValuation ?valuation .
       ?liquidity e:liquidityScenarioCondition ?condition . }''')


def test_single_learning_task_spans_at_least_four_domains(finance):
    links=set(finance.objects(F.task,E.taskInformation))
    assert {F.network,F.scenario,F.stress,F.projectScenario,F.payoff} <= links


def test_learning_task_model_and_evaluation_distinct(finance):
    assert (F.learner,E.learningOutput,F.model) in finance
    assert (F.learner,E.learningEvaluation,F.evaluation) in finance
    assert F.learner!=F.model!=F.evaluation


def test_ml_validation_keeps_data_and_context_separate(finance):
    assert (F.plan,E.validationTrainingData,F.training) in finance
    assert (F.plan,E.validationAssessmentData,F.assessmentData) in finance
    assert (F.plan,E.validationAssumption,F.modelAssumption) in finance


def test_prediction_reporting_is_not_model_realisation(finance):
    assert (F.evaluationReport,E.assertsContent,F.predictionClaim) in finance
    assert (F.predictionClaim,RDF.type,E.Proposition) in finance
    assert not list(finance.subjects(RDF.type,E.PaymentActivity))
    assert (F.bankA,RDF.type,E.FinancialLossEvent) not in finance


def test_financial_model_scoped_rule_chain(finance):
    assert conclusions(finance,F.application)=={F.conditionalStressClaim,F.conditionalLiquidityClaim}


def test_wrong_financial_model_produces_no_conclusion(finance):
    assert conclusions(finance,F.wrongApplication)==set()


@pytest.mark.parametrize('missing',(F.liquidityPremise,F.networkPremise))
def test_missing_premise_blocks_financial_deduction(finance,missing):
    g=clone(finance);g.remove((F.application,E.applicationPremise,missing))
    assert conclusions(g,F.application)==set()


def test_changing_context_blocks_financial_deduction(finance):
    g=clone(finance)
    g.remove((F.application,E.applicationContext,F.liquidityContext))
    g.add((F.application,E.applicationContext,F.valuationContext))
    assert conclusions(g,F.application)==set()


def test_rule_conclusions_are_scoped_information_not_events(finance):
    g=derive_model_results(finance)
    assert len(g)==8
    assert set(g.subjects(RDF.type,E.ScientificResult))
    assert not list(g.subjects(RDF.type,E.PaymentActivity))
    assert not list(g.subjects(RDF.type,E.FinancialLossEvent))
    assert not list(g.subjects(E.hasEvidence,None))
    assert not list(g.subjects(E.assertsContent,None))


def test_reasoning_never_mutates_financial_kg(finance):
    prior=set(finance);derive_model_results(finance)
    assert prior==set(finance)


def test_unseen_ecological_learning_joins_unmodified_ml_semantics(unseen):
    assert (U.task,U.waterMonitoring,U.waterQualityModel) in query(unseen,'''SELECT ?task ?information ?model WHERE {
      ?task e:taskInformation ?information .
      ?run e:learningTask ?task ; e:learningOutput ?model . }''')


def test_unseen_cross_dataset_validation(unseen):
    assert (U.sensorData,U.heldoutSimulation) in query(unseen,'''SELECT ?train ?test WHERE {
       ?plan e:validationTrainingData ?train ; e:validationAssessmentData ?test . }''')


def test_unseen_revisions_remain_separate_records(unseen):
    assert (U.reportNew,E.supersedes,U.reportOld) in unseen
    assert (U.reportNew,E.assertsContent,U.claim) in unseen
    assert (U.reportOld,E.assertsContent,U.claim) in unseen


def test_unseen_defeater_targets_assessment_not_asserts_falsehood(unseen):
    assert (U.assumptionReview,E.defeaterTargetAssessment,U.evaluation) in unseen
    assert (U.assumptionReview,E.assessmentTarget,U.stableCalibration) in unseen
    assert (U.stableCalibration,RDF.type,E.Proposition) in unseen


def test_unseen_competing_models_not_inconsistent(unseen):
    assert (U.comparison,E.comparisonBaseline,U.waterQualityModel) in unseen
    assert (U.comparison,E.comparisonTarget,U.alternativeModel) in unseen
    assert not list(unseen.triples((None,OWL.differentFrom,None)))


def test_unseen_scoped_reasoning_matches_financial_reasoner(unseen):
    assert conclusions(unseen,U.application)=={U.surveyPossible,U.conditionalChange}


def test_unseen_missing_premise_does_not_bypass_guard(unseen):
    g=clone(unseen);g.remove((U.application,E.applicationPremise,U.feedbackCondition))
    assert conclusions(g,U.application)==set()


def test_unseen_is_not_financially_typed(unseen):
    for cls in (E.FinancialInstrument,E.FinancialPosition,E.FinancialNetworkLiabilityEntry):
        assert not list(unseen.subjects(RDF.type,cls))


def test_repeated_source_does_not_prove_independent_confirmation(ambiguous):
    assert set(ambiguous.objects(A.training,E.statisticalDatasetSource))=={A.source}
    assert set(ambiguous.objects(A.assessment,E.statisticalDatasetSource))=={A.source}
    assert (A.evaluation,E.assessmentConclusion,E.Supports) in ambiguous


def test_inconclusive_and_supporting_evaluation_coexist_without_global_verdict(finance,ambiguous):
    assert (F.evaluation,E.assessmentConclusion,E.Inconclusive) in finance
    assert (A.evaluation,E.assessmentConclusion,E.Supports) in ambiguous


def test_ambiguous_has_no_asserted_independent_validation(ambiguous):
    assert (A.assessment,E.statisticalDatasetDerivedFrom,A.training) in ambiguous
    assert (A.evaluation,E.assessmentTarget,A.model) in ambiguous
    assert (A.model,RDF.type,E.ScientificModel) not in ambiguous


def test_warning_queries_exactly_four():
    shapes=graph('shapes')
    assert len(set(shapes.subjects(RDF.type,SH.NodeShape)))==2
    rules=list(shapes.subject_objects(SH.sparql));assert len(rules)==4
    for shape,node in rules:
        assert shapes.value(node,SH.severity)==SH.Warning
        assert shapes.value(node,SH.select)
        assert shapes.value(node,SH.message)


def test_reviews_are_optional_and_open():
    g=graph('shapes')
    for p in (SH.closed,SH.minCount,SH.maxCount,SH.rule,SH.construct,SH['in']):
        assert not list(g.triples((None,p,None)))
    assert len(set(g.subjects(RDF.type,SH.NodeShape)))==2


@pytest.mark.parametrize('name,subject,expected',[
    ('finance',F.plan,False),('finance',F.evaluation,False),
    ('unseen',U.plan,False),('unseen',U.evaluation,False),
    ('ambiguous',A.plan,True),('ambiguous',A.evaluation,True),
])
def test_review_warnings_use_explicit_evidence_only(name,subject,expected):
    assert bool(review_subject(graph(name),subject))==expected


def test_review_does_not_mutate_data(ambiguous):
    old=set(ambiguous);review_subject(ambiguous,A.plan)
    assert set(ambiguous)==old


def test_review_false_positive_not_asserted_as_reality(ambiguous):
    warnings=review_subject(ambiguous,A.plan)
    assert warnings
    assert not list(ambiguous.subjects(RDF.type,E.FinancialLossEvent))
    assert not list(ambiguous.subjects(RDF.type,E.MarketTransaction))


def test_compatibility_with_existing_ml4_module_without_new_terms():
    path=ROOT/'ontology/domains/machine-learning/sequential-decision-learning.ttl'
    g=Graph().parse(path,format='turtle')
    assert (E.LearningInteractionRecord,RDF.type,OWL.Class) in g
    assert (E.interactionTask,RDFS.range,E.LearningTaskSpecification) in g


@pytest.mark.parametrize('name',('finance','unseen'))
def test_rule_specification_and_context_explicit(name):
    g=graph(name)
    for rule in g.subjects(RDF.type,E.ScopedInferenceRule):
        assert len(set(g.objects(rule,E.ruleSpecification)))==1
        assert len(set(g.objects(rule,E.ruleContext)))==1
        assert set(g.objects(rule,E.rulePremise))


@pytest.mark.parametrize('name',('finance','unseen','ambiguous'))
def test_every_reported_assertion_retains_source_version(name):
    g=graph(name)
    for report in g.subjects(RDF.type,E.AssertionRecord):
        assert list(g.objects(report,E.assertsContent))
        assert list(g.objects(report,E.hasProvenance))
        for provenance in g.objects(report,E.hasProvenance):
            assert list(g.objects(provenance,E.sourceVersion))


def test_json_competencies_all_map_to_test_functions():
    j=json.loads(COMP.read_text())
    assert j['phase']=='ML5' and len(j['competency_questions'])>=30
    assert len({v['id'] for v in j['competency_questions']})==len(j['competency_questions'])
    assert all(v['test'] in globals() for v in j['competency_questions'])


def test_reference_map_has_eight_directly_reviewed_sources():
    j=json.loads(SRC.read_text());refs=j['references']
    assert len(refs)==8
    assert len({r['id'] for r in refs})==8
    assert all(r['located_section'] and r['supports'] and r['does_not_justify'] for r in refs)


def test_ml5_no_canonical_tbox_or_default_gate_created():
    specs=json.loads(COMP.read_text())
    assert specs['counts']['new_owl_classes']==0
    assert specs['counts']['new_owl_imports']==0
    assert not list(graph('shapes').subjects(RDF.type,OWL.Ontology))


def test_full_repository_selective_closures_when_available():
    checker=ROOT/'scripts/inspect_ontology_modules.py'
    if not checker.exists():pytest.skip('Full repository import planner unavailable in local staging')
    from scripts.inspect_ontology_modules import inventory, plan
    modules=inventory(ROOT)
    roots=['https://w3id.org/effo/ontology/domains/machine-learning-sequential-decisions',
           'https://w3id.org/effo/ontology/domains/financial-network-foundations',
           'https://w3id.org/effo/ontology/domains/banking-balance-sheet-liquidity',
           'https://w3id.org/effo/ontology/domains/corporate-finance-valuation-scenarios',
           'https://w3id.org/effo/ontology/domains/forward-futures-commitments']
    # Domain naming is repository-defined; select only actual matching module IDs.
    selected=[x for x in roots if x in modules]
    assert len(selected)>=3
    entries=plan(modules,selected)
    assert set(selected)<= {e['iri'] for e in entries}


def test_canonical_properties_resolve_when_full_repo_available():
    import sys
    if not (ROOT/'ontology/domains/financial-networks/financial-network-foundations.ttl').exists():
        pytest.skip('Full repository finance schema unavailable in staging')
    paths=['ontology/domains/financial-networks/financial-network-foundations.ttl',
           'ontology/domains/banking/banking-balance-sheet-liquidity.ttl',
           'ontology/domains/corporate-finance/corporate-finance-valuation-scenarios.ttl',
           'ontology/domains/derivatives/forward-futures-commitments.ttl']
    g=Graph()
    for path in paths:g.parse(ROOT/path,format='turtle')
    names=['financialNetworkSnapshotEntry','financialNetworkStressTransmissionHypothesisEntry','financialNetworkExposureAssessmentEntry','liquidityScenarioCondition',
           'scenarioValuation','commitmentReference']
    for n in names:assert (E[n],RDF.type,OWL.ObjectProperty) in g


def test_pyshacl_optional_warning_only_review():
    pytest.importorskip('pyshacl')
    from pyshacl import validate
    shapes=graph('shapes')
    data=graph('ambiguous')
    result,report,_=validate(data_graph=data,shacl_graph=shapes,inference='none',
                             abort_on_first=False,allow_warnings=True,advanced=True)
    assert result
    assert list(report.objects(None,SH.resultSeverity))
    assert set(report.objects(None,SH.resultSeverity))=={SH.Warning}


def test_ml4_domain_and_range_entail_generic_information_type():
    """Positive RDFS entailment, independently of asserted rdf:type in fixtures."""
    schema=Graph()
    for path in ('ontology/domains/machine-learning/learning-activity.ttl',
                 'ontology/domains/machine-learning/learning-tasks.ttl',
                 'ontology/domains/machine-learning/sequential-decision-learning.ttl'):
        schema.parse(ROOT/path,format='turtle')
    g=Graph(); g.add((F.untypedRun,E.learningTask,F.untypedTask))
    g.add((F.untypedRun,E.learningOutput,F.untypedModelOutput))
    result=inferred_types(g,schema)
    assert (F.untypedRun,RDF.type,E.MachineLearningActivity) in result
    assert (F.untypedTask,RDF.type,E.LearningTaskSpecification) in result
    assert (F.untypedModelOutput,RDF.type,E.InformationContent) in result
    assert (F.untypedRun,RDF.type,E.Occurrence) in result
    assert (F.untypedTask,RDF.type,E.InformationContent) in result


def test_ml4_interaction_range_infers_record_without_factual_event():
    schema=Graph().parse(ROOT/'ontology/domains/machine-learning/sequential-decision-learning.ttl',format='turtle')
    g=Graph();g.add((U.firstRecord,E.interactionNext,U.secondRecord))
    result=inferred_types(g,schema)
    assert (U.firstRecord,RDF.type,E.LearningInteractionRecord) in result
    assert (U.secondRecord,RDF.type,E.LearningInteractionRecord) in result
    assert (U.secondRecord,RDF.type,E.InformationContent) in result
    assert (U.secondRecord,RDF.type,E.PaymentActivity) not in result
    assert (U.secondRecord,RDF.type,E.MarketTransaction) not in result
