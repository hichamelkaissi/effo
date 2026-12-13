"""MEC6: epistemically cautious links among monetary, banking, network, regulatory and fiscal accounts."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
X=Namespace('urn:effo:mec6:illustrative:')
U=Namespace('urn:effo:mec6:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/liquidity-support-stability')
ONT='ontology/domains/monetary-economics/liquidity-support-stability.ttl'
REV='constraints/domains/monetary-economics/liquidity-support-review.ttl'
FIN='tests/fixtures/domains/monetary-economics/mec6_liquidity_stability.ttl'
UN='tests/fixtures/domains/monetary-economics/mec6_unseen.ttl'
REG='docs/specifications/domains/monetary-economics-mec6-competencies.json'
PROPS={'liquiditySupportOperation': 'CentralBankOperationAssessmentSpecification', 'liquiditySupportFramework': 'MonetaryPolicyFrameworkAssessmentSpecification', 'liquiditySupportFacilityAccount': 'InformationContent', 'liquiditySupportFundingScenario': 'FundingLiquidityScenarioSpecification', 'liquiditySupportRiskResponse': 'RiskResponseSpecification', 'liquiditySupportCollateralAccount': 'InformationContent', 'liquiditySupportNetworkAccount': 'FinancialNetworkSnapshot', 'liquiditySupportPrudentialAccount': 'PrudentialAssessmentSpecification', 'liquiditySupportFiscalPosition': 'FiscalPositionAssessmentSpecification', 'liquiditySupportFinancialPosition': 'FinancialPosition', 'liquiditySupportAuthorityAccount': 'InformationContent', 'liquiditySupportContext': 'Context', 'liquiditySupportSource': 'SourceVersion', 'liquiditySupportModel': 'ModelSpecification', 'liquiditySupportProposition': 'Proposition', 'liquiditySupportEvidenceAssessment': 'EvidenceAssessment'}
IMPORTS=['https://w3id.org/effo/ontology/domains/monetary-economics/monetary-policy-frameworks', 'https://w3id.org/effo/ontology/domains/banking/banking-balance-sheet-liquidity', 'https://w3id.org/effo/ontology/domains/banking/banking-risk-response', 'https://w3id.org/effo/ontology/domains/financial-networks/financial-network-foundations', 'https://w3id.org/effo/ontology/domains/financial-institutions-regulation/prudential-assessment', 'https://w3id.org/effo/ontology/domains/public-economics/fiscal-positions-and-scenarios']

def read(path):return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def schema():return read(ONT)
@pytest.fixture(scope='module')
def financial():return read(FIN)
@pytest.fixture(scope='module')
def unseen():return read(UN)

def bounded_rdfs(schema,data):
 g=schema+data
 for _ in range(12):
  previous=len(g)
  for prop,_,cls in list(g.triples((None,RDFS.domain,None))):
   for s in list(g.subjects(prop,None)):g.add((s,RDF.type,cls))
  for prop,_,cls in list(g.triples((None,RDFS.range,None))):
   for o in list(g.objects(None,prop)):
    if isinstance(o,URIRef):g.add((o,RDF.type,cls))
  for sub,_,parent in list(g.triples((None,RDFS.subClassOf,None))):
   for s in list(g.subjects(RDF.type,sub)):g.add((s,RDF.type,parent))
  if previous==len(g):break
 return g

# All sixteen links must be joined to typed cross-domain witnesses, with a common context,
# source and model when those supporting accounts specify one. This is retrieval, not causality.
QUERY="""PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?case ?operation ?source WHERE {
 VALUES (?case ?context ?source ?model) {
  (<urn:effo:mec6:illustrative:support> <urn:effo:mec6:illustrative:context> <urn:effo:mec6:illustrative:source> <urn:effo:mec6:illustrative:model>)
 }
 ?case a e:LiquiditySupportStabilityAssessmentSpecification ;
  e:liquiditySupportOperation ?operation ; e:liquiditySupportFramework ?framework ;
  e:liquiditySupportFacilityAccount ?facility ; e:liquiditySupportFundingScenario ?scenario ;
  e:liquiditySupportRiskResponse ?response ; e:liquiditySupportCollateralAccount ?collateral ;
  e:liquiditySupportNetworkAccount ?network ; e:liquiditySupportPrudentialAccount ?prudential ;
  e:liquiditySupportFiscalPosition ?fiscal ; e:liquiditySupportFinancialPosition ?position ;
  e:liquiditySupportAuthorityAccount ?authority ; e:liquiditySupportContext ?context ;
  e:liquiditySupportSource ?source ; e:liquiditySupportModel ?model ;
  e:liquiditySupportProposition ?claim ; e:liquiditySupportEvidenceAssessment ?evidence .
 ?operation a e:CentralBankOperationAssessmentSpecification ; e:centralOperationContext ?context ; e:centralOperationFacilityAccount ?facility .
 ?framework a e:MonetaryPolicyFrameworkAssessmentSpecification ; e:policyFrameworkOperation ?operation ; e:policyFrameworkContext ?context ; e:policyFrameworkModel ?model .
 ?facility a e:InformationContent . ?collateral a e:InformationContent . ?authority a e:InformationContent .
 ?scenario a e:FundingLiquidityScenarioSpecification ; e:liquidityScenarioContext ?context ; e:liquidityScenarioSource ?source .
 ?response a e:RiskResponseSpecification ; e:responseContext ?context .
 ?network a e:FinancialNetworkSnapshot ; e:fnSnapshotSource ?source .
 ?prudential a e:PrudentialAssessmentSpecification ; e:prudentialContext ?context ; e:prudentialSource ?source .
 ?fiscal a e:FiscalPositionAssessmentSpecification ; e:fiscalPositionContext ?context ; e:fiscalPositionSource ?source .
 ?position a e:FinancialPosition . ?claim a e:Proposition . ?evidence a e:EvidenceAssessment .
}"""

def result(g):return {tuple(row) for row in g.query(QUERY)}

def test_mec6_identity(schema):
 assert set(schema.subjects(RDF.type,OWL.Ontology))=={IRI}
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema
 assert set(schema.objects(IRI,OWL.imports))=={URIRef(s) for s in IMPORTS}

def test_mec6_minimal_vocabulary(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={E.LiquiditySupportStabilityAssessmentSpecification}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[p] for p in PROPS}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
 assert (E.LiquiditySupportStabilityAssessmentSpecification,RDFS.subClassOf,E.InformationContent) in schema

@pytest.mark.parametrize('prop,range_type', sorted(PROPS.items()))
def test_mec6_property_contract(schema,prop,range_type):
 assert (E[prop],RDFS.domain,E.LiquiditySupportStabilityAssessmentSpecification) in schema
 assert (E[prop],RDFS.range,E[range_type]) in schema
 assert list(schema.objects(E[prop],RDFS.label))
 assert list(schema.objects(E[prop],RDFS.comment))

def test_mec6_open_world(schema):
 forbidden={OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.someValuesFrom,OWL.allValuesFrom,OWL.oneOf}
 assert not any(p in forbidden for _,p,_ in schema)
 assert not list(schema.subjects(RDF.type,OWL.Restriction))
 assert not list(schema.subjects(RDF.type,OWL.FunctionalProperty))

def test_mec6_no_canonical_individuals(schema):
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert not any(str(s).startswith('urn:effo:mec6:') for s in schema.subjects())

def test_mec6_domain_range(schema):
 g=Graph();a=URIRef('urn:effo:partial:assessment');b=URIRef('urn:effo:partial:prudential')
 g.add((a,E.liquiditySupportPrudentialAccount,b))
 close=bounded_rdfs(schema,g)
 assert (a,RDF.type,E.LiquiditySupportStabilityAssessmentSpecification) in close
 assert (a,RDF.type,E.InformationContent) in close
 assert (b,RDF.type,E.PrudentialAssessmentSpecification) in close

def test_mec6_full_join(financial):
 assert result(financial)=={(X.support,X.operation,X.source)}

@pytest.mark.parametrize('prop',sorted(PROPS))
def test_mec6_critical_link_removed(financial,prop):
 g=financial+Graph()
 for o in list(g.objects(X.support,E[prop])):g.remove((X.support,E[prop],o))
 assert not result(g)

@pytest.mark.parametrize('prop',sorted(PROPS))
def test_mec6_orphan_replacement_rejected(financial,prop):
 g=financial+Graph()
 for o in list(g.objects(X.support,E[prop])):g.remove((X.support,E[prop],o))
 g.add((X.support,E[prop],URIRef('urn:effo:mec6:orphan:'+prop)))
 assert not result(g)

@pytest.mark.parametrize('s,p,wrong',[
 ('operation','centralOperationContext','other_context'),
 ('operation','centralOperationFacilityAccount','foreign_source'),
 ('framework','policyFrameworkOperation','foreign_source'),
 ('framework','policyFrameworkModel','other_model'),
 ('scenario','liquidityScenarioContext','other_context'),
 ('scenario','liquidityScenarioSource','foreign_source'),
 ('response','responseContext','other_context'),
 ('network','fnSnapshotSource','foreign_source'),
 ('prudential','prudentialContext','other_context'),
 ('prudential','prudentialSource','foreign_source'),
 ('fiscal','fiscalPositionContext','other_context'),
 ('fiscal','fiscalPositionSource','foreign_source'),
])
def test_mec6_cross_domain_mismatch_rejected(financial,s,p,wrong):
 g=financial+Graph();g.set((X[s],E[p],X[wrong]));assert not result(g)

def test_mec6_competing_claims_not_truth(financial,schema):
 assert set(financial.objects(X.support,E.liquiditySupportProposition))=={X.claim,X.challenge}
 close=bounded_rdfs(schema,financial)
 for c in (X.claim,X.challenge):
  assert (c,RDF.type,E.Proposition) in close
  assert (c,RDF.type,E.RealisedOutcomeRecord) not in close

def test_mec6_support_not_execution(financial,schema):
 close=bounded_rdfs(schema,financial)
 for term in (X.support,X.facility,X.operation,X.scenario):
  for forbidden in (E.PaymentActivity,E.FinancialLossEvent,E.MarketTransaction):
   assert (term,RDF.type,forbidden) not in close

def test_mec6_prudential_not_liquidity_permission(financial,schema):
 close=bounded_rdfs(schema,financial)
 assert (X.prudential,RDF.type,E.PrudentialAssessmentSpecification) in close
 assert (X.prudential,RDF.type,E.LegalApplicabilityRecord) not in close
 assert (X.facility,RDF.type,E.LegalRule) not in close

def test_mec6_fiscal_not_guarantee(financial,schema):
 close=bounded_rdfs(schema,financial)
 assert (X.fiscal,RDF.type,E.FiscalPositionAssessmentSpecification) in close
 assert (X.fiscal,RDF.type,E.EconomicObligation) not in close

def test_mec6_unseen_reuse(unseen,schema):
 close=bounded_rdfs(schema,unseen)
 assert (U.allocation,RDF.type,E.InformationContent) in close
 assert (U.stress,RDF.type,E.FundingLiquidityScenarioSpecification) in close
 assert set(unseen.objects(U.allocation,E.liquiditySupportProposition))=={U.reliability_claim,U.scarcity_claim}
 assert (U.allocation,RDF.type,E.EconomicActivity) not in close

def test_mec6_advisory_shapes_only():
 g=read(REV);shapes=set(g.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==4
 assert all((s,SH.severity,SH.Warning) in g for s in shapes)
 for p in (SH.minCount,SH.maxCount,SH.closed,SH['class']):assert not list(g.triples((None,p,None)))

def test_mec6_roundtrip(financial,unseen):
 for g in (financial,unseen):assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)

def test_mec6_source_register():
 r=json.loads((ROOT/REG).read_text())
 assert r['phase']=='MEC6' and r['classes_added']==1 and r['object_properties_added']==len(PROPS)
 assert len(r['competency_questions'])>=20
 assert len({q['id'] for q in r['competency_questions']})==len(r['competency_questions'])
 assert all(q['test'] in globals() and q['sources'] and set(q['sources'])<=set(r['sources']) for q in r['competency_questions'])
 assert all(s['location'] and s['supports'] for s in r['sources'].values())

def test_mec6_full_import_planner_if_available():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Complete repository import planner not staged')
 modules=inventory(ROOT);closure=plan(modules,[str(IRI)])
 assert closure[-1]['iri']==str(IRI)
 assert {m['iri'] for m in closure}>={str(IRI),*IMPORTS}

def test_mec6_optional_pyshacl_if_available(financial,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL not installed')
 shapes=read(REV)
 for d in (financial,unseen):
  conforms,_,_=validate(d,shacl_graph=shapes,advanced=True,allow_warnings=True)
  assert conforms
