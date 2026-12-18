"""R3: contextual dependence, aggregation and tail-risk semantics.

Tests positive RDF/RDFS entailments and query-level conditional association,
not causal, empirical, VaR, copula, regulatory or realised-loss conclusions.
"""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef, BNode
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:r3:finance:')
U=Namespace('urn:effo:r3:unseen:')
M=Path('ontology/domains/risk-management/risk-aggregation.ttl')
R2=Path('ontology/domains/risk-management/risk-measurement.ttl')
R1=Path('ontology/domains/risk-management/risk-situations.ttl')
FIN=Path('tests/fixtures/domains/risk-management/r3_financial.ttl')
UNSEEN=Path('tests/fixtures/domains/risk-management/r3_unseen.ttl')
POLICY=Path('constraints/domains/risk-management/risk-aggregation-review.ttl')
REGISTER=Path('docs/specifications/domains/risk-management-r3-competencies.json')
ONTOLOGY=URIRef('https://w3id.org/effo/ontology/domains/risk-management/risk-aggregation')
PROPS={
'riskAggregationSubject':'Entity',
'riskAggregationComponent':'RiskSituationSpecification',
'riskAggregationDependence':'InformationContent',
'riskAggregationScenario':'InformationContent',
'riskAggregationMethod':'InformationContent',
'riskAggregationModel':'ModelSpecification',
'riskAggregationHorizon':'TemporalContext',
'riskAggregationCondition':'Proposition',
'riskAggregationResult':'InformationContent',
'riskAggregationEvaluation':'EvidenceAssessment',
'riskAggregationUncertainty':'UncertaintyDescription',
'riskAggregationSource':'SourceVersion',
}

def load(p):return Graph().parse(ROOT/p,format='turtle')

@pytest.fixture(scope='module')
def schema():return load(M)+load(R2)+load(R1)
@pytest.fixture(scope='module')
def finance():return load(FIN)
@pytest.fixture(scope='module')
def unseen():return load(UNSEEN)

def bounded_types(schema,data):
    out=set(data.subject_objects(RDF.type))
    for s,p,o in data:
        for d in schema.objects(p,RDFS.domain):out.add((s,d))
        if isinstance(o,(BNode,URIRef)):
            for r in schema.objects(p,RDFS.range):out.add((o,r))
    agenda=list(out)
    while agenda:
        s,c=agenda.pop()
        for parent in schema.objects(c,RDFS.subClassOf):
            if (s,parent) not in out:out.add((s,parent));agenda.append((s,parent))
    return out

def test_ontology_identity():
    g=load(M)
    assert set(g.subjects(RDF.type,OWL.Ontology))=={ONTOLOGY}
    assert (ONTOLOGY,OWL.imports,URIRef('https://w3id.org/effo/ontology/domains/risk-management/risk-measurement')) in g
    assert len(list(g.objects(ONTOLOGY,OWL.versionIRI)))==1

def test_minimal_vocabulary():
    g=load(M)
    assert set(g.subjects(RDF.type,OWL.Class))=={E.RiskAggregationSpecification}
    assert set(g.subjects(RDF.type,OWL.ObjectProperty))=={E[n] for n in PROPS}
    assert not list(g.subjects(RDF.type,OWL.NamedIndividual))
    assert not list(g.subjects(RDF.type,OWL.DatatypeProperty))
    assert (E.RiskAggregationSpecification,RDFS.subClassOf,E.InformationContent) in g

@pytest.mark.parametrize('name,target',PROPS.items())
def test_properties(name,target):
    g=load(M);p=E[name]
    assert (p,RDF.type,OWL.ObjectProperty) in g
    assert set(g.objects(p,RDFS.domain))=={E.RiskAggregationSpecification}
    assert set(g.objects(p,RDFS.range))=={E[target]}
    assert (p,RDF.type,OWL.FunctionalProperty) not in g

@pytest.mark.parametrize('forbidden',[OWL.disjointWith,OWL.equivalentClass,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.oneOf,OWL.hasKey,OWL.sameAs])
def test_no_closed_world_shortcuts(forbidden):
    assert not list(load(M).triples((None,forbidden,None)))

def test_financial_multi_domain_join(finance):
    q='''PREFIX e: <https://w3id.org/effo/>
    SELECT DISTINCT ?agg ?entry ?credit ?liquidity WHERE {
      ?agg e:riskAggregationComponent ?credit, ?liquidity ; e:riskAggregationSubject ?bank .
      ?credit e:riskDriver ?exposure . ?exposure a e:FinancialExposureRecord .
      ?liquidity e:riskScenario ?funding . ?funding a e:FundingLiquidityScenarioSpecification .
      ?entry a e:FinancialNetworkLiabilityEntry ; e:financialNetworkLiabilityEntryDebtor ?bank .
      FILTER(?credit != ?liquidity)
    }'''
    rows=set(finance.query(q))
    assert (F.aggregateA,F.liabilityEntry,F.loanRisk,F.liquidityRisk) in rows
    assert (F.aggregateB,F.liabilityEntry,F.loanRisk,F.liquidityRisk) in rows
    assert (F.aggregateOtherHorizon,F.liabilityEntry,F.loanRisk,F.liquidityRisk) not in rows

def test_competing_aggregation_models(finance):
    assert set(finance.objects(F.aggregateA,E.riskAggregationComponent))==set(finance.objects(F.aggregateB,E.riskAggregationComponent))
    assert set(finance.objects(F.aggregateA,E.riskAggregationModel))!={*finance.objects(F.aggregateB,E.riskAggregationModel)}
    assert set(finance.objects(F.aggregateA,E.riskAggregationDependence))!=set(finance.objects(F.aggregateB,E.riskAggregationDependence))
    assert (F.aggregateA,E.riskAggregationResult,F.jointEstimate) in finance
    assert (F.aggregateB,E.riskAggregationResult,F.robustEstimate) in finance

def test_explicit_model_horizon_filter(finance):
    q='''PREFIX e: <https://w3id.org/effo/>
    SELECT ?other WHERE {
      <urn:effo:r3:finance:aggregateA> e:riskAggregationSubject ?subject ; e:riskAggregationModel ?model ; e:riskAggregationHorizon ?horizon .
      ?other e:riskAggregationSubject ?subject ; e:riskAggregationModel ?model ; e:riskAggregationHorizon ?horizon .
      FILTER(?other != <urn:effo:r3:finance:aggregateA>)
    }'''
    assert not list(finance.query(q))
    # The model mismatch and horizon mismatch each matter; a superficial same-subject match is not evidence of comparable risk.

def test_rdfs_positive_and_non_entailment(schema,finance):
    t=bounded_types(schema,finance)
    assert (F.aggregateA,E.RiskAggregationSpecification) in t
    assert (F.aggregateA,E.InformationContent) in t
    assert (F.jointEstimate,E.InformationContent) in t
    assert (F.tailScenario,E.InformationContent) in t
    for invalid in [E.Occurrence,E.PaymentActivity,E.FinancialLossEvent,E.EconomicActivity]:
        assert (F.aggregateA,invalid) not in t
        assert (F.tailScenario,invalid) not in t
        assert (F.jointEstimate,invalid) not in t

def test_unseen_positive_and_non_entailment(schema,unseen):
    t=bounded_types(schema,unseen)
    assert (U.marineAggregate,E.RiskAggregationSpecification) in t
    assert (U.marineAggregate,E.InformationContent) in t
    assert (U.reef,E.Entity) in t
    assert (U.marineHeat,E.RiskSituationSpecification) in t
    assert (U.uncertainJointEvent,E.InformationContent) in t
    assert (U.marineAggregate,E.EconomicActivity) not in t
    assert (U.marineAggregate,E.PaymentActivity) not in t

def test_partial_open_world(unseen):
    assert (U.partial,RDF.type,E.RiskAggregationSpecification) in unseen
    assert not list(unseen.objects(U.partial,E.riskAggregationComponent))
    assert not list(unseen.objects(U.marineAggregate,E.riskAggregationDependence))
    assert not list(unseen.objects(U.marineAggregate,E.riskAggregationHorizon))

def test_rdf_roundtrip(finance,unseen):
    g=finance+unseen
    h=Graph().parse(data=g.serialize(format='nt'),format='nt')
    assert set(g)==set(h)
    assert not (F.tailScenario,RDF.type,E.FinancialLossEvent) in h

def review_queries():
    g=load(POLICY)
    s=URIRef('urn:effo:r3:review:RiskAggregationDocumentReview')
    assert (s,RDF.type,SH.NodeShape) in g
    assert (s,SH.severity,SH.Warning) in g
    assert len(list(g.objects(s,SH.property)))==3
    q=[]
    for b in g.objects(s,SH.sparql):
        assert (b,SH.severity,SH.Warning) in g
        q.append(str(g.value(b,SH.select)).replace('$this','?this'))
    assert len(q)==3
    return q

def test_review_policy():review_queries()

def test_review_queries(finance):
    qs=review_queries()
    results=[{r[0] for r in finance.query(q)} for q in qs]
    assert F.incompleteReport in results[0]
    assert F.scenarioOnly in results[1]
    assert not results[2]
    assert F.aggregateA not in set().union(*results)


def test_policy_warn_only_not_ontology_requirement():
    g=load(POLICY)
    assert not list(g.triples((None,SH.minCount,None)))
    assert not list(g.triples((None,SH.maxCount,None)))
    assert all(obj != SH.Violation for obj in g.objects(None,SH.severity))


def test_optional_pyshacl():
    pyshacl=pytest.importorskip('pyshacl')
    from pyshacl import validate
    conforms,report,_=validate(load(FIN),shacl_graph=load(POLICY),advanced=True,allow_warnings=True)
    assert conforms
    assert (None,RDF.type,SH.ValidationReport) in report


def test_full_import_plan_when_repo_available():
    script=ROOT/'scripts/inspect_ontology_modules.py'
    if not script.exists():pytest.skip('Requires complete repository import planner')
    import importlib.util
    spec=importlib.util.spec_from_file_location('effo_inspect',script)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    graph=mod.inventory(ROOT)
    assert str(ONTOLOGY) in graph
    closure=mod.plan(graph,[str(ONTOLOGY)])
    assert closure[-1]['iri']==str(ONTOLOGY)
    assert 'https://w3id.org/effo/ontology/domains/risk-management/risk-measurement' in {x['iri'] for x in closure}


def test_register_contract():
    r=json.loads((ROOT/REGISTER).read_text())
    assert r['phase']=='R3'
    assert len(r['source_map'])==7
    assert len(r['competency_questions'])>=24
    assert set(r['added_vocabulary']['classes'])=={'RiskAggregationSpecification'}
    assert set(r['added_vocabulary']['object_properties'])==set(PROPS)
    assert all(c['test'] in globals() for c in r['competency_questions'])
    assert len(set(c['id'] for c in r['competency_questions']))==len(r['competency_questions'])


def run_scoped(g):
    """Reuse the canonical EFFO reasoner; do not introduce new R3 inference rules."""
    import sys
    sys.path.insert(0,str(ROOT))
    pytest.importorskip('scripts.scoped_conditional_reasoning')
    from scripts.scoped_conditional_reasoning import derive_model_results
    return derive_model_results(g)


def test_model_scoped_conditional_risk_deduction(finance):
    out=run_scoped(finance)
    claims={c for r in out.subjects(E.resultApplication,F.aggregationApplication)
            for c in out.objects(r,E.resultContent)}
    assert claims=={F.conditionalJointExposure}
    assert not list(out.subjects(RDF.type,E.FinancialLossEvent))
    assert not list(out.subjects(RDF.type,E.EconomicActivity))
    assert not list(out.subjects(E.hasEvidence,None))


def test_removed_joint_risk_premise_blocks_deduction(finance):
    g=Graph();g+=finance
    g.remove((F.aggregationApplication,E.applicationPremise,F.premiseDependence))
    out=run_scoped(g)
    assert not list(out.subjects(E.resultApplication,F.aggregationApplication))


def test_model_mismatch_blocks_deduction(finance):
    out=run_scoped(finance)
    assert not list(out.subjects(E.resultApplication,F.alternativeApplication))


def test_scoped_reasoner_does_not_mutate_source_kg(finance):
    snapshot=set(finance)
    run_scoped(finance)
    assert snapshot==set(finance)
