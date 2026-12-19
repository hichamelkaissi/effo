"""FT6 digital money competency, composability and no unwarranted truth promotion."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'ontology/domains/financial-technology-digital-finance'
REG=ROOT/'registry/financial-technology-digital-finance-terms.json'
E=Namespace('https://w3id.org/effo/')
URI=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-digital-money')
NAMES=['foundations','payments','open-banking','alternative-finance','distributed-ledgers','digital-money','defi','financial-ai','regtech-resilience','epistemic-integration']
@pytest.fixture(scope='module')
def g(): return Graph().parse(D/'financial-technology-digital-finance-digital-money.ttl',format='turtle')
@pytest.fixture(scope='module')
def r(): return json.loads(REG.read_text())

def test_ft6_ontology_imports_and_identity(g):
 assert (URI,RDF.type,OWL.Ontology) in g
 assert set(g.objects(URI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-distributed-ledgers'), URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/monetary-arrangements'),URIRef('https://w3id.org/effo/ontology/core/value-money'),URIRef('https://w3id.org/effo/ontology/core/rights-obligations')}
 assert (URI,OWL.versionIRI,migrated_version(ROOT, str(URIRef(str(URI)+'/0.1.0-alpha.1')))) in g

def test_ft6_complete_entry_point(g):
 entry=Graph().parse(D/'financial-technology-digital-finance.ttl',format='turtle')
 root=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance')
 assert set(entry.objects(root,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-'+x) for x in NAMES}
 assert (root,OWL.versionIRI,URIRef(str(root)+'/0.1.0-alpha.10')) in entry
 for name in NAMES: Graph().parse(D/('financial-technology-digital-finance-'+name+'.ttl'),format='turtle')

def test_ft6_immutable_previous_and_exact_new_inventory(g,r):
 expected={'FT1':(20,15),'FT2':(26,23),'FT3':(20,25),'FT4':(21,31),'FT5':(21,35),'FT6':(23,42)}
 assert r['stage'] in {'FT6','FT7','FT8','FT9','FT10'} and all(r['stage_counts'][k]=={'classes':a,'properties':b} for k,(a,b) in expected.items())
 for k,(a,b) in expected.items():
  assert sum(x['introduced_in']==k for x in r['classes'])==a
  assert sum(x['introduced_in']==k for x in r['object_properties'])==b
 assert sum(x['introduced_in'] in expected for x in r['classes'])==131 and sum(x['introduced_in'] in expected for x in r['object_properties'])==171
 assert len({x['iri'] for x in r['classes']})==len(r['classes'])
 assert len({x['iri'] for x in r['object_properties']})==len(r['object_properties'])
 assert set(x['iri'] for x in r['classes']).isdisjoint(x['iri'] for x in r['object_properties'])
 assert {URIRef(x['iri']) for x in r['classes'] if x['introduced_in']=='FT6'}==set(g.subjects(RDF.type,OWL.Class))
 assert {URIRef(x['iri']) for x in r['object_properties'] if x['introduced_in']=='FT6'}==set(g.subjects(RDF.type,OWL.ObjectProperty))

def test_ft6_local_noncollision_and_full_definitions(g,r):
 new=set(g.subjects(RDF.type,OWL.Class))|set(g.subjects(RDF.type,OWL.ObjectProperty))
 for name in NAMES[:NAMES.index("digital-money")]:
  prior=Graph().parse(D/('financial-technology-digital-finance-'+name+'.ttl'),format='turtle')
  assert new.isdisjoint(set(prior.subjects(RDF.type,OWL.Class))|set(prior.subjects(RDF.type,OWL.ObjectProperty)))
 for term in new:
  assert len(list(g.objects(term,RDFS.label)))==1
  assert len(list(g.objects(term,RDFS.comment)))==1
 for p in g.subjects(RDF.type,OWL.ObjectProperty):
  assert len(list(g.objects(p,RDFS.domain)))==1
  assert len(list(g.objects(p,RDFS.range)))==1

def test_ft6_reuse_existing_monetary_and_rights_core(g):
 assert (E.DigitalMonetaryArrangementAccount,RDFS.subClassOf,E.DigitalMonetaryRepresentationAccount) in g
 assert (E.digitalMoneyMonetaryArrangement,RDFS.range,E.MonetaryArrangementSpecification) in g
 assert (E.digitalLiabilityObligation,RDFS.range,E.EconomicObligation) in g
 assert (E.tokenRedemptionRequestedValue,RDFS.range,E.MonetaryValueRecord) in g
 assert (E.TokenisedClaimRepresentationAccount,RDFS.subClassOf,E.DigitalAssetRepresentationAccount) in g

def test_ft6_inference_over_novel_monetary_architecture(g):
 # Perform simple RDFS subclass entailment, not just an asserted triple lookup.
 graph=Graph(); graph+=g
 exotic=URIRef('urn:ft6:quantum-ledger-hypothesis')
 graph.add((exotic,RDF.type,E.CentralBankDigitalMoneyProposal))
 graph.add((exotic,E.cbdcProposalPolicyClaim,URIRef('urn:ft6:unverified-hypothesis')))
 def ancestors(cls):
  seen=set();todo=[cls]
  while todo:
   x=todo.pop()
   if x in seen:continue
   seen.add(x);todo.extend(graph.objects(x,RDFS.subClassOf))
  return seen
 assert E.DigitalMonetaryArrangementAccount in ancestors(E.CentralBankDigitalMoneyProposal)
 assert E.InformationContent in ancestors(E.CentralBankDigitalMoneyProposal)
 assert E.EconomicObligation not in ancestors(E.CentralBankDigitalMoneyProposal)
 assert E.PaymentActivity not in ancestors(E.CentralBankDigitalMoneyProposal)
 assert E.SettlementActivity not in ancestors(E.CentralBankDigitalMoneyProposal)

def test_ft6_reserve_claim_does_not_entail_backing_redemption_or_actual_payment(g):
 claim=URIRef('urn:ft6:purported-stablecoin');reserve=URIRef('urn:ft6:reported-reserve')
 facts=Graph();facts+=g
 facts.add((claim,RDF.type,E.TokenBackingArrangementAccount))
 facts.add((claim,E.tokenBackingReserve,reserve))
 facts.add((reserve,RDF.type,E.ReservePortfolioAccount))
 for individual in [claim,reserve]:
  for klass in [E.PaymentActivity,E.SettlementActivity,E.OwnershipRight,E.EconomicObligation,E.FinancialDebtObligation]:
   assert (individual,RDF.type,klass) not in facts
 assert (E.TokenBackingArrangementAccount,RDFS.subClassOf,E.InformationContent) in g

def test_ft6_unfamiliar_case_uses_conditional_generalisation(g):
 assert (E.digitalMoneyGeneralisationCondition,RDFS.range,E.Proposition) in g
 evaluation = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
 assert (E.transferTargetEntity,RDFS.range,E.Entity) in evaluation
 assert (E.digitalMoneyRegulatoryJurisdiction,RDFS.range,E.Jurisdiction) in g
 assert (E.digitalMoneyRegulatoryContext,RDFS.range,E.Context) in g

def test_ft6_no_global_financial_or_regulatory_fictions(g):
 forbidden={OWL.equivalentClass,OWL.disjointWith,OWL.sameAs,OWL.hasKey,OWL.propertyChainAxiom,OWL.equivalentProperty,OWL.inverseOf}
 assert not any(p in forbidden for _,p,_ in g)
 assert not list(g.triples((None,RDF.type,OWL.NamedIndividual)))
 assert not list(g.triples((None,RDF.type,OWL.FunctionalProperty)))
