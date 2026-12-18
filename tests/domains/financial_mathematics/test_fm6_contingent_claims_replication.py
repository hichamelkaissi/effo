"""FM6 competency tests: RDF contracts and qualified mathematical KG descriptions, not theorem proofs."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph,URIRef,Namespace
from rdflib.namespace import RDF,RDFS,OWL,SH
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'ontology/domains/financial-mathematics'
STEMS=('foundations','interest-cash-flows','probability-processes-information','stochastic-calculus-dynamics','arbitrage-martingales-pricing','contingent-claims-replication')
SOURCES=[BASE/('financial-mathematics-'+x+'.ttl') for x in STEMS]
REG=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
SHAPE=ROOT/'constraints/domains/financial-mathematics/fm6-contingent-claims-replication.shacl.ttl'
I=URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-contingent-claims-replication')
E=Namespace('https://w3id.org/effo/')
@pytest.fixture(scope='module')
def graphs():return [Graph().parse(p,format='turtle') for p in SOURCES]
@pytest.fixture(scope='module')
def graph(graphs):return graphs[-1]
@pytest.fixture(scope='module')
def registry():return json.loads(REG.read_text())

def test_ontology_identity_imports_and_version(graph):
 assert set(graph.subjects(RDF.type,OWL.Ontology))=={I}
 assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in graph
 imports=set(graph.objects(I,OWL.imports))
 assert imports=={URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-arbitrage-martingales-pricing'),URIRef('https://w3id.org/effo/ontology/domains/asset-pricing-payoffs'),URIRef('https://w3id.org/effo/ontology/domains/derivatives/options-contingent-rights')}

def test_cumulative_registry_tracks_phase_ownership(graphs,registry):
 classes=set();props=set()
 for n,g in enumerate(graphs,1):
  local_c={str(x).removeprefix(str(E)) for x in g.subjects(RDF.type,OWL.Class)}
  local_p={str(x).removeprefix(str(E)) for x in g.subjects(RDF.type,OWL.ObjectProperty)}
  phase=registry['phase_history'][f'FM{n}']
  assert local_c==set(phase['new_classes'])
  assert local_p==set(phase['new_object_properties'])
  assert not local_c.intersection(classes) and not local_p.intersection(props)
  classes.update(local_c);props.update(local_p)
 assert classes.issubset(set(registry['new_classes']))
 assert props.issubset(set(registry['new_object_properties']))
 assert len(classes)==98 and len(props)==351+len(list(graphs[-1].subjects(RDF.type,OWL.ObjectProperty)))

def test_declaration_integrity(graph):
 for c in graph.subjects(RDF.type,OWL.Class):
  assert (c,RDFS.subClassOf,None) in graph
  assert (c,RDFS.label,None) in graph and (c,RDFS.comment,None) in graph
 for p in graph.subjects(RDF.type,OWL.ObjectProperty):
  assert (p,RDFS.domain,None) in graph and (p,RDFS.range,None) in graph
  assert (p,RDFS.label,None) in graph and (p,RDFS.comment,None) in graph
 assert not list(graph.subjects(RDF.type,OWL.DatatypeProperty))

def test_no_unconditional_factual_or_identity_axioms(graph):
 for pred in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.someValuesFrom,OWL.allValuesFrom,OWL.hasValue,OWL.hasKey,OWL.inverseOf):
  assert not list(graph.triples((None,pred,None)))
 for ty in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.NamedIndividual):
  assert not list(graph.subjects(RDF.type,ty))

def test_payoff_reuses_existing_economic_semantics(graph):
 assert (E.financialContingentClaimModelAccountPayoff,RDFS.range,E.PayoffSpecification) in graph
 assert (E.financialOptionalityAssessmentRight,RDFS.range,E.ElectiveContractualRight) in graph
 assert (E.financialSettlementMechanismAccountFlow,RDFS.range,E.ContractualCashFlow) in graph

def test_claim_model_does_not_assert_cash_payment():
 x=Namespace('https://example.org/fm6/new-product/')
 g=Graph();g.add((x.claim,RDF.type,E.FinancialContingentClaimModelAccount));g.add((x.claim,E.financialContingentClaimModelAccountPayoff,x.payoff))
 assert (x.payoff,RDF.type,E.PaymentActivity) not in g
 assert (x.claim,RDF.type,E.DerivativeInstrument) not in g

def test_exercise_policy_is_not_legal_right_or_observed_exercise():
 x=Namespace('https://example.org/fm6/exercise/')
 g=Graph();g.add((x.policy,E.financialExercisePolicyAccountRule,x.conditional_rule));g.add((x.policy,E.financialExercisePolicyAccountEligibility,x.unverified_condition))
 assert (x.policy,RDF.type,E.ElectiveContractualRight) not in g
 assert (x.policy,RDF.type,E.PaymentActivity) not in g

def test_rebalancing_not_executed_hedge():
 x=Namespace('https://example.org/fm6/hedge/')
 g=Graph();g.add((x.hedge,E.financialHedgingPolicyAccountHedgeRebalancing,x.schedule));g.add((x.schedule,E.financialHedgeRebalancingAccountConstraint,x.illiquid_market))
 assert (x.schedule,RDF.type,E.PaymentActivity) not in g
 assert (x.hedge,RDF.type,E.RealisedOutcomeRecord) not in g

def test_hedge_error_and_feasibility_do_not_imply_replication():
 x=Namespace('https://example.org/fm6/replication/')
 g=Graph();g.add((x.assessment,E.financialHedgeErrorAssessmentMeasure,x.partial_hedge));g.add((x.feasibility,E.financialReplicationFeasibilityAssessmentChallenge,x.funding_constraint))
 assert (x.assessment,RDF.type,E.ConfirmedReplication) not in g
 assert (x.feasibility,RDF.type,E.RegulatoryCompliance) not in g

def test_novel_path_dependent_payment_works_without_taxonomy_extension():
 x=Namespace('https://example.org/fm6/unseen/')
 g=Graph();g.add((x.mapping,RDF.type,E.FinancialPayoffMappingAccount));g.add((x.mapping,E.financialPayoffMappingAccountPath,x.non_markov_memory))
 g.add((x.mapping,E.financialPayoffMappingAccountCondition,x.institutional_trigger))
 assert len(set(g.objects(x.mapping,E.financialPayoffMappingAccountPath)))==1
 assert (x.non_markov_memory,RDF.type,E.BrownianMotion) not in g

def test_competing_explanations_and_multiple_valuations():
 x=Namespace('https://example.org/fm6/valuations/')
 g=Graph()
 for method in (x.preference_valuation,x.robust_valuation,x.unseen):g.add((x.claim,E.financialContingentClaimModelAccountValuation,method))
 assert len(set(g.objects(x.claim,E.financialContingentClaimModelAccountValuation)))==3
 assert not list(g.triples((x.claim,E.marketPrice,None)))

def test_regulation_is_version_and_context_scoped():
 x=Namespace('https://example.org/fm6/reg/')
 g=Graph();g.add((x.review,E.financialDerivativeRegulatoryReviewSource,x.emir_refit_2024));g.add((x.review,E.financialMathematicalRegulatoryAssessmentContext,x.eu_reporter))
 assert (x.review,RDF.type,E.RegulatoryCompliance) not in g

def test_cross_domain_transfer_needs_bridge_and_evidence():
 x=Namespace('https://example.org/fm6/generalisation/')
 g=Graph();g.add((x.review,E.financialClaimTransferAssessmentSource,x.credit_derivative));g.add((x.review,E.financialClaimTransferAssessmentTarget,x.non_financial_contingency))
 g.add((x.review,E.financialClaimTransferAssessmentChallenge,x.non_tradeable_target))
 assert (x.credit_derivative,OWL.sameAs,x.non_financial_contingency) not in g
 assert not list(g.triples((x.review,E.financialClaimTransferAssessmentBridge,None)))

def test_shacl_shapes_advisory_not_closed_world_rejection():
 shapes=Graph().parse(SHAPE,format='turtle'); nodes=set(shapes.subjects(RDF.type,SH.NodeShape))
 assert len(nodes)==4
 for n in nodes:
  assert (n,SH.severity,SH.Warning) in shapes
  for p in shapes.objects(n,SH.property):assert (p,SH.severity,SH.Warning) in shapes

def test_fm_internal_imports_acyclic(graphs):
 idx={next(g.subjects(RDF.type,OWL.Ontology)):g for g in graphs}
 seen=set();active=set()
 def visit(iri):
  if iri in seen:return
  assert iri not in active
  active.add(iri)
  for imp in idx[iri].objects(iri,OWL.imports):
   if imp in idx:visit(imp)
  active.remove(iri);seen.add(iri)
 for iri in idx:visit(iri)
 assert len(seen)==6
