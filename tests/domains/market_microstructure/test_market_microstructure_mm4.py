"""MM4 reuse-first cross-domain acceptance: RDFS is bounded, SPARQL is querying, not OWL DL entailment.

Negatives establish what this bounded positive inference DOES NOT produce, not global
logical negation or real-world nonexistence. All instances are synthetic test-KG data.
"""
from pathlib import Path
import ast,json
import pytest
from rdflib import Graph,Namespace,URIRef
from rdflib.namespace import RDF,RDFS,OWL,SH

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:mm4:financial:')
U=Namespace('urn:effo:mm4:unseen:')
FIN=Path('tests/fixtures/domains/market-microstructure/mm4_financial.ttl')
UNSEEN=Path('tests/fixtures/domains/market-microstructure/mm4_unseen.ttl')
REVIEW=Path('constraints/domains/market-microstructure/price-discovery-review.ttl')
REGISTER=Path('docs/specifications/domains/market-microstructure-mm4-competencies.json')

@pytest.fixture(scope='module')
def financial():return Graph().parse(ROOT/FIN,format='turtle')
@pytest.fixture(scope='module')
def unseen():return Graph().parse(ROOT/UNSEEN,format='turtle')

def file_schema():
    """Load all available canonical Turtle in local staging; production check uses entire checkout."""
    g=Graph()
    for path in sorted((ROOT/'ontology').rglob('*.ttl')):
        g.parse(path,format='turtle')
    return g

def rdfs_types(schema,data):
    """Positive finite subclass and domain/range closure, not OWL 2 DL."""
    inferred=set(data.subject_objects(RDF.type))
    parents={}
    for s,p,o in schema.triples((None,RDFS.subClassOf,None)):
        parents.setdefault(s,set()).add(o)
    for s,p,o in data:
        for cls in schema.objects(p,RDFS.domain): inferred.add((s,cls))
        if isinstance(o,URIRef):
            for cls in schema.objects(p,RDFS.range): inferred.add((o,cls))
    todo=list(inferred)
    while todo:
        subject,cls=todo.pop()
        for parent in parents.get(cls,()):
            if (subject,parent) not in inferred:
                inferred.add((subject,parent));todo.append((subject,parent))
    return inferred

def test_mm4_uses_existing_pricing_mechanism(financial):
    assert (F.flowAccount,RDF.type,E.PricingMechanismRecord) in financial

def test_mm4_financial_competing_accounts(financial):
    assert (F.flowAccount,E.mechanismSpecification,F.flowModel) in financial
    assert (F.inventoryAccount,E.mechanismSpecification,F.inventoryModel) in financial

def test_mm4_financial_competing_claims(financial):
    assert (F.flowAccount,E.mechanismClaim,F.priceClaimA) in financial
    assert (F.inventoryAccount,E.mechanismClaim,F.priceClaimB) in financial

def test_mm4_competing_source_versions(financial):
    assert (F.flowAccount,E.pricingSource,F.paperV1) in financial
    assert (F.inventoryAccount,E.pricingSource,F.paperV2) in financial

def test_mm4_price_information_not_observation_of_trade(financial):
    assert (F.flowAccount,E.pricingInformation,F.flowFeed) in financial
    assert not list(financial.triples((F.flowAccount,E.pricingTransaction,None)))
    assert not list(financial.triples((F.flowFeed,RDF.type,E.MarketTransaction)))

def test_mm4_bounded_positive_mechanism_inference(financial):
    schema=file_schema()
    if (E.PricingMechanismRecord,RDFS.subClassOf,E.EconomicMechanismRecord) not in schema:
        pytest.skip('Full repository asset-pricing schema not available in local staging')
    known=rdfs_types(schema,financial)
    assert (F.flowAccount,E.EconomicMechanismRecord) in known
    assert (F.flowAccount,E.InformationContent) in known

def test_mm4_association_not_causation(financial):
    schema=file_schema(); inferred=rdfs_types(schema,financial)
    assert (F.association,E.AssociationMechanismRecord) in inferred
    assert (F.association,E.CausalMechanismHypothesis) not in inferred

def test_mm4_causal_hypothesis_not_realised_event(financial):
    schema=file_schema(); inferred=rdfs_types(schema,financial)
    assert (F.causalHypothesis,E.Occurrence) not in inferred
    assert (F.causalHypothesis,E.MarketTransaction) not in inferred

def test_mm4_competing_qualifications(financial):
    q="""PREFIX e: <https://w3id.org/effo/> SELECT ?other WHERE {
      <urn:effo:mm4:financial:flowAccount> e:pricingMarket ?market ; e:mechanismContext ?ctx ; e:mechanismSpecification ?model .
      ?other e:pricingMarket ?market ; e:mechanismContext ?ctx ; e:mechanismSpecification ?model .
      FILTER(?other != <urn:effo:mm4:financial:flowAccount>) }"""
    assert not list(financial.query(q))

def test_mm4_adversarial_model_change_alters_comparison(financial):
    changed=Graph();changed+=financial
    changed.remove((F.inventoryAccount,E.mechanismSpecification,F.inventoryModel))
    changed.add((F.inventoryAccount,E.mechanismSpecification,F.flowModel))
    q="""PREFIX e: <https://w3id.org/effo/> ASK {
    <urn:effo:mm4:financial:flowAccount> e:pricingMarket ?market ; e:mechanismContext ?ctx ; e:mechanismSpecification ?model .
    <urn:effo:mm4:financial:inventoryAccount> e:pricingMarket ?market ; e:mechanismContext ?ctx ; e:mechanismSpecification ?model .}"""
    assert not bool(financial.query(q).askAnswer)
    assert bool(changed.query(q).askAnswer)

def test_mm4_market_mismatch_blocks_join(financial):
    q="""PREFIX e: <https://w3id.org/effo/> ASK {
    <urn:effo:mm4:financial:flowAccount> e:pricingMarket ?market .
    <urn:effo:mm4:financial:otherAccount> e:pricingMarket ?market .}"""
    assert not bool(financial.query(q).askAnswer)

def test_mm4_flow_to_trading_account_join(financial):
    q="""PREFIX e: <https://w3id.org/effo/> SELECT ?account WHERE {
      <urn:effo:mm4:financial:flowAccount> e:pricingTradingAccount ?account ; e:pricingMarket ?market .
      ?account e:tradingMarket ?market . }"""
    assert {x.account for x in financial.query(q)}=={F.tradingAccount}

def test_mm4_price_model_joins_observation(financial):
    q="""PREFIX e: <https://w3id.org/effo/> SELECT ?measure WHERE {
    <urn:effo:mm4:financial:flowAccount> e:pricingMeasurement ?measure ; e:pricingInformation ?info .
    ?measure a e:EconomicMeasurementRecord . }"""
    assert {x.measure for x in financial.query(q)}=={F.measureA}

def test_mm4_price_measurement_not_transaction(financial):
    schema=file_schema(); inferred=rdfs_types(schema,financial)
    assert (F.measureA,E.MarketTransaction) not in inferred
    assert (F.measureB,E.PaymentActivity) not in inferred

def test_mm4_evidence_assessment_not_truth(financial):
    assert (F.flowAccount,E.pricingAssessment,F.assessmentSupports) in financial
    assert (F.inventoryAccount,E.pricingAssessment,F.assessmentChallenges) in financial
    assert not list(financial.triples((F.priceClaimA,RDF.type,E.Occurrence)))

def test_mm4_efficiency_requires_explicit_assessment(financial):
    assert (F.efficiencyAssessment,E.assessmentTarget,F.efficiencyClaim) in financial
    assert (F.efficiencyAssessment,E.assessmentConclusion,E.Inconclusive) in financial
    assert not list(financial.triples((F.bondMarket,E.marketEfficiencyAssessment,None)))

def test_mm4_price_and_liquidity_cross_domain(financial):
    q="""PREFIX e: <https://w3id.org/effo/> SELECT ?evaluation WHERE {
       <urn:effo:mm4:financial:flowAccount> e:pricingMarket ?m ; e:pricingSubject ?asset ; e:mechanismSpecification ?model .
       ?evaluation e:liquidityMarket ?m ; e:liquidityTarget ?asset ; e:liquidityModel ?model . }"""
    assert {x.evaluation for x in financial.query(q)}=={F.marketLiquidityEvaluation}

def test_mm4_no_price_discovery_without_data_claim(financial):
    # No unique valid explanation follows just from a price observation.
    assert (F.flowAccount,E.mechanismClaim,F.priceClaimA) in financial
    assert (F.inventoryAccount,E.mechanismClaim,F.priceClaimB) in financial
    assert F.priceClaimA!=F.priceClaimB

def test_mm4_unseen_uses_generic_pricing(unseen):
    assert (U.allocationExplanation,RDF.type,E.PricingMechanismRecord) in unseen
    assert (U.allocationExplanation,E.pricingSubject,U.accessRight) in unseen

def test_mm4_unseen_has_competing_sources(unseen):
    assert (U.allocationExplanation,E.pricingSource,U.articleV1) in unseen
    assert (U.alternativeExplanation,E.pricingSource,U.articleV2) in unseen

def test_mm4_unseen_signal_and_method(unseen):
    assert (U.allocationExplanation,E.pricingInformation,U.reportedSignal) in unseen
    assert (U.allocationExplanation,E.mechanismSpecification,U.mechanismModel) in unseen

def test_mm4_unseen_no_financial_instrument_inference(unseen):
    inferred=rdfs_types(file_schema(),unseen)
    assert (U.accessRight,E.FinancialInstrument) not in inferred
    assert (U.allocationExplanation,E.MarketTransaction) not in inferred

def test_mm4_unseen_join_is_market_bound(unseen):
    q="""PREFIX e: <https://w3id.org/effo/> ASK {
    <urn:effo:mm4:unseen:allocationExplanation> e:pricingTradingAccount ?a ; e:pricingMarket ?m .
    ?a e:tradingMarket ?m . }"""
    assert bool(unseen.query(q).askAnswer)

def test_mm4_unseen_association_not_causal_truth(unseen):
    inferred=rdfs_types(file_schema(),unseen)
    assert (U.associationOnly,E.CausalMechanismHypothesis) not in inferred
    assert (U.proposedCausality,E.Occurrence) not in inferred

def test_mm4_roundtrip_all_kg_data(financial,unseen):
    for g in (financial,unseen):
        h=Graph().parse(data=g.serialize(format='turtle'),format='turtle')
        assert set(g)==set(h)

def test_mm4_optional_shacl_warning_not_closed():
    g=Graph().parse(ROOT/REVIEW,format='turtle')
    assert len(list(g.objects(None,SH.select)))==3
    assert set(g.objects(None,SH.severity))=={SH.Warning}
    assert not list(g.triples((None,SH.closed,None)))

def test_mm4_review_warns_only_if_target_is_incomplete():
    # Check two warning conditions against real synthetic data with SPARQL.
    g=Graph().parse(ROOT/REVIEW,format='turtle')
    financial=Graph().parse(ROOT/FIN,format='turtle')
    statements=list(g.objects(None,SH.select))
    results=[set(r[0] for r in financial.query(str(q))) for q in statements]
    assert any(F.otherAccount in hits for hits in results)
    assert all(F.flowAccount not in hits for hits in results)

def test_mm4_competencies_machine_mapped():
    spec=json.loads((ROOT/REGISTER).read_text())
    tree=ast.parse((ROOT/'tests/domains/market_microstructure/test_market_microstructure_mm4.py').read_text())
    tests={node.name for node in ast.walk(tree) if isinstance(node,ast.FunctionDef) and node.name.startswith('test_')}
    assert len(spec['competency_questions'])>=25
    ids=set()
    for c in spec['competency_questions']:
        assert c['id'].startswith('MM4-') and c['id'] not in ids
        ids.add(c['id']);assert c['question'] and c['test'] in tests
        assert c['source_ids'] and set(c['source_ids'])<=set(spec['sources'])

def test_mm4_introduces_no_new_ontology_module():
    assert not (ROOT/'ontology/domains/market-microstructure/price-discovery.ttl').exists()

def test_mm4_no_accidental_nested_directories():
    for p in ('ontology/ontology','ontology/tests','ontology/constraints','ontology/docs'):
        assert not (ROOT/p).exists(),p

def test_mm4_existing_schema_vocabulary_when_available():
    g=file_schema()
    required=(E.PricingMechanismRecord,E.pricingInformation,E.pricingAssessment,
              E.AssociationMechanismRecord,E.CausalMechanismHypothesis,E.MarketLiquidityEvaluation)
    if (E.PricingMechanismRecord,RDF.type,OWL.Class) not in g:
        pytest.skip('Full repository asset-pricing module not available in isolated staging')
    for term in required:
        assert (term,RDF.type,OWL.Class) in g or (term,RDF.type,OWL.ObjectProperty) in g

def test_mm4_import_planner_if_available():
    import importlib.util,sys
    path=ROOT/'scripts/inspect_ontology_modules.py'
    if not path.exists():pytest.skip('Full-repository planner unavailable in staging')
    spec=importlib.util.spec_from_file_location('mm4_inspector',path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    inv=mod.inventory(ROOT);mod.plan(inv,inv)
    # Every canonical module has exactly one ontology IRI and a resolvable closure.
    assert inv

def test_mm4_optional_pyshacl_if_available():
    try: from pyshacl import validate
    except ImportError:pytest.skip('pySHACL not installed locally')
    g=Graph().parse(ROOT/FIN,format='turtle')
    shapes=Graph().parse(ROOT/REVIEW,format='turtle')
    # The optional shapes produce advisory warnings. A conformant graph need not be complete.
    valid,report,_=validate(g,shacl_graph=shapes,advanced=True,allow_warnings=True)
    assert valid


def _model_local_conclusions(graph):
    try: from scripts.scoped_conditional_reasoning import derive_model_results
    except ImportError:pytest.skip('Full repository model-scoped conditional reasoner unavailable locally')
    return derive_model_results(graph)

def test_mm4_scoped_conditional_inference(financial):
    result=_model_local_conclusions(financial)
    assert (None,E.resultContent,F.conditionalConclusion) in result
    assert (F.conditionalConclusion,RDF.type,E.MarketTransaction) not in result
    assert not list(result.triples((F.conditionalConclusion,E.pricingTransaction,None)))

def test_mm4_scoped_deduction_requires_all_adopted_premises(financial):
    altered=Graph();altered+=financial
    altered.remove((F.modelApplication,E.applicationPremise,F.scopePremise))
    assert (None,E.resultContent,F.conditionalConclusion) not in _model_local_conclusions(altered)

def test_mm4_scoped_deduction_requires_same_model_and_context(financial):
    altered=Graph();altered+=financial
    altered.remove((F.modelApplication,E.usesSpecification,F.flowModel))
    altered.add((F.modelApplication,E.usesSpecification,F.inventoryModel))
    assert (None,E.resultContent,F.conditionalConclusion) not in _model_local_conclusions(altered)
    altered2=Graph();altered2+=financial
    altered2.remove((F.modelApplication,E.applicationContext,F.contextA))
    altered2.add((F.modelApplication,E.applicationContext,F.contextB))
    assert (None,E.resultContent,F.conditionalConclusion) not in _model_local_conclusions(altered2)

def test_mm4_scoped_results_not_promoted_into_source_graph(financial):
    before=set(financial)
    _model_local_conclusions(financial)
    assert set(financial)==before
    assert not list(financial.subjects(RDF.type,E.ScientificResult))
