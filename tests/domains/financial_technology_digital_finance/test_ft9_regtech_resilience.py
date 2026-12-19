"""FT9: operational technology and epistemic competency checks."""
from pathlib import Path
import json
import pytest
from rdflib import Graph,RDF,RDFS,OWL,Namespace,URIRef
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'ontology/domains/financial-technology-digital-finance';REG=ROOT/'registry/financial-technology-digital-finance-terms.json'
E=Namespace('https://w3id.org/effo/');URI=URIRef(str(E)+'ontology/domains/financial-technology-digital-finance-regtech-resilience')
SUFFIX=['foundations','payments','open-banking','alternative-finance','distributed-ledgers','digital-money','defi','financial-ai','regtech-resilience','epistemic-integration']
@pytest.fixture(scope='module')
def g():return Graph().parse(D/'financial-technology-digital-finance-regtech-resilience.ttl',format='turtle')
@pytest.fixture(scope='module')
def reg():return json.loads(REG.read_text())
def ancestors(g,c):
 seen=set();stack=[c]
 while stack:
  x=stack.pop()
  if x in seen:continue
  seen.add(x);stack.extend(g.objects(x,RDFS.subClassOf))
 return seen

def test_ft9_ontology_and_integrated_imports(g):
 assert (URI,RDF.type,OWL.Ontology) in g
 assert set(g.objects(URI,OWL.imports))=={URIRef(str(E)+'ontology/domains/financial-technology-digital-finance-financial-ai'),URIRef(str(E)+'ontology/core/rights-obligations')}
 x=Graph().parse(D/'financial-technology-digital-finance.ttl',format='turtle')
 root=URIRef(str(E)+'ontology/domains/financial-technology-digital-finance')
 assert set(x.objects(root,OWL.imports))=={URIRef(str(E)+'ontology/domains/financial-technology-digital-finance-'+s) for s in SUFFIX}
 assert (root,OWL.versionIRI,URIRef(str(root)+'/0.1.0-alpha.10')) in x

def test_ft9_strict_inventory(g,reg):
 expected={'FT1':(20,15),'FT2':(26,23),'FT3':(20,25),'FT4':(21,31),'FT5':(21,35),'FT6':(23,42),'FT7':(22,46),'FT8':(22,46),'FT9':(23,51)}
 assert reg['stage'] in {'FT9','FT10'}
 assert all(reg['stage_counts'][s]=={'classes':a,'properties':b} for s,(a,b) in expected.items())
 for s,(a,b) in expected.items():
  assert sum(x['introduced_in']==s for x in reg['classes'])==a
  assert sum(x['introduced_in']==s for x in reg['object_properties'])==b
 assert len({x['iri'] for x in reg['classes']})==len(reg['classes'])
 assert len({x['iri'] for x in reg['object_properties']})==len(reg['object_properties'])
 assert {x['iri'] for x in reg['classes']}.isdisjoint({x['iri'] for x in reg['object_properties']})
 assert set(g.subjects(RDF.type,OWL.Class))=={URIRef(x['iri']) for x in reg['classes'] if x['introduced_in']=='FT9'}
 assert set(g.subjects(RDF.type,OWL.ObjectProperty))=={URIRef(x['iri']) for x in reg['object_properties'] if x['introduced_in']=='FT9'}

def test_ft9_all_terms_defined_and_no_duplicates(g):
 terms=set(g.subjects(RDF.type,OWL.Class))|set(g.subjects(RDF.type,OWL.ObjectProperty))
 assert all(len(list(g.objects(t,RDFS.comment)))==1 and len(list(g.objects(t,RDFS.label)))==1 for t in terms)
 assert all(len(list(g.objects(p,RDFS.domain)))==1 and len(list(g.objects(p,RDFS.range)))==1 for p in g.subjects(RDF.type,OWL.ObjectProperty))
 for s in SUFFIX[:SUFFIX.index('regtech-resilience')]:
  old=Graph().parse(D/('financial-technology-digital-finance-'+s+'.ttl'),format='turtle')
  assert terms.isdisjoint(set(old.subjects(RDF.type,OWL.Class))|set(old.subjects(RDF.type,OWL.ObjectProperty)))

def test_ft9_unfamiliar_service_infers_broad_types(g):
 assert E.InformationContent in ancestors(g,E.CyberRiskScenarioAccount)
 assert E.DigitalFinancialArrangementAccount in ancestors(g,E.TechnologyComplianceArrangementAccount)
 evaluation = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
 assert (E.transferTargetEntity,RDFS.domain,E.ContextTransferAssessment) in evaluation
 assert (E.transferTargetEntity,RDFS.range,E.Entity) in evaluation
 assert (E.transferBridgePremise,RDFS.range,E.Proposition) in evaluation

def test_ft9_regulatory_record_not_compliance(g):
 assert (E.machineRuleText,RDFS.range,E.LegalRuleText) in g
 assert (E.complianceAssessmentJurisdiction,RDFS.range,E.Jurisdiction) in g
 assert (E.complianceAssessmentContext,RDFS.range,E.Context) in g
 for x in (E.DigitalRegulatoryReportAccount,E.RegulatoryMachineRuleAccount,E.SupervisoryFindingAccount):
  assert E.EconomicAgreement not in ancestors(g,x)
  assert E.PaymentActivity not in ancestors(g,x)

def test_ft9_identity_and_authentication_do_not_collapse(g):
 assert (E.authenticationAccountWitness,RDFS.range,E.AuthenticationOccurrence) in g
 assert (E.authenticationAccountClaim,RDFS.range,E.Proposition) in g
 assert E.AuthenticationOccurrence not in ancestors(g,E.AuthenticationEventAccount)
 assert E.AuthenticationOccurrence not in ancestors(g,E.DigitalIdentityAssertionAccount)
 assert (E.identityVerificationEvidence,RDFS.range,E.InformationContent) in g

def test_ft9_incident_report_not_event(g):
 assert (E.operationalIncidentWitness,RDFS.range,E.OperationalIncidentOccurrence) in g
 assert (E.incidentReportSubject,RDFS.range,E.OperationalIncidentAccount) in g
 assert E.OperationalIncidentOccurrence not in ancestors(g,E.DigitalIncidentReportAccount)
 assert E.OperationalIncidentOccurrence not in ancestors(g,E.OperationalIncidentAccount)

def test_ft9_resilience_assessment_not_resilience_certification(g):
 assert (E.resilienceAssessmentTolerance,RDFS.range,E.OperationalImpactToleranceAccount) in g
 assert (E.criticalServiceDependency,RDFS.range,E.Entity) in g
 assert (E.thirdPartyRiskCondition,RDFS.range,E.Proposition) in g
 assert E.Occurrence not in ancestors(g,E.OperationalResilienceAssessment)

def test_ft9_interoperable_incident_reporting_and_transfer(g):
 assert (E.incidentReportFormat,RDFS.range,E.InformationContent) in g
 assert (E.riskTransferEvidence,RDFS.range,E.InformationContent) in g
 assert (E.riskTransferEvidence,RDFS.domain,E.ContextTransferAssessment) in g

def test_ft9_no_global_truth_promotion(g):
 forbidden={OWL.equivalentClass,OWL.sameAs,OWL.hasKey,OWL.equivalentProperty,OWL.inverseOf,OWL.propertyChainAxiom}
 assert not any(p in forbidden for _,p,_ in g)
 assert not list(g.triples((None,RDF.type,OWL.NamedIndividual)))
