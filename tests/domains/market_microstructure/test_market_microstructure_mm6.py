"""MM6 reuse-first market fragmentation and routing acceptance tests.

All ABox examples are fictional. Negative RDF/SPARQL tests are bounded regression
checks, not OWL closed-world conclusions. No modelled route is proven optimal.
"""
import ast
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
from rdflib.namespace import SH

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:mm6:financial:')
U=Namespace('urn:effo:mm6:unseen:')
DIR=ROOT/'tests/fixtures/domains/market-microstructure'
REVIEW=ROOT/'constraints/domains/market-microstructure/fragmentation-routing-review.ttl'
REGISTER=ROOT/'docs/specifications/domains/market-microstructure-mm6-competencies.json'

@pytest.fixture(scope='module')
def financial():return Graph().parse(DIR/'mm6_financial.ttl',format='turtle')
@pytest.fixture(scope='module')
def unseen():return Graph().parse(DIR/'mm6_unseen.ttl',format='turtle')

def ask(g,q):return bool(g.query('PREFIX e: <https://w3id.org/effo/> ASK { '+q+' }').askAnswer)

def scoped_reasoner():
 try:
  from scripts.scoped_conditional_reasoning import derive_model_results
 except ImportError:
  pytest.skip('Full repository scoped reasoner not available in partial staging')
 return derive_model_results

def test_financial_fixture_loads(financial):assert len(financial)>85

def test_unseen_fixture_loads(unseen):assert len(unseen)>45

def test_two_venues_one_market(financial):
 assert ask(financial,'<urn:effo:mm6:financial:mechanismLit> e:mechanismMarket ?m . <urn:effo:mm6:financial:mechanismDealer> e:mechanismMarket ?m .')
 assert set(financial.objects(F.mechanismLit,E.mechanismVenue))=={F.venueLit}
 assert set(financial.objects(F.mechanismDealer,E.mechanismVenue))=={F.venueDealer}

def test_one_subject_two_venue_accounts(financial):
 assert ask(financial,'<urn:effo:mm6:financial:tradingLit> e:tradingSubject ?s ; e:tradingMarket ?m . <urn:effo:mm6:financial:tradingDealer> e:tradingSubject ?s ; e:tradingMarket ?m .')

@pytest.mark.parametrize('interest,mechanism,account',[(F.litQuote,F.mechanismLit,F.tradingLit),(F.dealerQuote,F.mechanismDealer,F.tradingDealer)])
def test_interests_do_not_escape_venue(financial,interest,mechanism,account):
 assert (interest,E.interestMechanism,mechanism) in financial
 assert (interest,E.interestTradingAccount,account) in financial

@pytest.mark.parametrize('view,mechanism,interest',[(F.viewLit,F.mechanismLit,F.litQuote),(F.viewDealer,F.mechanismDealer,F.dealerQuote)])
def test_views_retain_venue_scope(financial,view,mechanism,interest):
 assert (view,E.viewMechanism,mechanism) in financial
 assert (view,E.viewInterest,interest) in financial

@pytest.mark.parametrize('evaluation,interest,source',[(F.executionLit,F.litQuote,F.sourceLit),(F.executionDealer,F.dealerQuote,F.sourceDealer)])
def test_routing_evaluations_are_attributed(financial,evaluation,interest,source):
 assert (evaluation,E.executionInterest,interest) in financial
 assert (evaluation,E.executionSource,source) in financial

@pytest.mark.parametrize('evaluation,model',[(F.executionLit,F.modelRouter),(F.executionDealer,F.modelInventory)])
def test_route_comparisons_retain_distinct_models(financial,evaluation,model):
 assert (evaluation,E.executionModel,model) in financial

def test_route_models_do_not_silently_agree(financial):
 assert not ask(financial,'<urn:effo:mm6:financial:executionLit> e:executionModel ?m . <urn:effo:mm6:financial:executionDealer> e:executionModel ?m .')

def test_mismatch_market_blocks_join(financial):
 assert not ask(financial,'<urn:effo:mm6:financial:mechanismLit> e:mechanismMarket ?m . <urn:effo:mm6:financial:otherMarketMechanism> e:mechanismMarket ?m .')

def test_counterfactual_market_reassignment_changes_join(financial):
 changed=Graph();changed+=financial
 changed.remove((F.otherMarketMechanism,E.mechanismMarket,F.unrelatedMarket))
 changed.add((F.otherMarketMechanism,E.mechanismMarket,F.market))
 q='<urn:effo:mm6:financial:mechanismLit> e:mechanismMarket ?m . <urn:effo:mm6:financial:otherMarketMechanism> e:mechanismMarket ?m .'
 assert not ask(financial,q) and ask(changed,q)

def test_versioned_quote_revisions_do_not_overwrite(financial):
 assert (F.revisedLitQuote,E.interestRevises,F.litQuote) in financial
 assert (F.litQuote,E.interestSource,F.sourceLit) in financial
 assert (F.revisedLitQuote,E.interestSource,F.sourceRevision) in financial

def test_no_actual_trade_from_routing(financial):
 assert not list(financial.subjects(RDF.type,E.MarketTransaction))
 assert not list(financial.subjects(RDF.type,E.PaymentActivity))
 assert not list(financial.subjects(RDF.type,E.SettlementActivity))

def test_no_implied_optimality_or_efficiency(financial):
 assert not list(financial.triples((F.market,E.marketEfficiencyAssessment,None)))
 assert not list(financial.triples((F.market,E.marketNoArbitrageAssessment,None)))
 assert (F.claimBestRoute,RDF.type,E.Proposition) in financial

def test_routing_plan_distinct_from_execution(financial):
 assert (F.tradingLit,E.tradingPlan,F.plan) in financial
 assert (F.tradingDealer,E.tradingPlan,F.altPlan) in financial
 assert (F.plan,RDF.type,E.MarketTransaction) not in financial

def test_venue_liquidity_has_model_and_context(financial):
 assert (F.liquidityLit,E.liquidityModel,F.modelRouter) in financial
 assert (F.liquidityDealer,E.liquidityModel,F.modelInventory) in financial
 assert (F.liquidityLit,E.liquidityContext,F.contextLit) in financial
 assert (F.liquidityDealer,E.liquidityContext,F.contextDealer) in financial

def test_execution_and_quote_join_by_interest(financial):
 assert ask(financial,'<urn:effo:mm6:financial:executionLit> e:executionInterest ?i . <urn:effo:mm6:financial:viewLit> e:viewInterest ?i .')

def test_price_explanation_is_model_qualified(financial):
 assert (F.pricingTheory,E.mechanismSpecification,F.modelRouter) in financial
 assert (F.pricingTheory,E.pricingAssessment,F.assessmentLit) in financial

def test_algorithmic_strategy_is_model_plan_not_action(financial):
 assert (F.strategy,RDF.type,E.GameStrategySpecification) in financial
 assert (F.strategy,E.gameStrategySpecificationModel,F.modelRouter) in financial
 assert not list(financial.triples((F.strategy,E.executionObservedTransaction,None)))

def test_unseen_market_has_two_venues(unseen):
 assert ask(unseen,'<urn:effo:mm6:unseen:mechanismA> e:mechanismMarket ?m . <urn:effo:mm6:unseen:mechanismB> e:mechanismMarket ?m .')
 assert (U.mechanismA,E.mechanismVenue,U.siteA) in unseen
 assert (U.mechanismB,E.mechanismVenue,U.siteB) in unseen

def test_unseen_is_not_forced_into_instrument_kind(unseen):
 assert (U.wetlandSlot,RDF.type,E.Entity) in unseen
 assert (U.wetlandSlot,RDF.type,E.FinancialInstrument) not in unseen

def test_unseen_source_model_separation(unseen):
 assert (U.routeA,E.executionSource,U.sourceA) in unseen
 assert (U.routeB,E.executionSource,U.sourceB) in unseen
 assert not ask(unseen,'<urn:effo:mm6:unseen:routeA> e:executionModel ?m . <urn:effo:mm6:unseen:routeB> e:executionModel ?m .')

def test_unseen_cross_domain_strategy(unseen):
 assert (U.strategy,E.gameStrategySpecificationModel,U.modelA) in unseen
 assert (U.priceClaim,E.pricingSubject,U.wetlandSlot) in unseen

def test_unseen_does_not_promote_market_actuality(unseen):
 assert not list(unseen.subjects(RDF.type,E.MarketTransaction))
 assert not list(unseen.subjects(RDF.type,E.SettlementActivity))

def test_routing_rule_positive_conditional(financial):
 output=scoped_reasoner()(financial)
 assert (F.conclusionEligible,RDF.type,E.Proposition) in financial
 assert any(True for _ in output.triples((None,E.resultContent,F.conclusionEligible)))
 assert not list(financial.triples((None,E.resultContent,F.conclusionEligible)))

def test_missing_premise_blocks_conditional(financial):
 changed=Graph();changed+=financial
 changed.remove((F.application,E.applicationPremise,F.premiseComparable))
 assert not list(scoped_reasoner()(changed).triples((None,E.resultContent,F.conclusionEligible)))

def test_wrong_model_blocks_conditional(financial):
 changed=Graph();changed+=financial
 changed.remove((F.application,E.usesSpecification,F.modelRouter))
 changed.add((F.application,E.usesSpecification,F.modelInventory))
 assert not list(scoped_reasoner()(changed).triples((None,E.resultContent,F.conclusionEligible)))

def test_wrong_context_blocks_conditional(financial):
 changed=Graph();changed+=financial
 changed.remove((F.application,E.applicationContext,F.contextCrossVenue))
 changed.add((F.application,E.applicationContext,F.contextDealer))
 assert not list(scoped_reasoner()(changed).triples((None,E.resultContent,F.conclusionEligible)))

def test_unseen_conditional_reasoner(unseen):
 assert any(True for _ in scoped_reasoner()(unseen).triples((None,E.resultContent,U.conclusion)))

def test_unseen_premise_removed_blocks_reasoner(unseen):
 changed=Graph();changed+=unseen
 changed.remove((U.application,E.applicationPremise,U.premise2))
 assert not list(scoped_reasoner()(changed).triples((None,E.resultContent,U.conclusion)))

def test_roundtrip_preserves_graphs(financial,unseen):
 for g in (financial,unseen):
  assert set(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==set(g)

def test_optional_shacl_warning_only():
 g=Graph().parse(REVIEW,format='turtle')
 assert len(list(g.objects(None,SH.select)))==3
 assert set(g.objects(None,SH.severity))=={SH.Warning}
 assert not list(g.triples((None,SH.closed,None)))

def test_shacl_queries_are_syntactically_valid(financial):
 shape=Graph().parse(REVIEW,format='turtle')
 for query in shape.objects(None,SH.select):
  q=str(query).replace('$this','?this')
  list(financial.query(q))

def test_register_links_actual_tests():
 spec=json.loads(REGISTER.read_text(encoding='utf-8'))
 tree=ast.parse((ROOT/'tests/domains/market_microstructure/test_market_microstructure_mm6.py').read_text(encoding='utf-8'))
 tests={x.name for x in ast.walk(tree) if isinstance(x,ast.FunctionDef) and x.name.startswith('test_')}
 ids=set()
 assert len(spec['competency_questions'])>=30
 for item in spec['competency_questions']:
  assert item['id'].startswith('MM6-') and item['id'] not in ids
  ids.add(item['id'])
  assert item['test'] in tests
  assert item['source_ids'] and set(item['source_ids'])<=set(spec['sources'])
  assert item['question']

def test_mm6_adds_no_canonical_vocab():
 assert not (ROOT/'ontology/domains/market-microstructure/fragmentation-routing.ttl').exists()

def test_no_misplaced_directory_nesting():
 for bad in ('ontology/ontology','ontology/tests','ontology/constraints','ontology/docs'):
  assert not (ROOT/bad).exists()

def test_repo_module_import_planner_when_available():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Full repo ontology planner unavailable in local ZIP staging')
 modules=inventory(ROOT)
 plan(modules,list(modules))

def test_full_repo_game_vocabulary_when_available():
 target=ROOT/'ontology/domains/game-theory/game-theory.ttl'
 if not target.exists():pytest.skip('Full repo game-theory TBox unavailable in local ZIP staging')
 g=Graph().parse(target,format='turtle')
 assert (E.GameStrategySpecification,RDF.type,OWL.Class) in g
 assert (E.gameStrategySpecificationModel,RDF.type,OWL.ObjectProperty) in g

def test_pyshacl_when_available(financial):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL not installed in local staging')
 sh=Graph().parse(REVIEW,format='turtle')
 conforms,_,_=validate(financial,shacl_graph=sh,advanced=True)
 assert conforms
