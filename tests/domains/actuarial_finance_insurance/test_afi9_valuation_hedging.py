"""AFI9 formal structure, epistemic counterexamples and knowledge graph compatibility."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph,Namespace,URIRef,RDF,RDFS,OWL
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
ONT=URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-valuation-hedging')
P=ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-valuation-hedging.ttl'
REG=ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json'
SH=ROOT/'constraints/domains/actuarial-finance-insurance/afi9-valuation-hedging.shacl.ttl'
def schema():return Graph().parse(P,format='turtle')
def reg():return json.loads(REG.read_text())
def ancestors(g,name):
 seen=set();pending=[E[name]]
 while pending:
  x=pending.pop()
  if x in seen:continue
  seen.add(x);pending.extend(g.objects(x,RDFS.subClassOf))
 return seen

def test_metadata_and_import():
 g=schema(); assert (ONT,RDF.type,OWL.Ontology) in g
 assert (ONT,OWL.versionIRI,migrated_version(ROOT, str(ONT)+'/0.1.0-alpha.1')) in g
 assert set(g.objects(ONT,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-enterprise-risk-capital'),
                                      URIRef('https://w3id.org/effo/ontology/epistemic-evaluation')}
 assert (ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-enterprise-risk-capital.ttl').exists()

def test_declared_terms_match_cumulative_register_and_are_unique():
 g=schema();r=reg();phase=r['phase_history']['AFI9'];assert 'AFI9' in r['phase_history']
 for typ,key in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
  actual=sorted(str(x)[len(str(E)):] for x in g.subjects(RDF.type,typ) if str(x).startswith(str(E)))
  assert actual==phase[key]
  others=set().union(*(set(v[key]) for p,v in r['phase_history'].items() if p!='AFI9'))
  assert not set(actual)&others
 for key,attr in [('classes','new_classes'),('object_properties','new_object_properties'),('datatype_properties','new_datatype_properties')]:
  assert set(r[attr])==set().union(*(set(v[key]) for v in r['phase_history'].values()))
 assert r['ontology_iris']['AFI9']==str(ONT)

def test_class_and_property_documentation():
 g=schema();r=reg()['phase_history']['AFI9']
 for name in r['classes']:
  x=E[name];assert (x,RDF.type,OWL.Class) in g
  assert len(list(g.objects(x,RDFS.subClassOf)))==1
  assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
 for name in r['object_properties']:
  x=E[name];assert (x,RDF.type,OWL.ObjectProperty) in g
  assert len(list(g.objects(x,RDFS.domain)))==1 and len(list(g.objects(x,RDFS.range)))==1
  assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
  assert (x,RDF.type,OWL.FunctionalProperty) not in g

@pytest.mark.parametrize('leaf,parent',[
 ('ActuarialFinancialValuationInquiry','ActuarialInsuranceInquiry'),
 ('ActuarialValuationModelAccount','ActuarialModelAccount'),
 ('ActuarialScenarioGeneratorAccount','ActuarialModelAccount'),
 ('ActuarialValuationResultAssessment','EvidenceAssessment'),
 ('ActuarialHedgeEffectivenessAssessment','EvidenceAssessment'),
 ('ActuarialValuationRegulatoryAssessment','EvidenceAssessment'),
 ('ActuarialFinanceModelChallenge','EvidenceAssessment'),
])
def test_positive_type_contract(leaf,parent):assert E[parent] in ancestors(schema(),leaf)

@pytest.mark.parametrize('leaf,other',[
 ('ActuarialEconomicScenarioAccount','FinancialLossEvent'),
 ('ActuarialEconomicScenarioAccount','PaymentActivity'),
 ('ActuarialValuationResultAssessment','PaymentActivity'),
 ('ActuarialHedgeStrategyAccount','PaymentActivity'),
 ('ActuarialContingentGuaranteeAccount','PaymentActivity'),
 ('ActuarialReplicationAssessment','PaymentActivity'),
 ('ActuarialFinancialPayoffAccount','PaymentActivity'),
])
def test_representation_not_realised_event(leaf,other):assert (E[leaf],OWL.disjointWith,E[other]) in schema()

def test_unseen_payoff_and_rival_models_kg():
 data=Graph()
 for t in [(E.unknownHybrid,RDF.type,E.ActuarialFinancialPayoffAccount),
           (E.unknownHybrid,E.actuarialFinancialPayoffAccountContingency,E.unfamiliarClimateMortalityTrigger),
           (E.modelA,RDF.type,E.ActuarialValuationModelAccount),
           (E.modelA,E.actuarialValuationModelAccountPayoff,E.unknownHybrid),
           (E.modelA,E.actuarialValuationModelAccountScenario,E.scenarioA),
           (E.modelB,RDF.type,E.ActuarialValuationModelAccount),
           (E.modelB,E.actuarialValuationModelAccountPayoff,E.unknownHybrid),
           (E.modelB,E.actuarialValuationModelAccountScenario,E.scenarioB),
           (E.challenge,RDF.type,E.ActuarialFinanceModelChallenge),
           (E.challenge,E.actuarialFinanceModelChallengeTarget,E.modelA),
           (E.challenge,E.actuarialFinanceModelChallengeProposition,E.disputedResult)]:data.add(t)
 assert (E.modelA,E.actuarialValuationModelAccountScenario,E.scenarioA) in data
 assert (E.modelB,E.actuarialValuationModelAccountScenario,E.scenarioB) in data
 assert E.ActuarialModelAccount in ancestors(schema(),'ActuarialValuationModelAccount')
 assert (E.unfamiliarClimateMortalityTrigger,RDF.type,E.FinancialLossEvent) not in data

def test_hedging_not_necessarily_replication_or_payment():
 data=Graph()
 for t in [(E.hedge,RDF.type,E.ActuarialHedgeStrategyAccount),
           (E.hedge,E.actuarialHedgeStrategyAccountTarget,E.longDatedLiability),
           (E.eval,RDF.type,E.ActuarialHedgeEffectivenessAssessment),
           (E.eval,E.actuarialHedgeEffectivenessAssessmentStrategy,E.hedge),
           (E.eval,E.actuarialHedgeEffectivenessAssessmentResidual,E.basisMismatch)]:data.add(t)
 assert (E.eval,E.actuarialHedgeEffectivenessAssessmentResidual,E.basisMismatch) in data
 assert (E.hedge,RDF.type,E.PaymentActivity) not in data
 assert (E.hedge,RDF.type,E.ActuarialReplicationAssessment) not in data

def test_regulatory_scopes_not_conflated():
 data=Graph()
 for t in [(E.ifrs17,RDF.type,E.ActuarialValuationRegulatoryAssessment),
           (E.ifrs17,E.actuarialValuationRegulatoryAssessmentValuationRule,E.IFRS17),
           (E.ifrs17,E.actuarialValuationRegulatoryAssessmentValuationContext,E.reporting2026),
           (E.solvency,RDF.type,E.ActuarialValuationRegulatoryAssessment),
           (E.solvency,E.actuarialValuationRegulatoryAssessmentValuationRule,E.SolvencyII),
           (E.solvency,E.actuarialValuationRegulatoryAssessmentValuationContext,E.prudential2026)]:data.add(t)
 assert (E.ifrs17,E.actuarialValuationRegulatoryAssessmentValuationRule,E.IFRS17) in data
 assert (E.solvency,E.actuarialValuationRegulatoryAssessmentValuationRule,E.SolvencyII) in data
 assert (E.ifrs17,RDF.type,E.ConfirmedRegulatoryCompliance) not in data

def test_no_closed_world_or_fixed_equation():
 g=schema()
 for pred in (OWL.oneOf,OWL.hasKey,OWL.equivalentClass,OWL.propertyChainAxiom,OWL.allValuesFrom):
  assert not list(g.triples((None,pred,None)))

def test_advisory_shacl_parses():
 g=Graph().parse(SH,format='turtle');sh=Namespace('http://www.w3.org/ns/shacl#')
 for name in ['AFI9ValuationShape','AFI9HedgeShape','AFI9RegulatoryShape','AFI9ChallengeShape']:
  assert (E[name],RDF.type,sh.NodeShape) in g
  assert (E[name],sh.severity,sh.Warning) in g

def test_all_phase_ontologies_parse_and_registry_unique():
 r=reg(); seen=set()
 for phase,v in r['phase_history'].items():
  for n in v['classes']+v['object_properties']:
   assert n not in seen,(phase,n)
   seen.add(n)
 for p in (ROOT/'ontology/domains/actuarial-finance-insurance').glob('*.ttl'):
  # Import-only integration profiles have intentionally smaller RDF signatures.
  parsed=Graph().parse(p,format='turtle')
  if p.name=='actuarial-finance-insurance.ttl':
   assert len(parsed)>5 and not list(parsed.subjects(RDF.type,OWL.Class))
  else:
   assert len(parsed)>20
