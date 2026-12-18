"""AFI7: pensions, longevity and open-world epistemic competency."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
ONT=URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-pensions-longevity')
TTL=ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-pensions-longevity.ttl'
REG=ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json'
SH=ROOT/'constraints/domains/actuarial-finance-insurance/afi7-pensions-longevity.shacl.ttl'
def graph(): return Graph().parse(TTL,format='turtle')
def registry(): return json.loads(REG.read_text())
def closure(g,c):
 seen=set();pending=[c]
 while pending:
  x=pending.pop()
  if x in seen:continue
  seen.add(x);pending.extend(g.objects(x,RDFS.subClassOf))
 return seen

def test_afi7_metadata_and_local_import():
 g=graph();assert (ONT,RDF.type,OWL.Ontology) in g
 assert (ONT,OWL.versionIRI,migrated_version(ROOT, str(ONT)+'/0.1.0-alpha.2')) in g
 assert set(g.objects(ONT,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-reinsurance-risk-sharing'), URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-life-contingencies')}
 assert (ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-reinsurance-risk-sharing.ttl').exists()
 assert (ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-life-contingencies.ttl').exists()

def test_afi7_registry_coverage_and_uniqueness():
 g=graph();r=registry();h=r['phase_history'];terms=h['AFI7'];assert 'AFI7' in h
 for ty,key in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
  actual=sorted(str(s)[len(str(E)):] for s in g.subjects(RDF.type,ty) if str(s).startswith(str(E)))
  assert actual==terms[key]
  for phase,defs in h.items():
   if phase!='AFI7':assert not(set(actual)&set(defs[key]))
 for output,key in [('new_classes','classes'),('new_object_properties','object_properties'),('new_datatype_properties','datatype_properties')]:
  assert set(r[output])==set().union(*(set(x[key]) for x in h.values()))
 assert r['ontology_iris']['AFI7']==str(ONT)

def test_afi7_class_and_property_documentation():
 g=graph();items=registry()['phase_history']['AFI7']
 for name in items['classes']:
  x=E[name];assert (x,RDF.type,OWL.Class) in g
  assert len(list(g.objects(x,RDFS.subClassOf)))==1
  assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
 for name in items['object_properties']:
  x=E[name];assert (x,RDF.type,OWL.ObjectProperty) in g
  assert len(list(g.objects(x,RDFS.domain)))==1
  assert len(list(g.objects(x,RDFS.range)))==1
  assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
  assert (x,RDF.type,OWL.FunctionalProperty) not in g

@pytest.mark.parametrize('leaf,parent',[
 ('PensionLongevityInquiry','ActuarialInsuranceInquiry'),
 ('RetirementProvisionArrangementAccount','InsuranceArrangementAccount'),
 ('PensionBenefitSpecification','LifeContingentBenefitSpecification'),
 ('MortalityImprovementModelAccount','SurvivalModelAccount'),
 ('LongevityExperienceAccount','MortalityExperienceAccount'),
 ('PensionCashFlowProjection','LifeContingentCashFlowProjection'),
 ('PensionLiabilityValuationAssessment','ActuarialValuationAssessment'),
 ('LongevityRiskTransferMechanismAccount','RiskSharingArrangementAccount'),
 ('PensionFundingAssessment','EvidenceAssessment'),
])
def test_positive_subclass_inference(leaf,parent):
  assert E[parent] in closure(graph(),E[leaf])

@pytest.mark.parametrize('subject,excluded',[
 ('RetirementProvisionArrangementAccount','EconomicAgreement'),
 ('RetirementProvisionArrangementAccount','PaymentActivity'),
 ('PensionCashFlowProjection','PaymentActivity'),
 ('PensionCashFlowProjection','FinancialLossEvent'),
 ('DemographicProjectionScenario','FinancialLossEvent'),
 ('PensionLiabilityValuationAssessment','PaymentActivity'),
 ('PensionBenefitSpecification','PaymentActivity'),
])
def test_nonidentity_axiom(subject,excluded):
  assert (E[subject],OWL.disjointWith,E[excluded]) in graph()

def test_open_world_knowledge_graph_unknown_retirement_mechanism():
 schema=graph();data=Graph();a=E.experimentalRetirementCollective
 facts=[(a,RDF.type,E.RetirementProvisionArrangementAccount),
        (a,E.retirementProvisionArrangementAccountSource,E.unseenPaper2027),
        (a,E.retirementProvisionArrangementAccountClaim,E.candidateSharingClaim),
        (E.novelMechanism,RDF.type,E.LongevityRiskTransferMechanismAccount),
        (E.novelMechanism,E.longevityRiskTransferMechanismAccountTransferArrangement,a),
        (E.novelMechanism,E.longevityRiskTransferMechanismAccountTransferModel,E.newModel),
        (E.critique,RDF.type,E.PensionEvidenceAndMechanismChallenge),
        (E.critique,E.pensionEvidenceAndMechanismChallengeTarget,E.newModel),
        (E.critique,E.pensionEvidenceAndMechanismChallengeProposition,E.alternativeInterpretation)]
 for t in facts:data.add(t)
 assert E.RiskSharingArrangementAccount in closure(schema,E.LongevityRiskTransferMechanismAccount)
 assert (a,E.retirementProvisionArrangementAccountClaim,E.candidateSharingClaim) in data
 assert (a,RDF.type,E.EconomicAgreement) not in data
 assert (E.newModel,RDF.type,E.AcceptedProposition) not in data

def test_valuation_non_conflation_and_disagreement():
 g=graph();x=E.exampleValuation;data=Graph()
 data.add((x,RDF.type,E.PensionLiabilityValuationAssessment))
 data.add((x,E.pensionLiabilityValuationAssessmentValue,E.estimate2026))
 data.add((x,E.pensionLiabilityValuationAssessmentContext,E.accountingBasis))
 data.add((E.otherValuation,RDF.type,E.PensionLiabilityValuationAssessment))
 data.add((E.otherValuation,E.pensionLiabilityValuationAssessmentContext,E.fundingBasis))
 assert (x,RDF.type,E.EconomicObligation) not in data
 assert (x,RDF.type,E.PaymentActivity) not in data
 assert not list(g.triples((None,OWL.equivalentClass,E.EconomicObligation)))

def test_afi7_no_closed_product_or_demographic_enumerations():
 g=graph()
 for predicate in [OWL.oneOf,OWL.hasKey,OWL.equivalentClass,OWL.propertyChainAxiom]:
  assert not list(g.triples((None,predicate,None)))
 for name in registry()['phase_history']['AFI7']['object_properties']:
  assert (E[name],RDF.type,OWL.TransitiveProperty) not in g

def test_afi7_advisory_shacl_syntax():
 g=Graph().parse(SH,format='turtle')
 shapes=URIRef('http://www.w3.org/ns/shacl#NodeShape')
 for name in ['AFI7LiabilityShape','AFI7MortalityShape','AFI7RegulatoryShape']:
  assert (E[name],RDF.type,shapes) in g

def test_afi7_all_phases_parse():
 r=registry();seen_classes=set();seen_properties=set()
 for phase,defs in r['phase_history'].items():
  for n in defs['classes']:
   assert n not in seen_classes,(phase,n);seen_classes.add(n)
  for n in defs['object_properties']:
   assert n not in seen_properties,(phase,n);seen_properties.add(n)
 for f in (ROOT/'ontology/domains/actuarial-finance-insurance').glob('*.ttl'):
  # Import-only integration profiles have intentionally smaller RDF signatures.
  parsed=Graph().parse(f,format='turtle')
  if f.name=='actuarial-finance-insurance.ttl':
   assert len(parsed)>5 and not list(parsed.subjects(RDF.type,OWL.Class))
  else:
   assert len(parsed)>20
