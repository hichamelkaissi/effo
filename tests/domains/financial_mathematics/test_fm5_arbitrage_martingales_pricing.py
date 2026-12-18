"""FM5 pricing and arbitrage knowledge-graph competency tests; not mathematical theorem proofs."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph,Namespace,URIRef
from rdflib.namespace import RDF,RDFS,OWL,SH
ROOT=Path(__file__).resolve().parents[3]
DIR=ROOT/'ontology/domains/financial-mathematics'
STEMS={'FM1':'foundations','FM2':'interest-cash-flows','FM3':'probability-processes-information','FM4':'stochastic-calculus-dynamics','FM5':'arbitrage-martingales-pricing'}
PATHS={p:DIR/('financial-mathematics-'+stem+'.ttl') for p,stem in STEMS.items()}
REG=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
SHAPES=ROOT/'constraints/domains/financial-mathematics/fm5-arbitrage-martingales-pricing.shacl.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-arbitrage-martingales-pricing')
@pytest.fixture(scope='module')
def graphs():return {name:Graph().parse(path,format='turtle') for name,path in PATHS.items()}
@pytest.fixture(scope='module')
def g(graphs):return graphs['FM5']
@pytest.fixture(scope='module')
def registry():return json.loads(REG.read_text())

def test_identity_and_internal_import(g):
 assert set(g.subjects(RDF.type,OWL.Ontology))=={I}
 assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.2')) in g
 assert set(g.objects(I,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-stochastic-calculus-dynamics')}

def test_registry_phase_ownership_and_cumulative_uniqueness(graphs,registry):
 assert set(STEMS).issubset(registry['phase_history'])
 seen_c=set();seen_p=set()
 for name,graph in graphs.items():
  cc={str(x).removeprefix(str(E)) for x in graph.subjects(RDF.type,OWL.Class)}
  pp={str(x).removeprefix(str(E)) for x in graph.subjects(RDF.type,OWL.ObjectProperty)}
  assert cc==set(registry['phase_history'][name]['new_classes'])
  assert pp==set(registry['phase_history'][name]['new_object_properties'])
  assert not seen_c.intersection(cc) and not seen_p.intersection(pp)
  seen_c.update(cc);seen_p.update(pp)
 assert seen_c.issubset(registry['new_classes']) and seen_p.issubset(registry['new_object_properties'])
 assert len(seen_c)==82 and len(seen_p)==351

def test_declarations_well_formed(g):
 for cls in g.subjects(RDF.type,OWL.Class):
  assert (cls,RDFS.subClassOf,None) in g
  assert (cls,RDFS.label,None) in g and (cls,RDFS.comment,None) in g
 for prop in g.subjects(RDF.type,OWL.ObjectProperty):
  assert (prop,RDFS.domain,None) in g and (prop,RDFS.range,None) in g
  assert (prop,RDFS.label,None) in g and (prop,RDFS.comment,None) in g
 assert not list(g.subjects(RDF.type,OWL.DatatypeProperty))

def test_avoid_unconditional_inference_and_identity(g):
 for predicate in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.someValuesFrom,OWL.allValuesFrom,OWL.hasValue,OWL.cardinality,OWL.hasKey,OWL.inverseOf):
  assert not list(g.triples((None,predicate,None)))
 for t in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.NamedIndividual):
  assert not list(g.subjects(RDF.type,t))

def test_model_conditions_do_not_assert_actual_arbitrage():
 x=Namespace('https://example.org/fm5/trading/'); data=Graph()
 data.add((x.review,RDF.type,E.FinancialArbitrageAssessment))
 data.add((x.review,E.financialArbitrageAssessmentStrategy,x.paper_strategy))
 data.add((x.review,E.financialArbitrageAssessmentChallenge,x.short_sale_unavailable))
 assert (x.review,E.financialArbitrageAssessmentChallenge,x.short_sale_unavailable) in data
 assert (x.paper_strategy,RDF.type,E.PaymentActivity) not in data

def test_incomplete_market_allows_multiple_candidate_prices():
 x=Namespace('https://example.org/fm5/incomplete/'); data=Graph()
 for val in (x.value_under_q1,x.value_under_q2):data.add((x.framework,E.financialPricingFrameworkAccountValue,val))
 assert len(set(data.objects(x.framework,E.financialPricingFrameworkAccountValue)))==2
 assert not list(data.triples((x.framework,E.marketPrice,None)))

def test_measure_and_numeraire_not_globally_fixed(g):
 x=Namespace('https://example.org/fm5/measures/'); data=Graph()
 for measure in (x.q1,x.q2,x.unfamiliar_measure):data.add((x.model,E.financialPricingFrameworkAccountMethod,measure))
 assert len(list(data.objects(x.model,E.financialPricingFrameworkAccountMethod)))==3
 assert not list(g.triples((E.financialMartingaleMeasureAccountNumeraire,RDF.type,OWL.FunctionalProperty)))

def test_no_arbitrage_not_global_market_fact():
 x=Namespace('https://example.org/fm5/no-arb/');data=Graph()
 data.add((x.criterion,RDF.type,E.FinancialNoArbitrageConditionAccount))
 data.add((x.criterion,E.financialNoArbitrageConditionAccountAssumption,x.frictionless_trading))
 assert (x.market,RDF.type,E.ArbitrageFreeMarket) not in data

def test_replication_does_not_assert_execution():
 x=Namespace('https://example.org/fm5/hedge/');data=Graph()
 data.add((x.replication,E.financialReplicationAssessmentStrategy,x.conditional_hedge))
 data.add((x.replication,E.financialReplicationAssessmentResidual,x.jump_unhedged))
 assert (x.conditional_hedge,RDF.type,E.PaymentActivity) not in data

def test_model_pricing_discrepancy_not_trade_execution():
 x=Namespace('https://example.org/fm5/quotes/');data=Graph()
 data.add((x.difference,E.financialPricingDiscrepancyAssessmentModelValue,x.model_price))
 data.add((x.difference,E.financialPricingDiscrepancyAssessmentQuotation,x.non_executable_quote))
 assert (x.difference,RDF.type,E.RealisedOutcomeRecord) not in data

def test_new_paper_transfer_still_needs_bridge():
 x=Namespace('https://example.org/fm5/unseen/'); data=Graph()
 data.add((x.transfer,RDF.type,E.FinancialPricingGeneralisationAssessment))
 data.add((x.transfer,E.financialPricingGeneralisationAssessmentSource,x.pricing_electricity))
 data.add((x.transfer,E.financialPricingGeneralisationAssessmentTarget,x.pricing_credit_networks))
 data.add((x.transfer,E.financialPricingGeneralisationAssessmentChallenge,x.delivery_not_spannable))
 assert (x.pricing_electricity,OWL.sameAs,x.pricing_credit_networks) not in data
 assert not list(data.triples((x.transfer,E.financialPricingGeneralisationAssessmentEvidence,None)))

def test_regulatory_claim_scoped_not_compliance():
 x=Namespace('https://example.org/fm5/reg/');data=Graph()
 data.add((x.review,E.financialPricingRegulatoryAssessmentSource,x.sr26_2_2026))
 data.add((x.review,E.financialMathematicalRegulatoryAssessmentContext,x.us_banking_model_2026))
 assert (x.review,RDF.type,E.RegulatoryCompliance) not in data

def test_shacl_all_advisory():
 s=Graph().parse(SHAPES,format='turtle')
 shapes=set(s.subjects(RDF.type,SH.NodeShape));assert len(shapes)==4
 for shape in shapes:
  assert (shape,SH.severity,SH.Warning) in s
  for item in s.objects(shape,SH.property):assert (item,SH.severity,SH.Warning) in s

def test_no_internal_import_cycles(graphs):
 index={next(graph.subjects(RDF.type,OWL.Ontology)):graph for graph in graphs.values()}
 done=set();stack=set()
 def visit(iri):
  if iri in done:return
  assert iri not in stack
  stack.add(iri)
  for target in index[iri].objects(iri,OWL.imports):
   if target in index:visit(target)
  stack.remove(iri);done.add(iri)
 for iri in index:visit(iri)
 assert len(done)==5
