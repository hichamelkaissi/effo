"""MM5: reuse-first strategic trading, market-making and asymmetric-information competencies.

All instance data are fictional KG fixtures. Positive RDFS closure and SPARQL are
not OWL DL entailment; absence is a bounded negative regression, not closed-world fact.
"""
from pathlib import Path
import ast, json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:mm5:financial:')
U=Namespace('urn:effo:mm5:unseen:')
FIN=ROOT/'tests/fixtures/domains/market-microstructure/mm5_financial.ttl'
UNSEEN=ROOT/'tests/fixtures/domains/market-microstructure/mm5_unseen.ttl'
REVIEW=ROOT/'constraints/domains/market-microstructure/strategic-trading-review.ttl'
REGISTER=ROOT/'docs/specifications/domains/market-microstructure-mm5-competencies.json'
@pytest.fixture(scope='module')
def financial(): return Graph().parse(FIN,format='turtle')
@pytest.fixture(scope='module')
def unseen(): return Graph().parse(UNSEEN,format='turtle')

def ontology():
 g=Graph()
 for p in (ROOT/'ontology').rglob('*.ttl'):g.parse(p,format='turtle')
 return g

def bounded_types(schema,world):
 found=set(world.subject_objects(RDF.type));todo=list(found)
 parents={}
 for a,_,b in schema.triples((None,RDFS.subClassOf,None)):parents.setdefault(a,set()).add(b)
 for s,p,o in world:
  for cls in schema.objects(p,RDFS.domain):
   if (s,cls) not in found:found.add((s,cls));todo.append((s,cls))
  if isinstance(o,URIRef):
   for cls in schema.objects(p,RDFS.range):
    if (o,cls) not in found:found.add((o,cls));todo.append((o,cls))
 while todo:
  subj,cls=todo.pop()
  for parent in parents.get(cls,()):
   if (subj,parent) not in found:found.add((subj,parent));todo.append((subj,parent))
 return found

def yes(world,q):return bool(world.query(q).askAnswer)

def test_mm5_financial_data_parse(financial):assert len(financial)>45
def test_mm5_unseen_data_parse(unseen):assert len(unseen)>20
def test_mm5_strategy_is_model_scoped(financial):assert (F.quoteStrategy,E.gameStrategySpecificationModel,F.modelInfo) in financial
def test_mm5_competing_strategy_models(financial):assert (F.inventoryStrategy,E.gameStrategySpecificationModel,F.modelInventory) in financial
def test_mm5_trading_roles_are_attributions(financial):assert (F.makerRole,RDF.type,E.GameParticipantAttribution) in financial
def test_mm5_game_information_context(financial):assert (F.gameInfo,E.gameSpecificationInformation,F.informationStructure) in financial
def test_mm5_private_signal_is_modelled(financial):assert (F.signal,E.gameSignalSpecificationModel,F.modelInfo) in financial
def test_mm5_market_maker_quote_is_information(financial):assert (F.makerQuote,RDF.type,E.TradingInterestRecord) in financial
def test_mm5_quote_does_not_assert_execution(financial):assert not list(financial.triples((F.makerQuote,E.tradingTransaction,None)))
def test_mm5_quotes_do_not_imply_settlement(financial):assert not list(financial.subjects(RDF.type,E.SettlementActivity))
def test_mm5_information_and_inventory_accounts_compete(financial):
 assert (F.infoExplanation,E.mechanismClaim,F.claimInfo) in financial
 assert (F.inventoryExplanation,E.mechanismClaim,F.claimInventory) in financial

def test_mm5_source_versions_remain_separate(financial):
 assert (F.infoExplanation,E.pricingSource,F.sourceInfo) in financial
 assert (F.inventoryExplanation,E.pricingSource,F.sourceInventory) in financial

def test_mm5_adverse_selection_is_only_a_model_description(financial):
 assert (F.adverseSelection,RDF.type,E.AdverseSelectionMechanism) in financial
 assert (F.adverseSelection,RDF.type,E.MarketTransaction) not in financial

def test_mm5_candidate_is_not_verification(financial):
 assert (F.equilibriumCandidate,RDF.type,E.GameEquilibriumCandidate) in financial
 assert not list(financial.triples((F.equilibriumCandidate,E.gtEquilibriumAssessment,None)))

def test_mm5_association_distinct_from_causal_hypothesis(financial):
 assert (F.association,RDF.type,E.AssociationMechanismRecord) in financial
 assert (F.causalHypothesis,RDF.type,E.CausalMechanismHypothesis) in financial
 assert (F.association,RDF.type,E.CausalMechanismHypothesis) not in financial

def test_mm5_model_join_connects_game_and_price(financial):
 assert yes(financial,"""PREFIX e: <https://w3id.org/effo/> ASK { <urn:effo:mm5:financial:gameInfo> e:gameSpecificationModel ?m . <urn:effo:mm5:financial:infoExplanation> e:mechanismSpecification ?m . }""")

def test_mm5_model_mismatch_blocks_inventory_join(financial):
 assert not yes(financial,"""PREFIX e: <https://w3id.org/effo/> ASK { <urn:effo:mm5:financial:gameInfo> e:gameSpecificationModel ?m . <urn:effo:mm5:financial:inventoryExplanation> e:mechanismSpecification ?m . }""")

def test_mm5_adversarial_model_reassignment_changes_join(financial):
 changed=Graph();changed+=financial
 changed.remove((F.inventoryExplanation,E.mechanismSpecification,F.modelInventory))
 changed.add((F.inventoryExplanation,E.mechanismSpecification,F.modelInfo))
 q="""PREFIX e: <https://w3id.org/effo/> ASK { <urn:effo:mm5:financial:gameInfo> e:gameSpecificationModel ?m . <urn:effo:mm5:financial:inventoryExplanation> e:mechanismSpecification ?m . }"""
 assert not yes(financial,q) and yes(changed,q)

def test_mm5_financial_price_model_to_quote(financial):
 assert yes(financial,"""PREFIX e: <https://w3id.org/effo/> ASK { <urn:effo:mm5:financial:infoExplanation> e:pricingTradingAccount ?account ; e:pricingMarket ?market . ?account e:tradingMarket ?market . <urn:effo:mm5:financial:makerQuote> e:interestTradingAccount ?account . }""")

def test_mm5_info_model_links_to_liquidity(financial):
 assert yes(financial,"""PREFIX e: <https://w3id.org/effo/> ASK { <urn:effo:mm5:financial:infoExplanation> e:pricingMarket ?m ; e:pricingSubject ?a ; e:mechanismSpecification ?model . <urn:effo:mm5:financial:makerEvaluation> e:liquidityMarket ?m ; e:liquidityTarget ?a ; e:liquidityModel ?model . }""")

def test_mm5_other_market_cannot_join(financial):
 assert not yes(financial,"""PREFIX e: <https://w3id.org/effo/> ASK { <urn:effo:mm5:financial:infoExplanation> e:pricingMarket ?m . <urn:effo:mm5:financial:alternativeMarketExplanation> e:pricingMarket ?m . }""")

def test_mm5_no_implicit_informed_actual_trader(financial):
 assert not list(financial.subjects(RDF.type,E.MarketTransaction))
 assert not list(financial.subjects(RDF.type,E.PaymentActivity))

def test_mm5_no_market_efficiency_assertion(financial):assert not list(financial.triples((F.market,E.marketEfficiencyAssessment,None)))
def test_mm5_unseen_has_game_and_strategy(unseen):
 assert (U.allocationGame,E.gameSpecificationModel,U.modelPublic) in unseen
 assert (U.strategy,E.gameStrategySpecificationModel,U.modelPublic) in unseen

def test_mm5_unseen_fictional_allocation(unseen):assert (U.allocationExplanation,E.pricingSubject,U.resource) in unseen
def test_mm5_unseen_competing_explanations(unseen):assert (U.alternativeExplanation,E.mechanismSpecification,U.modelPrivate) in unseen
def test_mm5_unseen_model_mismatch(unseen):
 assert not yes(unseen,"""PREFIX e: <https://w3id.org/effo/> ASK { <urn:effo:mm5:unseen:allocationGame> e:gameSpecificationModel ?m . <urn:effo:mm5:unseen:alternativeExplanation> e:mechanismSpecification ?m . }""")

def test_mm5_unseen_neither_exchange_nor_verified_efficiency(unseen):
 assert not list(unseen.subjects(RDF.type,E.MarketTransaction))
 assert not list(unseen.triples((U.market,E.marketEfficiencyAssessment,None)))

def test_mm5_roundtrip(financial,unseen):
 for w in (financial,unseen):assert set(Graph().parse(data=w.serialize(format='turtle'),format='turtle'))==set(w)

def test_mm5_optional_warning_shapes_only():
 g=Graph().parse(REVIEW,format='turtle')
 assert len(list(g.objects(None,SH.select)))==3
 assert set(g.objects(None,SH.severity))=={SH.Warning}
 assert not list(g.triples((None,SH.closed,None)))

def test_mm5_optional_warnings_are_targeted(financial):
 shapes=Graph().parse(REVIEW,format='turtle')
 hits=[{r[0] for r in financial.query(str(q))} for q in shapes.objects(None,SH.select)]
 assert all(F.infoExplanation not in h for h in hits)
 assert any(F.alternativeMarketExplanation in h for h in hits)

def test_mm5_competencies_mapped_to_real_tests():
 spec=json.loads(REGISTER.read_text());tree=ast.parse((ROOT/'tests/domains/market_microstructure/test_market_microstructure_mm5.py').read_text())
 names={n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
 assert len(spec['competency_questions'])>=28
 ids=set()
 for q in spec['competency_questions']:
  assert q['id'].startswith('MM5-') and q['id'] not in ids;ids.add(q['id'])
  assert q['test'] in names and q['question'] and q['source_ids']
  assert set(q['source_ids'])<=set(spec['sources'])

def test_mm5_no_new_canonical_module():assert not (ROOT/'ontology/domains/market-microstructure/strategic-trading.ttl').exists()
def test_mm5_no_nested_ontology_dirs():
 for x in ('ontology/tests','ontology/ontology','ontology/docs','ontology/constraints'):assert not (ROOT/x).exists()

def test_mm5_bounded_positive_inference_if_schema_available(financial):
 g=ontology()
 if (E.GameStrategySpecification,RDF.type,OWL.Class) not in g:pytest.skip('Game theory TBox not present in local staging')
 known=bounded_types(g,financial)
 assert (F.quoteStrategy,E.InformationContent) in known
 assert (F.infoExplanation,E.EconomicMechanismRecord) in known

def test_mm5_full_repository_import_planner():
 from importlib.util import spec_from_file_location,module_from_spec
 path=ROOT/'scripts/inspect_ontology_modules.py'
 if not path.exists():pytest.skip('Full repository import planner unavailable in staging')
 spec=spec_from_file_location('mm5_planner',path);mod=module_from_spec(spec);spec.loader.exec_module(mod)
 inv=mod.inventory(ROOT);mod.plan(inv,inv)
 assert inv

def test_mm5_pyshacl_optional_warning_if_available(financial):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL unavailable in local staging')
 valid,_,_=validate(financial,shacl_graph=Graph().parse(REVIEW,format='turtle'),advanced=True,allow_warnings=True)
 assert valid

def _results(world):
 try:from scripts.scoped_conditional_reasoning import derive_model_results
 except ImportError:pytest.skip('Model-scoped reasoner unavailable')
 return derive_model_results(world)

def test_mm5_model_scoped_deduction(financial):
 out=_results(financial)
 assert (None,E.resultContent,F.conclusion) in out
 assert not list(out.subjects(RDF.type,E.MarketTransaction))

def test_mm5_missing_premise_blocks_deduction(financial):
 w=Graph();w+=financial;w.remove((F.application,E.applicationPremise,F.premiseScope))
 assert (None,E.resultContent,F.conclusion) not in _results(w)

def test_mm5_model_mismatch_blocks_deduction(financial):
 w=Graph();w+=financial;w.remove((F.application,E.usesSpecification,F.modelInfo));w.add((F.application,E.usesSpecification,F.modelInventory))
 assert (None,E.resultContent,F.conclusion) not in _results(w)

def test_mm5_context_mismatch_blocks_deduction(financial):
 w=Graph();w+=financial;w.remove((F.application,E.applicationContext,F.context));w.add((F.application,E.applicationContext,F.otherContext))
 assert (None,E.resultContent,F.conclusion) not in _results(w)

def test_mm5_reasoning_does_not_mutate_input(financial):
 original=set(financial);_results(financial);assert original==set(financial)
