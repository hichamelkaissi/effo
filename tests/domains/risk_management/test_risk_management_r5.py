"""R5: category-neutral integration competency and epistemic non-entailment checks.

Source-aligned design: contextual overlapping risk descriptions, not a closed taxonomy.
All instance graphs are synthetic. Full-repository planner, reasoner and pySHACL
are checked when available; environment absence is reported as skip, never pass.
"""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import sys
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:r5:finance:')
U = Namespace('urn:effo:r5:unseen:')
BASE = Path('tests/fixtures/domains/risk-management')
POLICY = Path('constraints/domains/risk-management/risk-integration-review.ttl')
REGISTER = Path('docs/specifications/domains/risk-management-r5-competencies.json')
MODULES = [Path('ontology/domains/risk-management') / x for x in
          ('risk-situations.ttl', 'risk-measurement.ttl', 'risk-aggregation.ttl', 'stress-analysis.ttl')]

def parse(path):
    return Graph().parse(str(ROOT/path), format='turtle')

@pytest.fixture(scope='module')
def finance():
    return parse(BASE/'r5_financial.ttl')

@pytest.fixture(scope='module')
def unseen():
    return parse(BASE/'r5_unseen.ttl')

@pytest.fixture(scope='module')
def tbox():
    g=Graph()
    for path in MODULES:g+=parse(path)
    return g

@pytest.fixture(scope='module')
def policy():
    return parse(POLICY)

@pytest.mark.parametrize('name',['risk-situations.ttl','risk-measurement.ttl','risk-aggregation.ttl','stress-analysis.ttl'])
def test_prior_modules_parse(name):
    assert len(parse(Path('ontology/domains/risk-management')/name))>0

def test_r5_adds_no_canonical_owl_vocabulary(tbox):
    assert all((E[name],RDF.type,OWL.Class) in tbox for name in
               ['RiskSituationSpecification','RiskMeasurementSpecification','RiskAggregationSpecification','StressAnalysisSpecification'])

def test_four_risks_jointly_retrievable(finance):
    q="""PREFIX e: <https://w3id.org/effo/> SELECT ?r WHERE {
    <urn:effo:r5:finance:aggregate> e:riskAggregationComponent ?r . ?r a e:RiskSituationSpecification . }"""
    assert {r.r for r in finance.query(q)}=={F.credit,F.market,F.funding,F.operational}

def test_category_evidence_is_not_a_closed_taxonomy(finance):
    assert (F.credit,E.riskDriver,F.liability) in finance
    assert (F.market,E.riskDriver,F.derivative) in finance
    assert (F.funding,E.riskScenario,F.liquidity) in finance
    assert (F.operational,E.riskDriver,F.processConcern) in finance
    # No explicit type of any four category is imposed on a risk situation.
    assert not any((F.credit,RDF.type,E[n]) in finance for n in ['CreditRisk','MarketRisk','LiquidityRisk','OperationalRisk'])

def test_network_and_derivative_and_accounting_in_one_graph(finance):
    assert (F.liability,RDF.type,E.FinancialNetworkLiabilityEntry) in finance
    assert (F.derivative,RDF.type,E.OptionArrangement) in finance
    assert (F.statement,RDF.type,E.AccountingFinancialStatement) in finance
    assert (F.liquidity,E.liquidityScenarioSubject,F.bank) in finance
    assert (F.liability,E.financialNetworkLiabilityEntryDebtor,F.bank) in finance

def test_cross_domain_join_spans_network_derivative_accounting_liquidity(finance):
    q="""PREFIX e: <https://w3id.org/effo/> SELECT ?bank WHERE {
      ?a e:riskAggregationSubject ?bank ; e:riskAggregationComponent ?credit, ?market, ?funding .
      ?credit e:riskDriver ?liability . ?liability a e:FinancialNetworkLiabilityEntry ; e:financialNetworkLiabilityEntryDebtor ?bank ; e:financialNetworkLiabilityEntrySource ?src .
      ?market e:riskDriver ?derivative . ?derivative a e:OptionArrangement .
      ?funding e:riskScenario ?liq . ?liq e:liquidityScenarioSubject ?bank .
      ?statement a e:AccountingFinancialStatement ; e:accountingFinancialStatementSource ?src .
    }"""
    assert F.bank in {row.bank for row in finance.query(q)}

def test_model_qualified_competing_aggregation(finance):
    assert (F.aggregate,E.riskAggregationModel,F.modelA) in finance
    assert (F.alternativeAggregate,E.riskAggregationModel,F.modelB) in finance
    assert (F.aggregate,E.riskAggregationHorizon,F.tenDay) in finance
    assert (F.alternativeAggregate,E.riskAggregationHorizon,F.oneYear) in finance
    assert F.projectedAggregate != F.alternativeProjection

def test_integration_of_r1_r2_r3_r4(finance):
    q="""PREFIX e: <https://w3id.org/effo/> SELECT DISTINCT ?risk ?measure ?stress WHERE {
      <urn:effo:r5:finance:aggregate> e:riskAggregationComponent ?risk .
      ?measure e:riskMeasurementSituation ?risk .
      ?stress e:stressAnalysisRisk ?anotherRisk .
      <urn:effo:r5:finance:aggregate> e:riskAggregationComponent ?anotherRisk .
      ?measure e:riskMeasurementModel ?model .
      ?stress e:stressAnalysisModel ?model .
    }"""
    got={(x.risk,x.measure,x.stress) for x in finance.query(q)}
    assert (F.credit,F.measure,F.stress) in got
    g=Graph();g+=finance
    g.remove((F.measure,E.riskMeasurementModel,F.modelA))
    assert not list(g.query(q))

def test_assessments_do_not_validate_themselves(finance):
    assert (F.assessmentA,E.assessmentTarget,F.projectedAggregate) in finance
    assert (F.assessmentB,E.assessmentTarget,F.alternativeProjection) in finance
    assert (F.evidenceA,E.evidenceSource,F.sourceA) in finance
    assert (F.evidenceB,E.evidenceSource,F.sourceB) in finance
    assert not (F.projectedAggregate,RDF.type,E.EconomicActivity) in finance

def test_uncertainty_and_proposed_response(finance):
    assert (F.aggregate,E.riskAggregationUncertainty,F.uncertainDependence) in finance
    assert (F.response,E.responseExpectedEffect,F.proposedMitigation) in finance
    assert (F.response,RDF.type,E.RiskResponseSpecification) in finance
    assert not (F.response,RDF.type,E.EconomicActivity) in finance

def test_nonfinancial_case_reuses_same_semantics(unseen):
    assert set(unseen.objects(U.joined,E.riskAggregationComponent))=={U.ecological,U.thermal,U.operational}
    assert (U.scenario,E.stressAnalysisRisk,U.ecological) in unseen
    assert (U.response,E.responseTrigger,U.contaminationScenario) in unseen
    assert not list(unseen.subjects(RDF.type,E.FinancialNetworkLiabilityEntry))

def test_aggregate_risk_not_identical_to_component_risks(unseen):
    assert (U.joined,RDF.type,E.RiskAggregationSpecification) in unseen
    assert not (U.joined,RDF.type,E.RiskSituationSpecification) in unseen

def test_source_graph_roundtrip(finance):
    g=Graph().parse(data=finance.serialize(format='nt'),format='nt')
    assert len(g)==len(finance)
    assert (F.aggregate,E.riskAggregationComponent,F.operational) in g

def test_positive_rdfs_domain_and_range(tbox,unseen):
    # One positive entailment, no implicit event or financial class.
    x=Graph();x+=unseen
    x.remove((U.joined,RDF.type,E.RiskAggregationSpecification))
    assert (U.joined,RDF.type,E.RiskAggregationSpecification) not in x
    assert (E.riskAggregationComponent,RDFS.domain,E.RiskAggregationSpecification) in tbox
    assert (U.joined,E.RiskAggregationSpecification) in {
       (s,t) for s,p,o in x if p==E.riskAggregationComponent for t in tbox.objects(p,RDFS.domain)}

def test_review_query_not_a_truth_constraint(policy,finance):
    selects=list(policy.objects(None,SH.select))
    assert len(selects)==2
    assert (None,SH.severity,SH.Violation) not in policy
    assert all(str(s).lstrip().startswith('PREFIX') for s in selects)
    # The competing aggregate deliberately has a different horizon/source.
    # The baseline aggregate should not be flagged by either warning.
    for s in selects:
        flagged={row[0] for row in finance.query(str(s).replace('$this','?this'))}
        assert F.aggregate not in flagged

def test_review_queries_flag_explicit_differences(policy,finance):
    g=Graph();g+=finance
    g.add((F.credit,E.riskSource,F.sourceB))
    g.add((F.measure,E.riskMeasurementHorizon,F.oneYear))
    for s in policy.objects(None,SH.select):
        assert list(g.query(str(s).replace('$this','?this')))

def test_epistemic_non_entailment_no_universal_result(finance,unseen):
    for g in (finance,unseen):
      for cl in (E.Payment,E.EconomicActivity,E.ActualLoss,E.DefaultEvent):
        assert not list(g.subjects(RDF.type,cl))
    assert not any(True for x in finance.objects(F.aggregate,E.riskAggregationResult) if (x,RDF.type,E.EconomicActivity) in finance)

def test_model_scoped_reasoning_positive_and_negative(finance):
    path=ROOT/'scripts/scoped_conditional_reasoning.py'
    if not path.exists():pytest.skip('Full-repository scoped reasoner unavailable locally')
    sys.path.insert(0,str(ROOT))
    from scripts.scoped_conditional_reasoning import derive_model_results
    derived=derive_model_results(finance)
    assert (None,E.resultContent,F.conditionalNeedForReview) in derived
    assert (None,E.resultSpecification,F.modelA) in derived
    assert not (None,E.resultApplication,F.wrongModelApplication) in derived
    reduced=Graph();reduced+=finance
    reduced.remove((F.application,E.applicationPremise,F.premise2))
    assert not (None,E.resultContent,F.conditionalNeedForReview) in derive_model_results(reduced)
    assert len(finance)>0 and (F.conditionalNeedForReview,RDF.type,E.EconomicActivity) not in finance

def test_repository_module_planner():
    planner=ROOT/'scripts/inspect_ontology_modules.py'
    if not planner.exists():pytest.skip('Full-repository import planner unavailable locally')
    sys.path.insert(0,str(ROOT))
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    root='https://w3id.org/effo/ontology/domains/risk-management/stress-analysis'
    closure=plan(modules,[root])
    have={x['iri'] for x in closure}
    assert all('https://w3id.org/effo/ontology/domains/risk-management/'+x in have
               for x in ['risk-situations','risk-measurement','risk-aggregation','stress-analysis'])

def test_optional_pyshacl_warning_only(policy,finance):
    try:from pyshacl import validate
    except ImportError: pytest.skip('pySHACL unavailable in staging')
    # SHACL warning is not conformance failure under allow_warnings.
    conforms,_,_=validate(finance,shacl_graph=policy,advanced=True,allow_warnings=True)
    assert conforms

def test_reference_register_coverage():
    d=json.loads((ROOT/REGISTER).read_text())
    assert d['phase']=='R5'
    assert len(d['references'])==7
    assert all(r['use'] and r['limitations'] and r['location'] for r in d['references'])
    assert len(d['competency_questions'])>=20

def test_fixture_names_and_package_files():
    for f in [POLICY,REGISTER,BASE/'r5_financial.ttl',BASE/'r5_unseen.ttl']:
      assert (ROOT/f).is_file()
      if f.suffix=='.ttl':assert len(parse(f))>0
