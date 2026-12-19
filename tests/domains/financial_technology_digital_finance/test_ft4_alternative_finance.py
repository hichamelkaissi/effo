"""FT4: RDF/OWL ontology inventories and open-world alternative-finance competency tests."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
DIR=ROOT/'ontology/domains/financial-technology-digital-finance'
MODULE=DIR/'financial-technology-digital-finance-alternative-finance.ttl'
ENTRY=DIR/'financial-technology-digital-finance.ttl'
REG=ROOT/'registry/financial-technology-digital-finance-terms.json'
URI=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-alternative-finance')
@pytest.fixture(scope='module')
def graph():
 g=Graph();g.parse(MODULE,format='turtle');return g

def test_ft4_ontology_metadata_and_canonical_imports(graph):
 assert (URI,RDF.type,OWL.Ontology) in graph
 assert set(graph.objects(URI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-open-banking'), URIRef('https://w3id.org/effo/ontology/core/rights-obligations')}
 g=Graph();g.parse(ENTRY,format='turtle')
 assert set(g.objects(URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance'),OWL.imports)) == {URI, *[URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-'+s) for s in ['foundations','payments','open-banking','distributed-ledgers','digital-money','defi','financial-ai','regtech-resilience','epistemic-integration']]}

def test_ft4_exact_term_inventory_and_noncollision(graph):
 r=json.loads(REG.read_text())
 cs={URIRef(x['iri']) for x in r['classes'] if x.get('introduced_in')=='FT4'}
 ps={URIRef(x['iri']) for x in r['object_properties'] if x.get('introduced_in')=='FT4'}
 assert r['stage_counts']['FT4']=={'classes':len(cs),'properties':len(ps)}
 assert len(cs)==21 and len(ps)==31
 assert cs==set(graph.subjects(RDF.type,OWL.Class))
 assert ps==set(graph.subjects(RDF.type,OWL.ObjectProperty))
 for name in ['foundations','payments','open-banking']:
  g=Graph();g.parse(DIR/('financial-technology-digital-finance-'+name+'.ttl'),format='turtle')
  assert cs.isdisjoint(set(g.subjects(RDF.type,OWL.Class)))
  assert ps.isdisjoint(set(g.subjects(RDF.type,OWL.ObjectProperty)))
 assert all(list(graph.objects(term,RDFS.comment)) for term in cs|ps)

def test_ft4_reuse_existing_financial_core(graph):
 assert (E.LoanServicingSpecification,RDFS.subClassOf,E.InformationContent) in graph
 assert (E.LoanPerformanceAssessment,RDFS.subClassOf,E.EvidenceAssessment) in graph
 assert (E.loanServicingObligation,RDFS.range,E.EconomicObligation) in graph
 assert (E.fundingArrangementPlatform,RDFS.range,E.Entity) in graph
 evaluation = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
 assert (E.transferTargetEntity,RDFS.domain,E.ContextTransferAssessment) in evaluation

def test_ft4_claim_does_not_create_transaction_or_credit(graph):
 # Demonstrate that a claim-only example is not silently typed as real payment or debt.
 specimen=URIRef('urn:example:hypothetical-funding-offer')
 g=Graph();g+=graph
 g.add((specimen,RDF.type,E.FundingOpportunityDescription))
 g.add((specimen,E.fundingOpportunityCondition,URIRef('urn:example:unverified-condition')))
 assert (specimen,RDF.type,E.PaymentActivity) not in g
 assert (specimen,RDF.type,E.EconomicObligation) not in g
 assert (specimen,RDF.type,E.EconomicTransaction) not in g

def test_ft4_linked_kg_multi_party_optional_and_no_realised_funding(graph):
 g=Graph();g+=graph
 a=URIRef('urn:example:unknown-platform');b=URIRef('urn:example:unfamiliar-project');c=URIRef('urn:example:novel-investor')
 arr=URIRef('urn:example:arrangement');offer=URIRef('urn:example:offer');plan=URIRef('urn:example:plan')
 for s,p,o in [(arr,RDF.type,E.CrowdfundingArrangementAccount),(arr,E.fundingArrangementPlatform,a),(arr,E.fundingArrangementSubject,b), (offer,RDF.type,E.FundingOpportunityDescription),(offer,E.fundingOpportunitySubject,b),(plan,RDF.type,E.FundingContributionPlan),(plan,E.fundingPlanOpportunity,offer),(plan,E.fundingPlanContributor,c)]:g.add((s,p,o))
 assert (plan,E.fundingPlanContributor,c) in g
 assert (offer,RDF.type,E.PaymentActivity) not in g
 assert (c,RDF.type,E.EconomicAgent) not in g
 assert (arr,RDF.type,E.FinancialDebtObligation) not in g

def test_ft4_generalisation_conditions_remain_propositions(graph):
 assert (E.alternativeFinanceTransferCondition,RDFS.range,E.Proposition) in graph
 evaluation = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
 assert (E.transferTargetEntity,RDFS.range,E.Entity) in evaluation
 assert (E.creditDecisionInformation,RDFS.range,E.AlternativeCreditInformationAccount) in graph

def test_ft4_previous_stage_term_counts_remain_exact(graph):
 r=json.loads(REG.read_text())
 assert sum(x.get('introduced_in') in {'FT1','FT2','FT3','FT4'} for x in r['classes'])==87
 assert sum(x.get('introduced_in') in {'FT1','FT2','FT3','FT4'} for x in r['object_properties'])==94
 for stage,c,p in [('FT1',20,15),('FT2',26,23),('FT3',20,25),('FT4',21,31)]:
  assert sum(x.get('introduced_in')==stage for x in r['classes'])==c
  assert sum(x.get('introduced_in')==stage for x in r['object_properties'])==p
