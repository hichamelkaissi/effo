"""AFI8 — insurance enterprise risk, capital and epistemic safeguards."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
ONT=URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-enterprise-risk-capital')
TTL=ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-enterprise-risk-capital.ttl'
REG=ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json'
SH=ROOT/'constraints/domains/actuarial-finance-insurance/afi8-enterprise-risk-capital.shacl.ttl'
def graph(): return Graph().parse(TTL,format='turtle')
def registry(): return json.loads(REG.read_text())
def closure(g,c):
 seen=set();pending=[c]
 while pending:
  x=pending.pop()
  if x in seen:continue
  seen.add(x);pending.extend(g.objects(x,RDFS.subClassOf))
 return seen

def test_afi8_metadata_and_import():
 g=graph(); assert (ONT,RDF.type,OWL.Ontology) in g
 assert (ONT,OWL.versionIRI,migrated_version(ROOT, str(ONT)+'/0.1.0-alpha.1')) in g
 assert set(g.objects(ONT,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-pensions-longevity')}
 assert (ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-pensions-longevity.ttl').exists()

def test_afi8_registry_and_no_duplicates():
 r=registry();h=r['phase_history'];v=h['AFI8'];g=graph();assert 'AFI8' in h
 for ty,key in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
  actual=sorted(str(n)[len(str(E)):] for n in g.subjects(RDF.type,ty) if str(n).startswith(str(E)))
  assert actual==v[key]
  assert not (set(actual)&set().union(*(set(other[key]) for ph,other in h.items() if ph!='AFI8')))
 for key,out in [('classes','new_classes'),('object_properties','new_object_properties'),('datatype_properties','new_datatype_properties')]:
  assert set(r[out])==set().union(*(set(v[key]) for v in h.values()))
 assert r['ontology_iris']['AFI8']==str(ONT)

def test_afi8_documented_class_and_property_shapes():
 g=graph();v=registry()['phase_history']['AFI8']
 for name in v['classes']:
  x=E[name];assert (x,RDF.type,OWL.Class) in g
  assert len(list(g.objects(x,RDFS.subClassOf)))==1
  assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
 for name in v['object_properties']:
  x=E[name];assert (x,RDF.type,OWL.ObjectProperty) in g
  assert len(list(g.objects(x,RDFS.domain)))==1
  assert len(list(g.objects(x,RDFS.range)))==1
  assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
  assert (x,RDF.type,OWL.FunctionalProperty) not in g

@pytest.mark.parametrize('leaf,parent',[
 ('InsuranceEnterpriseRiskInquiry','ActuarialInsuranceInquiry'),
 ('InsuranceRiskAggregationModelAccount','ActuarialModelAccount'),
 ('InsuranceRiskDependenceAccount','LossDependenceSpecification'),
 ('InsuranceCapitalModelAccount','ActuarialModelAccount'),
 ('InsuranceEconomicCapitalAssessment','EvidenceAssessment'),
 ('InsuranceRegulatoryCapitalAssessment','EvidenceAssessment'),
 ('InsuranceCapitalAdequacyAssessment','EvidenceAssessment'),
 ('InsuranceOwnRiskSolvencyAssessment','EvidenceAssessment'),
 ('InsuranceCapitalModelChallenge','EvidenceAssessment'),
])
def test_afi8_positive_class_inference(leaf,parent):
 assert E[parent] in closure(graph(),E[leaf])

@pytest.mark.parametrize('leaf,distinct',[
 ('InsuranceEnterpriseStressScenario','FinancialLossEvent'),
 ('InsuranceEnterpriseStressScenario','PaymentActivity'),
 ('InsuranceCapitalModelAccount','FinancialLossEvent'),
 ('InsuranceRegulatoryCapitalAssessment','PaymentActivity'),
 ('InsuranceOwnFundsAssessment','PaymentActivity'),
 ('InsuranceStressResultsAssessment','FinancialLossEvent'),
 ('InsuranceCapitalAllocationAccount','PaymentActivity'),
])
def test_afi8_nonconflation_axioms(leaf,distinct):
 assert (E[leaf],OWL.disjointWith,E[distinct]) in graph()

def test_afi8_unseen_systemic_risk_and_rival_models_kg():
 schema=graph();data=Graph()
 triples=[
  (E.unknownRisk,RDF.type,E.InsuranceRiskUniverseAccount),
  (E.unknownRisk,E.insuranceRiskUniverseAccountRisk,E.novelClimateCyberContagion),
  (E.unknownRisk,E.insuranceRiskUniverseAccountSource,E.preprintV2),
  (E.modelA,RDF.type,E.InsuranceRiskAggregationModelAccount),
  (E.modelA,E.insuranceRiskAggregationModelAccountComponent,E.novelClimateCyberContagion),
  (E.modelA,E.insuranceRiskAggregationModelAccountDependence,E.hypothesisA),
  (E.modelB,RDF.type,E.InsuranceRiskAggregationModelAccount),
  (E.modelB,E.insuranceRiskAggregationModelAccountDependence,E.hypothesisB),
  (E.challenge,RDF.type,E.InsuranceCapitalModelChallenge),
  (E.challenge,E.insuranceCapitalModelChallengeTarget,E.modelA),
  (E.challenge,E.insuranceCapitalModelChallengeProposition,E.counterexampleClaim),
  (E.challenge,E.insuranceCapitalModelChallengeSource,E.independentStudyV1),
 ]
 for triple in triples:data.add(triple)
 assert E.ActuarialModelAccount in closure(schema,E.InsuranceRiskAggregationModelAccount)
 assert (E.modelA,E.insuranceRiskAggregationModelAccountDependence,E.hypothesisA) in data
 assert (E.modelB,E.insuranceRiskAggregationModelAccountDependence,E.hypothesisB) in data
 assert (E.novelClimateCyberContagion,RDF.type,E.FinancialLossEvent) not in data
 assert (E.modelA,RDF.type,E.AcceptedProposition) not in data

def test_afi8_regulatory_vs_economic_capital_kg():
 data=Graph()
 triples=[
  (E.regCapital,RDF.type,E.InsuranceRegulatoryCapitalAssessment),
  (E.regCapital,E.insuranceRegulatoryCapitalAssessmentRegCapitalRegime,E.euSolvencySnapshot2026),
  (E.regCapital,E.insuranceRegulatoryCapitalAssessmentRegCapitalContext,E.jurisdiction2026),
  (E.econCapital,RDF.type,E.InsuranceEconomicCapitalAssessment),
  (E.econCapital,E.insuranceEconomicCapitalAssessmentModel,E.newCapitalModel),
  (E.assessment,RDF.type,E.InsuranceCapitalAdequacyAssessment),
  (E.assessment,E.insuranceCapitalAdequacyAssessmentCapital,E.regCapital),
  (E.assessment,E.insuranceCapitalAdequacyAssessmentEconomicCapital,E.econCapital),
  (E.assessment,E.insuranceCapitalAdequacyAssessmentClaim,E.disputedSolvencyClaim),
 ]
 for triple in triples:data.add(triple)
 assert (E.assessment,E.insuranceCapitalAdequacyAssessmentCapital,E.regCapital) in data
 assert (E.assessment,E.insuranceCapitalAdequacyAssessmentEconomicCapital,E.econCapital) in data
 assert (E.assessment,RDF.type,E.ConfirmedRegulatoryCompliance) not in data

def test_afi8_open_world_and_no_fixed_formula_axioms():
 g=graph();v=registry()['phase_history']['AFI8']
 for pred in (OWL.oneOf,OWL.hasKey,OWL.equivalentClass,OWL.propertyChainAxiom):
  assert not list(g.triples((None,pred,None)))
 for name in v['object_properties']:
  assert (E[name],RDF.type,OWL.TransitiveProperty) not in g
 assert not list(g.triples((None,OWL.allValuesFrom,None)))

def test_afi8_shacl_shapes_parse():
 g=Graph().parse(SH,format='turtle');sh=Namespace('http://www.w3.org/ns/shacl#')
 for label in ('AFI8RegulatoryCapitalShape','AFI8AggregationShape','AFI8ORSAQualityShape','AFI8ChallengeShape'):
  assert (E[label],RDF.type,sh.NodeShape) in g
  assert (E[label],sh.severity,sh.Warning) in g

def test_afi8_all_phase_modules_parse_and_unique():
 r=registry();seen=set()
 for defs in r['phase_history'].values():
  for name in defs['classes']+defs['object_properties']:
   assert name not in seen;seen.add(name)
 for ttl in (ROOT/'ontology/domains/actuarial-finance-insurance').glob('*.ttl'):
  # Import-only integration profiles have intentionally smaller RDF signatures.
  parsed=Graph().parse(ttl,format='turtle')
  if ttl.name=='actuarial-finance-insurance.ttl':
   assert len(parsed)>5 and not list(parsed.subjects(RDF.type,OWL.Class))
  else:
   assert len(parsed)>20
