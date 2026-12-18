"""AFI6 ontology contracts: evidence-aware reinsurance reasoning and regression."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]; E=Namespace('https://w3id.org/effo/')
ONT=URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-reinsurance-risk-sharing')
TTL=ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-reinsurance-risk-sharing.ttl'
REG=ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json'
SH=ROOT/'constraints/domains/actuarial-finance-insurance/afi6-reinsurance-risk-sharing.shacl.ttl'
def graph(): return Graph().parse(TTL,format='turtle')
def registry():return json.loads(REG.read_text())
def ancestors(g,c):
 seen=set();todo=[c]
 while todo:
  x=todo.pop()
  if x in seen:continue
  seen.add(x);todo.extend(g.objects(x,RDFS.subClassOf))
 return seen

def test_afi6_ontology_version_import():
 g=graph();assert (ONT,RDF.type,OWL.Ontology) in g
 assert (ONT,OWL.versionIRI,migrated_version(ROOT, str(ONT)+'/0.1.0-alpha.1')) in g
 assert set(g.objects(ONT,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-claims-reserving')}
 assert (ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-claims-reserving.ttl').exists()

def test_afi6_register_exact_and_noncrossing():
 g=graph();r=registry();h=r['phase_history'];p=h['AFI6'];assert 'AFI6' in h
 for kind,key in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
  actual=sorted(str(x)[len(str(E)):] for x in g.subjects(RDF.type,kind) if str(x).startswith(str(E)))
  assert actual==p[key]
  for phase,items in h.items():
   if phase!='AFI6': assert not(set(actual)&set(items[key]))
 assert r['ontology_iris']['AFI6']==str(ONT)
 assert set(r['new_classes'])==set().union(*(set(x['classes']) for x in h.values()))
 assert set(r['new_object_properties'])==set().union(*(set(x['object_properties']) for x in h.values()))

def test_afi6_class_definitions_and_properties():
 g=graph(); p=registry()['phase_history']['AFI6']
 for n in p['classes']:
  x=E[n];assert (x,RDF.type,OWL.Class) in g
  assert len(list(g.objects(x,RDFS.subClassOf)))==1
  assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
 for n in p['object_properties']:
  x=E[n];assert (x,RDF.type,OWL.ObjectProperty) in g
  assert len(list(g.objects(x,RDFS.domain)))==1 and len(list(g.objects(x,RDFS.range)))==1
  assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
  assert (x,RDF.type,OWL.FunctionalProperty) not in g

@pytest.mark.parametrize('leaf,parent',[
 ('RiskSharingArrangementAccount','InsuranceArrangementAccount'),
 ('AlternativeRiskSharingMechanismAccount','InsuranceArrangementAccount'),
 ('RiskTransferEffectivenessAssessment','InsuranceRiskTransferAssessment'),
 ('ReinsuranceRecoverableAssessment','ActuarialValuationAssessment'),
 ('RiskSharingDependenceAccount','ActuarialModelAccount'),
 ('ReinsuranceCounterpartyAssessment','EvidenceAssessment'),
 ('RiskSharingEvidenceRecord','InsuranceExperienceAccount'),
])
def test_afi6_positive_classification(leaf,parent):
 assert E[parent] in ancestors(graph(),E[leaf])

@pytest.mark.parametrize('cls,disjoint',[
 ('RiskSharingArrangementAccount','EconomicAgreement'),
 ('RiskSharingArrangementAccount','PaymentActivity'),
 ('ReinsuranceRecoverableAssessment','PaymentActivity'),
 ('RiskSharingStressScenario','FinancialLossEvent'),
 ('RiskSharingSettlementSpecification','PaymentActivity'),
])
def test_afi6_explicit_nonidentity(cls,disjoint):
 assert (E[cls],OWL.disjointWith,E[disjoint]) in graph()

def test_afi6_unknown_hybrid_mechanism_and_knowledge_graph():
 g=graph();data=Graph();x=E['hypotheticalNovelHybrid']
 for t in [(x,RDF.type,E.AlternativeRiskSharingMechanismAccount),
           (x,E.riskSharingArrangementAccountSource,E.paperVersion2026),
           (x,E.alternativeRiskSharingMechanismAccountReference,E.arbitraryUnseenMechanism),
           (x,E.riskSharingArrangementAccountClaim,E.transferClaim),
           (E.transferChallenge,RDF.type,E.RiskSharingMechanismChallenge),
           (E.transferChallenge,E.riskSharingMechanismChallengeTarget,x),
           (E.transferChallenge,E.riskSharingMechanismChallengeClaim,E.contestedClaim)]:data.add(t)
 assert (x,E.riskSharingArrangementAccountClaim,E.transferClaim) in data
 assert E.InsuranceArrangementAccount in ancestors(g,E.AlternativeRiskSharingMechanismAccount)
 assert (x,RDF.type,E.EconomicAgreement) not in data
 assert (x,RDF.type,E.PaymentActivity) not in data
 assert (E.transferClaim,RDF.type,E.AcceptedProposition) not in data

def test_afi6_recoverable_not_a_payment_or_regulatory_certificate():
 g=graph();data=Graph();x=E['scenarioRecoverable']
 data.add((x,RDF.type,E.ReinsuranceRecoverableAssessment))
 data.add((x,E.reinsuranceRecoverableAssessmentEstimate,E.hypotheticalSum))
 assert (x,RDF.type,E.PaymentActivity) not in data
 assert (x,RDF.type,E.FinancialAssetPosition) not in data
 assert not list(g.subjects(OWL.equivalentClass,E.PaymentActivity))

def test_afi6_no_forced_closed_world_or_universal_transfer():
 g=graph();terms=registry()['phase_history']['AFI6']
 assert not list(g.triples((None,OWL.oneOf,None)))
 assert not list(g.triples((None,OWL.hasKey,None)))
 assert not list(g.triples((None,OWL.equivalentClass,None)))
 assert not list(g.triples((None,OWL.propertyChainAxiom,None)))
 for name in terms['object_properties']:
  assert (E[name],RDF.type,OWL.TransitiveProperty) not in g

def test_afi6_optional_shapes_parse_and_link():
 g=Graph().parse(SH,format='turtle')
 assert len(g)>10
 assert (E.AFI6RecoverableShape,RDF.type,URIRef('http://www.w3.org/ns/shacl#NodeShape')) in g

def test_afi6_all_phases_parse_and_no_iri_redeclaration():
 reg=registry();classes={};props={}
 for phase,terms in reg['phase_history'].items():
  for n in terms['classes']:assert n not in classes, (phase,n,classes.get(n));classes[n]=phase
  for n in terms['object_properties']:assert n not in props, (phase,n,props.get(n));props[n]=phase
 for path in (ROOT/'ontology/domains/actuarial-finance-insurance').glob('*.ttl'):
  # Import-only integration profiles have intentionally smaller RDF signatures.
  parsed=Graph().parse(path,format='turtle')
  if path.name=='actuarial-finance-insurance.ttl':
   assert len(parsed)>5 and not list(parsed.subjects(RDF.type,OWL.Class))
  else:
   assert len(parsed)>20
