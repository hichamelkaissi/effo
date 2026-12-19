"""FT7: DeFi composability, source attribution and conditional reasoning tests."""
from pathlib import Path
import json
import pytest
from rdflib import Graph,RDF,RDFS,OWL,Namespace,URIRef
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'ontology/domains/financial-technology-digital-finance'
REG=ROOT/'registry/financial-technology-digital-finance-terms.json'
E=Namespace('https://w3id.org/effo/')
URI=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-defi')
SUFFIX=['foundations','payments','open-banking','alternative-finance','distributed-ledgers','digital-money','defi','financial-ai','regtech-resilience','epistemic-integration']
@pytest.fixture(scope='module')
def g():return Graph().parse(D/'financial-technology-digital-finance-defi.ttl',format='turtle')
@pytest.fixture(scope='module')
def r():return json.loads(REG.read_text())

def closure(g,cls):
 seen=set();queue=[cls]
 while queue:
  n=queue.pop()
  if n in seen:continue
  seen.add(n);queue.extend(g.objects(n,RDFS.subClassOf))
 return seen

def test_ft7_identity_imports_and_root(g):
 assert (URI,RDF.type,OWL.Ontology) in g
 assert set(g.objects(URI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-digital-money'),URIRef('https://w3id.org/effo/ontology/domains/financial-instruments-markets/clearing-settlement')}
 root=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance')
 entry=Graph().parse(D/'financial-technology-digital-finance.ttl',format='turtle')
 assert set(entry.objects(root,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-'+s) for s in SUFFIX}
 assert (root,OWL.versionIRI,URIRef(str(root)+'/0.1.0-alpha.10')) in entry

def test_ft7_registry_exact_inventory_and_immutability(g,r):
 expected={'FT1':(20,15),'FT2':(26,23),'FT3':(20,25),'FT4':(21,31),'FT5':(21,35),'FT6':(23,42),'FT7':(22,46)}
 assert r['stage'] in {'FT7','FT8','FT9','FT10'}
 assert all(r['stage_counts'][k]=={'classes':a,'properties':b} for k,(a,b) in expected.items())
 for k,(a,b) in expected.items():
  assert sum(x['introduced_in']==k for x in r['classes'])==a
  assert sum(x['introduced_in']==k for x in r['object_properties'])==b
 assert sum(x['introduced_in'] in expected for x in r['classes'])==153 and sum(x['introduced_in'] in expected for x in r['object_properties'])==217
 assert len({x['iri'] for x in r['classes']})==len(r['classes'])
 assert len({x['iri'] for x in r['object_properties']})==len(r['object_properties'])
 assert {x['iri'] for x in r['classes']}.isdisjoint({x['iri'] for x in r['object_properties']})
 assert set(g.subjects(RDF.type,OWL.Class))=={URIRef(x['iri']) for x in r['classes'] if x['introduced_in']=='FT7'}
 assert set(g.subjects(RDF.type,OWL.ObjectProperty))=={URIRef(x['iri']) for x in r['object_properties'] if x['introduced_in']=='FT7'}

def test_ft7_no_earlier_term_collision_and_complete_definitions(g):
 new=set(g.subjects(RDF.type,OWL.Class))|set(g.subjects(RDF.type,OWL.ObjectProperty))
 for s in SUFFIX[:SUFFIX.index('defi')]:
  prev=Graph().parse(D/('financial-technology-digital-finance-'+s+'.ttl'),format='turtle')
  assert new.isdisjoint(set(prev.subjects(RDF.type,OWL.Class))|set(prev.subjects(RDF.type,OWL.ObjectProperty)))
 for x in new:
  assert len(list(g.objects(x,RDFS.label)))==1 and len(list(g.objects(x,RDFS.comment)))==1
 for p in g.subjects(RDF.type,OWL.ObjectProperty):
  assert len(list(g.objects(p,RDFS.domain)))==1 and len(list(g.objects(p,RDFS.range)))==1

def test_ft7_inference_over_unseen_protocol(g):
 # Novel architecture obtains its general type through RDFS subclass closure, not a technology whitelist.
 assert E.InformationContent in closure(g,E.SmartContractCodeSpecification)
 assert E.ProgrammableFinancialMechanismAccount in closure(g,E.SmartContractCodeSpecification)
 assert E.DigitalFinancialArrangementAccount in closure(g,E.DecentralisedFinancialArrangementAccount)
 assert E.DecentralisedMarketMechanismAccount in closure(g,E.AutomatedLiquidityMechanismAccount)
 for forbidden in (E.PaymentActivity,E.SettlementActivity,E.EconomicAgreement,E.OwnershipRight,E.FinancialDebtObligation):
  assert forbidden not in closure(g,E.SmartContractCodeSpecification)
  assert forbidden not in closure(g,E.LiquidityPoolArrangementAccount)

def test_ft7_execution_is_independently_identified(g):
 assert (E.smartExecutionWitness,RDFS.range,E.SmartContractExecutionOccurrence) in g
 assert (E.smartExecutionClaim,RDFS.range,E.Proposition) in g
 assert (E.SmartContractExecutionAccount,RDFS.subClassOf,E.InformationContent) in g
 assert (E.SmartContractExecutionOccurrence,RDFS.subClassOf,E.Occurrence) in g
 assert E.SmartContractExecutionOccurrence not in closure(g,E.SmartContractExecutionAccount)

def test_ft7_credit_collateral_liquidation_not_debt_payment_or_title(g):
 assert (E.defiCreditCollateral,RDFS.range,E.ProtocolCollateralAccount) in g
 assert (E.liquidationRuleTrigger,RDFS.range,E.Proposition) in g
 assert (E.protocolCollateralSubject,RDFS.range,E.Entity) in g
 for cls in (E.DecentralisedCreditMechanismAccount,E.ProtocolCollateralAccount,E.ProgrammaticLiquidationRuleAccount):
  for prohibited in (E.EconomicObligation,E.PaymentActivity,E.SettlementActivity,E.OwnershipRight):
   assert prohibited not in closure(g,cls)

def test_ft7_governance_and_oracle_do_not_certify_decentralisation(g):
 assert (E.oracleReportedDatum,RDFS.range,E.InformationContent) in g
 assert (E.decentralisationEvidence,RDFS.range,E.InformationContent) in g
 assert (E.protocolGovernanceClaim,RDFS.range,E.Proposition) in g
 assert E.DecentralisationAssessment not in closure(g,E.ProtocolGovernanceArrangementAccount)

def test_ft7_regulatory_and_novel_transfer_scoping(g):
 assert (E.defiRegulatoryJurisdiction,RDFS.range,E.Jurisdiction) in g
 assert (E.defiRegulatoryContext,RDFS.range,E.Context) in g
 assert (E.defiGeneralisationCondition,RDFS.range,E.Proposition) in g
 evaluation = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
 assert (E.transferTargetEntity,RDFS.range,E.Entity) in evaluation
 assert (E.defiRiskScenarioCondition,RDFS.range,E.Proposition) in g

def test_ft7_no_unbounded_global_axioms(g):
 prohibited={OWL.equivalentClass,OWL.disjointWith,OWL.sameAs,OWL.hasKey,OWL.propertyChainAxiom,OWL.equivalentProperty,OWL.inverseOf}
 assert not any(p in prohibited for _,p,_ in g)
 assert not list(g.triples((None,RDF.type,OWL.NamedIndividual)))
 assert not list(g.triples((None,RDF.type,OWL.FunctionalProperty)))
