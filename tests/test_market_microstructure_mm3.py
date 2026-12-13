"""MM3 source-qualified evaluations. Bounded RDFS and SPARQL are not OWL DL or world truth."""
from __future__ import annotations
import ast,json
from pathlib import Path
import pytest
from rdflib import Graph,Namespace,URIRef,BNode
from rdflib.namespace import RDF,RDFS,OWL,SH

ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:mm3:financial:')
U=Namespace('urn:effo:mm3:unseen:')
MODULE=Path('ontology/domains/market-microstructure/execution-liquidity.ttl')
FIN=Path('tests/fixtures/domains/market-microstructure/mm3_financial.ttl')
UNSEEN=Path('tests/fixtures/domains/market-microstructure/mm3_unseen.ttl')
REVIEW=Path('constraints/domains/market-microstructure/execution-liquidity-review.ttl')
REGISTER=Path('docs/specifications/domains/market-microstructure-mm3-competencies.json')
CLASSES={E.ExecutionEvaluationRecord,E.MarketLiquidityEvaluation}
PROPS={E[x] for x in ('executionInterest','executionTradingAccount','executionObservedTransaction','executionMeasurement','executionBenchmark','executionAssessment','executionModel','executionContext','executionSource','liquidityTarget','liquidityMarket','liquidityMeasurement','liquidityMethod','liquidityAssessment','liquidityModel','liquidityContext','liquiditySource')}
IRI=URIRef('https://w3id.org/effo/ontology/domains/market-microstructure/execution-liquidity')
IMP={URIRef('https://w3id.org/effo/ontology/domains/market-microstructure/trading-interests'),URIRef('https://w3id.org/effo/ontology/core/measurement')}

def parse(path):return Graph().parse(ROOT/path,format='turtle')

@pytest.fixture(scope='module')
def tbox():return parse(MODULE)

@pytest.fixture(scope='module')
def financial():return parse(FIN)

@pytest.fixture(scope='module')
def unseen():return parse(UNSEEN)

def closure(schema,data):
    """Positive domain/range/subclass closure; not an OWL-complete reasoner."""
    types=set(data.subject_objects(RDF.type)); parents={}
    for s,p,o in (schema+data).triples((None,RDFS.subClassOf,None)):
        parents.setdefault(s,set()).add(o)
    for s,p,o in data:
        types.update((s,c) for c in schema.objects(p,RDFS.domain))
        if isinstance(o,(URIRef,BNode)):
            types.update((o,c) for c in schema.objects(p,RDFS.range))
    work=list(types)
    while work:
        s,c=work.pop()
        for p in parents.get(c,()):
            if (s,p) not in types:types.add((s,p));work.append((s,p))
    return types

def test_mm3_declared_imports(tbox):
    assert set(tbox.subjects(RDF.type,OWL.Ontology))=={IRI}
    assert set(tbox.objects(IRI,OWL.imports))==IMP

def test_mm3_information_level_classes(tbox):
    assert set(tbox.subjects(RDF.type,OWL.Class))==CLASSES
    assert all((cls,RDFS.subClassOf,E.InformationContent) in tbox for cls in CLASSES)
    assert set(tbox.subjects(RDF.type,OWL.ObjectProperty))==PROPS

def test_mm3_no_named_individuals(tbox):
    assert not list(tbox.subjects(RDF.type,OWL.NamedIndividual))

def test_mm3_labelled_reusable_terms(tbox):
    for term in PROPS|CLASSES:
        assert list(tbox.objects(term,RDFS.label)) and list(tbox.objects(term,RDFS.comment))
    assert all(len(set(tbox.objects(p,RDFS.domain)))==1 and len(set(tbox.objects(p,RDFS.range)))==1 for p in PROPS)

def test_mm3_no_numeric_or_rigid_axioms(tbox):
    assert not list(tbox.subjects(RDF.type,OWL.DatatypeProperty))
    forbidden=(OWL.disjointWith,OWL.equivalentClass,OWL.sameAs,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.someValuesFrom,OWL.allValuesFrom,OWL.propertyChainAxiom)
    assert all(not list(tbox.triples((None,p,None))) for p in forbidden)

def test_mm3_no_axioms_for_causal_facts(tbox):
    assert not list(tbox.subjects(RDF.type,OWL.TransitiveProperty))
    assert not list(tbox.triples((None,OWL.inverseOf,None)))

def test_mm3_predicted_cost_not_actual_transaction(tbox,financial):
    inferred=closure(tbox,financial)
    assert (F.executionEstimate,E.ExecutionEvaluationRecord) in inferred
    assert (F.executionEstimate,E.InformationContent) in inferred
    assert (F.executionEstimate,E.MarketTransaction) not in inferred
    assert (F.interestA,E.MarketTransaction) not in inferred

def test_mm3_explicit_transaction_has_distinct_range(tbox,financial):
    inferred=closure(tbox,financial)
    assert (F.independentlyVerifiedTrade,E.MarketTransaction) in inferred
    assert (F.evidencedExecution,E.ExecutionEvaluationRecord) in inferred
    assert (F.evidencedExecution,E.MarketTransaction) not in inferred

def test_mm3_no_unwarranted_payment_settlement(tbox,financial):
    inferred=closure(tbox,financial)
    for resource in (F.interestA,F.executionEstimate,F.independentlyVerifiedTrade):
        assert (resource,E.PaymentActivity) not in inferred
        assert (resource,E.SettlementActivity) not in inferred

def test_mm3_cross_domain_trading_interest_join(financial):
    q='''PREFIX e: <https://w3id.org/effo/>
    SELECT ?evaluation WHERE {
       ?evaluation e:executionInterest ?interest ; e:executionTradingAccount ?account .
       ?interest e:interestTradingAccount ?account .
       ?account e:tradingMarket ?market .
       FILTER(?market = <urn:effo:mm3:financial:bondMarket>)
    }'''
    assert {row.evaluation for row in financial.query(q)}=={F.executionEstimate,F.executionAlternative,F.evidencedExecution}

def test_mm3_no_closed_taxonomy(tbox):
    assert not list(tbox.subjects(RDF.type,OWL.Restriction))
    assert len(CLASSES)==2

def test_mm3_competing_models_and_sources(financial):
    assert (F.executionEstimate,E.executionModel,F.modelA) in financial
    assert (F.executionAlternative,E.executionModel,F.modelB) in financial
    assert (F.executionEstimate,E.executionSource,F.studyV1) in financial
    assert (F.executionAlternative,E.executionSource,F.studyV2) in financial

def test_mm3_scope_qualified_cost_comparison(financial):
    q='''PREFIX e: <https://w3id.org/effo/> SELECT ?other WHERE {
       <urn:effo:mm3:financial:executionEstimate> e:executionBenchmark ?bench ;
         e:executionContext ?ctx ; e:executionModel ?m .
       ?other e:executionBenchmark ?bench ; e:executionContext ?ctx ; e:executionModel ?m .
       FILTER(?other != <urn:effo:mm3:financial:executionEstimate>)
    }'''
    assert not list(financial.query(q))

def test_mm3_adversarial_model_mismatch(financial):
    changed=Graph();changed+=financial
    changed.remove((F.executionAlternative,E.executionModel,F.modelB))
    changed.add((F.executionAlternative,E.executionModel,F.modelA))
    q='''PREFIX e: <https://w3id.org/effo/> SELECT ?other WHERE {
      <urn:effo:mm3:financial:executionEstimate> e:executionBenchmark ?bench ;
        e:executionContext ?ctx ; e:executionModel ?m .
      ?other e:executionBenchmark ?bench ; e:executionContext ?ctx ; e:executionModel ?m .
      FILTER(?other = <urn:effo:mm3:financial:executionAlternative>) }'''
    assert list(changed.query(q))

def test_mm3_liquidity_not_book_specific(tbox,unseen):
    inferred=closure(tbox,unseen)
    assert (U.allocationAccessEvaluation,E.MarketLiquidityEvaluation) in inferred
    assert (U.allocationAccessEvaluation,E.InformationContent) in inferred
    assert not list(unseen.triples((U.allocationAccessEvaluation,E.viewInterest,None)))

def test_mm3_multiple_liquidity_methods(financial):
    assert (F.liquidityMarketA,E.liquidityMethod,F.spreadMethod) in financial
    assert (F.liquidityMarketB,E.liquidityMethod,F.depthMethod) in financial
    assert (F.liquidityMarketA,E.liquidityMeasurement,F.spreadRecord) in financial
    assert (F.liquidityMarketB,E.liquidityMeasurement,F.depthRecord) in financial

def test_mm3_cost_records_are_information(tbox,financial):
    inferred=closure(tbox,financial)
    assert (F.estimatedSlippage,E.EconomicMeasurementRecord) in inferred
    assert (F.retrospectiveCost,E.EconomicMeasurementRecord) in inferred
    assert (F.estimatedSlippage,E.MarketTransaction) not in inferred

def test_mm3_provenance_not_certification(tbox,financial):
    inferred=closure(tbox,financial)
    assert (F.studyV1,E.SourceVersion) in inferred
    assert (F.reviewA,E.EvidenceAssessment) in inferred
    assert (F.reviewA,E.MarketTransaction) not in inferred

def test_mm3_no_transaction_from_liquidity(tbox,financial):
    inferred=closure(tbox,financial)
    for resource in (F.liquidityMarketA,F.liquidityMarketB):
        assert (resource,E.MarketTransaction) not in inferred
        assert (resource,E.PaymentActivity) not in inferred

def test_mm3_unseen_cross_domain_query(unseen):
    q='''PREFIX e: <https://w3id.org/effo/> SELECT ?evaluation WHERE {
       ?evaluation e:executionInterest ?interest ; e:executionTradingAccount ?a .
       ?interest e:interestTradingAccount ?a .
       ?a e:tradingSubject <urn:effo:mm3:unseen:conservationEntitlement> .
    }'''
    assert {r.evaluation for r in unseen.query(q)}=={U.allocationCostEvaluation}

def test_mm3_unseen_metric_infers_information_record(tbox,unseen):
    inferred=closure(tbox,unseen)
    assert (U.predictedQueueDelay,E.EconomicMeasurementRecord) in inferred
    assert (U.allocationCostEvaluation,E.ExecutionEvaluationRecord) in inferred

def test_mm3_unseen_metric_not_financial_loss(tbox,unseen):
    inferred=closure(tbox,unseen)
    assert (U.predictedQueueDelay,E.FinancialLossEvent) not in inferred
    assert (U.conservationEntitlement,E.FinancialInstrument) not in inferred

def test_mm3_distinct_unseen_source_versions(unseen):
    assert (U.allocationAccessEvaluation,E.liquiditySource,U.articleV1) in unseen
    assert (U.competingEvaluation,E.liquiditySource,U.articleV2) in unseen
    assert U.articleV1!=U.articleV2

def test_mm3_unseen_roundtrip(unseen):
    restore=Graph().parse(data=unseen.serialize(format='turtle'),format='turtle')
    assert set(restore)==set(unseen)

def test_mm3_shacl_review_is_optional():
    g=parse(REVIEW)
    assert len(list(g.objects(None,SH.select)))==3
    assert set(g.objects(None,SH.severity))=={SH.Warning}
    assert not list(g.triples((None,SH.closed,None)))

def test_mm3_execution_interest_is_description_only(tbox):
    assert (E.executionInterest,RDFS.range,E.TradingInterestRecord) in tbox
    assert (E.executionObservedTransaction,RDFS.range,E.MarketTransaction) in tbox
    assert (E.executionInterest,RDFS.range,E.MarketTransaction) not in tbox

def test_mm3_market_specific_join(financial):
    q='''PREFIX e: <https://w3id.org/effo/> SELECT ?liquidity WHERE {
      ?liquidity e:liquidityMarket ?market .
      ?account e:tradingMarket ?market ; e:tradingSubject ?asset .
      ?liquidity e:liquidityTarget ?asset .
    }'''
    assert {r.liquidity for r in financial.query(q)}=={F.liquidityMarketA,F.liquidityMarketB}

def test_mm3_unseen_no_financial_classification(tbox,unseen):
    inferred=closure(tbox,unseen)
    assert (U.conservationEntitlement,E.FinancialInstrument) not in inferred
    assert (U.allocationAccessEvaluation,E.MarketLiquidityEvaluation) in inferred

def test_mm3_market_mutation_blocks_join(financial):
    changed=Graph();changed+=financial
    changed.remove((F.accountA,E.tradingMarket,F.bondMarket))
    changed.add((F.accountA,E.tradingMarket,F.irrelevantMarket))
    q='''PREFIX e: <https://w3id.org/effo/> ASK {
      <urn:effo:mm3:financial:accountA> e:tradingMarket ?market .
      <urn:effo:mm3:financial:liquidityMarketA> e:liquidityMarket ?market .
    }'''
    assert not bool(changed.query(q))

def test_mm3_evaluations_have_distinct_context(financial):
    assert (F.liquidityMarketA,E.liquidityContext,F.sessionMorning) in financial
    assert (F.liquidityMarketB,E.liquidityContext,F.sessionAfternoon) in financial

def test_mm3_unseen_model_qualified(unseen):
    assert (U.allocationCostEvaluation,E.executionModel,U.ecologicalModel) in unseen
    assert (U.competingEvaluation,E.liquidityModel,U.alternativeModel) in unseen

def test_mm3_warning_queries_open_world():
    text=(ROOT/REVIEW).read_text()
    assert 'absence is not evidence' in text.lower()
    assert all('NOT EXISTS' in str(x) for x in parse(REVIEW).objects(None,SH.select))

def test_mm3_register_maps_to_tests():
    spec=json.loads((ROOT/REGISTER).read_text(encoding='utf-8'))
    source_ids=set(spec['sources'])
    tree=ast.parse(Path(__file__).read_text())
    tests={node.name for node in ast.walk(tree) if isinstance(node,ast.FunctionDef) and node.name.startswith('test_')}
    questions=spec['competency_questions']
    assert len(questions)==33
    assert len({q['id'] for q in questions})==33
    assert all(q['test'] in tests and set(q['source_ids'])<=source_ids for q in questions)
    assert len(source_ids)==10

def test_mm3_optional_pyshacl_review():
    pyshacl=pytest.importorskip('pyshacl')
    data=Graph().parse(data='''@prefix e: <https://w3id.org/effo/> .
      <urn:mm3:uncited> a e:MarketLiquidityEvaluation ; e:liquidityTarget <urn:target> .''',format='turtle')
    _,report,_=pyshacl.validate(data,shacl_graph=parse(REVIEW),inference='none',advanced=True)
    assert SH.Warning in set(report.objects(None,SH.resultSeverity))

def test_mm3_full_import_planner_optional():
    try:
        from scripts.inspect_ontology_modules import inventory,plan
    except ImportError:pytest.skip('Only isolated market microstructure package staged')
    modules=inventory(ROOT)
    order=plan(modules,[str(IRI)])
    assert order[-1]['iri']==str(IRI)
    assert {str(iri) for iri in IMP} <= {item['iri'] for item in order}
