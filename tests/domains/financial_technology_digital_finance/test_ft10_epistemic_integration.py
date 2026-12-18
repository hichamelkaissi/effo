"""FT10 epistemic generalisation, cross-domain symbolic and knowledge-graph competency tests."""
from pathlib import Path
import json
from rdflib import Graph,URIRef,Namespace,RDF,RDFS,OWL
import pytest
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'ontology/domains/financial-technology-digital-finance'
REG=ROOT/'registry/financial-technology-digital-finance-terms.json'
E=Namespace('https://w3id.org/effo/')
STAGES=['foundations','payments','open-banking','alternative-finance','distributed-ledgers','digital-money','defi','financial-ai','regtech-resilience','epistemic-integration']
IRI=URIRef(str(E)+'ontology/domains/financial-technology-digital-finance-epistemic-integration')
@pytest.fixture(scope='module')
def g():return Graph().parse(D/'financial-technology-digital-finance-epistemic-integration.ttl',format='turtle')
@pytest.fixture(scope='module')
def all_g():
 graph=Graph()
 for s in STAGES:graph.parse(D/('financial-technology-digital-finance-'+s+'.ttl'),format='turtle')
 return graph
@pytest.fixture(scope='module')
def reg():return json.loads(REG.read_text())
def supers(g,x):
 found=set();todo=[x]
 while todo:
  t=todo.pop()
  if t in found:continue
  found.add(t);todo+=list(g.objects(t,RDFS.subClassOf))
 return found

def test_ft10_imports_and_exact_entry(g):
 assert (IRI,RDF.type,OWL.Ontology) in g
 assert set(g.objects(IRI,OWL.imports))=={URIRef(str(E)+'ontology/domains/financial-technology-digital-finance-regtech-resilience'),URIRef(str(E)+'ontology/domains/monetary-economics/monetary-arrangements')}
 root=URIRef(str(E)+'ontology/domains/financial-technology-digital-finance')
 entry=Graph().parse(D/'financial-technology-digital-finance.ttl',format='turtle')
 assert set(entry.objects(root,OWL.imports))=={URIRef(str(E)+'ontology/domains/financial-technology-digital-finance-'+s) for s in STAGES}
 assert (root,OWL.versionIRI,URIRef(str(root)+'/0.1.0-alpha.10')) in entry

def test_ft10_full_register_stage_invariants(g,reg,all_g):
 expect=[(20,15),(26,23),(21,25),(22,32),(22,37),(24,45),(23,48),(23,48),(24,53),(18,41)]
 assert reg['stage']=='FT10' and reg['version']=='0.1.0-alpha.10'
 for i,(c,p) in enumerate(expect,1):
  key=f'FT{i}'
  assert reg['stage_counts'][key]=={'classes':c,'properties':p}
  assert sum(x['introduced_in']==key for x in reg['classes'])==c
  assert sum(x['introduced_in']==key for x in reg['object_properties'])==p
 assert len(reg['classes'])==223 and len(reg['object_properties'])==367
 for k in ('classes','object_properties','datatype_properties'):
  assert len({x['iri'] for x in reg[k]})==len(reg[k])
 assert set(x['iri'] for x in reg['classes']).isdisjoint(x['iri'] for x in reg['object_properties'])
 assert {URIRef(x['iri']) for x in reg['classes']}==set(all_g.subjects(RDF.type,OWL.Class))
 assert {URIRef(x['iri']) for x in reg['object_properties']}==set(all_g.subjects(RDF.type,OWL.ObjectProperty))
 assert set(g.subjects(RDF.type,OWL.Class))=={URIRef(x['iri']) for x in reg['classes'] if x['introduced_in']=='FT10'}

def test_ft10_terms_have_metadata(g):
 terms=set(g.subjects(RDF.type,OWL.Class))|set(g.subjects(RDF.type,OWL.ObjectProperty))
 assert all(len(list(g.objects(t,RDFS.label)))==1 and len(list(g.objects(t,RDFS.comment)))==1 for t in terms)
 assert all(len(list(g.objects(t,RDFS.domain)))==1 and len(list(g.objects(t,RDFS.range)))==1 for t in g.subjects(RDF.type,OWL.ObjectProperty))

def test_ft10_new_mechanisms_infer_general_epistemic_types(g):
 assert E.InformationContent in supers(g,E.DigitalFinanceMechanismAccount)
 assert E.InformationContent in supers(g,E.DigitalFinanceCrossDomainCorrespondence)
 assert E.InformationContent in supers(g,E.DigitalFinanceReasoningTraceAccount)
 assert E.EvidenceAssessment in supers(g,E.DigitalFinanceNovelMechanismAssessment)
 assert E.FinancialTechnologyInquiry in supers(g,E.FinancialTechnologyCrossDomainInquiry)

def test_ft10_distinguishes_claim_inference_and_observation(g):
 for c in (E.DigitalFinanceConditionalInference,E.DigitalFinanceResearchClaimAccount,E.DigitalFinanceKnowledgeGraphStatementAccount,E.DigitalFinanceObservedOutcomeAccount):
  assert E.Occurrence not in supers(g,c)
  assert E.PaymentActivity not in supers(g,c)
  assert E.SettlementActivity not in supers(g,c)
  assert E.EconomicAgreement not in supers(g,c)
 assert (E.digitalInferenceConclusion,RDFS.range,E.Proposition) in g
 assert (E.digitalGraphStatementClaim,RDFS.range,E.Proposition) in g

def test_ft10_qualified_regulation_and_transfer(g):
 rights = Graph().parse(ROOT / 'ontology/core/rights-obligations.ttl')
 assert (E.DigitalFinanceRegulatoryApplicabilityAssessment,RDFS.subClassOf,E.RegulatoryApplicabilityAssessment) in g
 assert (E.regulatoryRuleApplicabilityAssessmentJurisdiction,RDFS.range,E.Jurisdiction) in rights
 assert (E.regulatoryAssessmentContext,RDFS.range,E.Context) in rights
 assert (E.digitalTransferDefeater,RDFS.range,E.InformationContent) in g
 assert (E.digitalTransferBoundaryCondition,RDFS.range,E.Proposition) in g
 assert not list(g.triples((None,OWL.sameAs,None)))
 assert not list(g.triples((None,OWL.equivalentClass,None)))

def test_ft10_graph_extraction_is_attributed_and_open_world(g):
 example=Graph();v=Namespace('https://example.org/ft10/')
 example.add((v.statement,RDF.type,E.DigitalFinanceKnowledgeGraphStatementAccount))
 example.add((v.statement,E.digitalGraphStatementClaim,v.claim))
 example.add((v.statement,E.digitalGraphStatementContext,v.context))
 example.add((v.assembly,E.digitalGraphAssemblyStatement,v.statement))
 result=list(example.query('SELECT ?claim WHERE { ?assembly <https://w3id.org/effo/digitalGraphAssemblyStatement> ?s . ?s <https://w3id.org/effo/digitalGraphStatementClaim> ?claim }'))
 assert result and result[0][0]==v.claim
 assert (v.claim,RDF.type,E.PaymentActivity) not in example
 assert (v.claim,RDF.type,E.EconomicObligation) not in example

def test_ft10_cross_domain_query_does_not_assume_identity(g):
 example=Graph();v=Namespace('https://example.org/transfer/')
 example.add((v.bridge,RDF.type,E.DigitalFinanceCrossDomainCorrespondence))
 example.add((v.bridge,E.crossDomainSourceMechanism,v.financialArrangement))
 example.add((v.bridge,E.crossDomainTargetMechanism,v.otherDomainMechanism))
 example.add((v.argument,E.digitalTransferCorrespondence,v.bridge))
 example.add((v.argument,E.digitalTransferBoundaryCondition,v.condition))
 assert list(example.query('ASK WHERE { ?arg <https://w3id.org/effo/digitalTransferCorrespondence> ?b ; <https://w3id.org/effo/digitalTransferBoundaryCondition> ?c . ?b <https://w3id.org/effo/crossDomainTargetMechanism> ?target }'))[0]
 assert (v.financialArrangement,OWL.sameAs,v.otherDomainMechanism) not in example

def test_ft10_rdfs_subclass_inference_on_novel_instance(g):
 instance=Graph();v=Namespace('https://example.org/novel/')
 instance.add((v.newArchitecture,RDF.type,E.DigitalFinanceNovelMechanismAssessment))
 # Sound local RDFS subclass chain: evaluation of novel mechanism is an evidence assessment.
 for parent in supers(g,E.DigitalFinanceNovelMechanismAssessment):
  if parent!=E.DigitalFinanceNovelMechanismAssessment:instance.add((v.newArchitecture,RDF.type,parent))
 assert (v.newArchitecture,RDF.type,E.EvidenceAssessment) in instance
 assert (v.newArchitecture,RDF.type,E.PaymentActivity) not in instance

def test_ft10_no_unqualified_axioms(g):
 forbidden={OWL.equivalentClass,OWL.sameAs,OWL.hasKey,OWL.equivalentProperty,OWL.inverseOf,OWL.propertyChainAxiom}
 assert not any(pred in forbidden for _,pred,_ in g)
 assert not list(g.subjects(RDF.type,OWL.NamedIndividual))
