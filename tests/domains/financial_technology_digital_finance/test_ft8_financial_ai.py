"""FT8 domain regressions and epistemically guarded KG competency tests."""
from pathlib import Path
import json
import pytest
from rdflib import Graph,RDF,RDFS,OWL,Namespace,URIRef
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'ontology/domains/financial-technology-digital-finance'
REG=ROOT/'registry/financial-technology-digital-finance-terms.json'
E=Namespace('https://w3id.org/effo/')
URI=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-financial-ai')
SUFFIX=['foundations','payments','open-banking','alternative-finance','distributed-ledgers','digital-money','defi','financial-ai','regtech-resilience','epistemic-integration']
@pytest.fixture(scope='module')
def g(): return Graph().parse(D/'financial-technology-digital-finance-financial-ai.ttl',format='turtle')
@pytest.fixture(scope='module')
def r(): return json.loads(REG.read_text())
def supers(g,cls):
 found=set(); todo=[cls]
 while todo:
  c=todo.pop()
  if c in found: continue
  found.add(c);todo+=list(g.objects(c,RDFS.subClassOf))
 return found

def test_ft8_imports_and_entry(g):
 assert (URI,RDF.type,OWL.Ontology) in g
 assert set(g.objects(URI,OWL.imports))=={URIRef(str(E)+'ontology/domains/financial-technology-digital-finance-defi'),URIRef(str(E)+'ontology/domains/machine-learning-explanations')}
 x=Graph().parse(D/'financial-technology-digital-finance.ttl',format='turtle')
 root=URIRef(str(E)+'ontology/domains/financial-technology-digital-finance')
 assert set(x.objects(root,OWL.imports))=={URIRef(str(E)+'ontology/domains/financial-technology-digital-finance-'+n) for n in SUFFIX}
 assert (root,OWL.versionIRI,URIRef(str(root)+'/0.1.0-alpha.10')) in x

def test_ft8_inventory_and_no_redefinitions(g,r):
 expected={'FT1':(20,15),'FT2':(26,23),'FT3':(20,25),'FT4':(21,31),'FT5':(21,35),'FT6':(23,42),'FT7':(22,46),'FT8':(22,46)}
 assert r['stage'] in {'FT8','FT9','FT10'}
 assert all(r['stage_counts'][k]=={'classes':a,'properties':b} for k,(a,b) in expected.items())
 for stage,(a,b) in expected.items():
  assert sum(x['introduced_in']==stage for x in r['classes'])==a
  assert sum(x['introduced_in']==stage for x in r['object_properties'])==b
 assert len({x['iri'] for x in r['classes']})==len(r['classes'])
 assert len({x['iri'] for x in r['object_properties']})==len(r['object_properties'])
 assert {x['iri'] for x in r['classes']}.isdisjoint({x['iri'] for x in r['object_properties']})
 assert set(g.subjects(RDF.type,OWL.Class))=={URIRef(x['iri']) for x in r['classes'] if x['introduced_in']=='FT8'}
 assert set(g.subjects(RDF.type,OWL.ObjectProperty))=={URIRef(x['iri']) for x in r['object_properties'] if x['introduced_in']=='FT8'}
 current=set(g.subjects(RDF.type,OWL.Class))|set(g.subjects(RDF.type,OWL.ObjectProperty))
 for s in SUFFIX[:SUFFIX.index('financial-ai')]:
  p=Graph().parse(D/('financial-technology-digital-finance-'+s+'.ttl'),format='turtle')
  assert current.isdisjoint(set(p.subjects(RDF.type,OWL.Class))|set(p.subjects(RDF.type,OWL.ObjectProperty)))

def test_ft8_metadata_completeness(g):
 terms=set(g.subjects(RDF.type,OWL.Class))|set(g.subjects(RDF.type,OWL.ObjectProperty))
 assert all(len(list(g.objects(x,RDFS.comment)))==1 and len(list(g.objects(x,RDFS.label)))==1 for x in terms)
 assert all(len(list(g.objects(x,RDFS.domain)))==1 and len(list(g.objects(x,RDFS.range)))==1 for x in g.subjects(RDF.type,OWL.ObjectProperty))

def test_ft8_inference_generalises_beyond_finance(g):
 assert E.InformationContent in supers(g,E.FinancialPredictionAccount)
 assert E.InformationContent in supers(g,E.AlgorithmicDecisionAccount)
 assert E.DigitalFinancialArrangementAccount in supers(g,E.WealthTechnologyArrangementAccount)
 assert E.FinancialRecommendationAccount in supers(g,E.AlgorithmicPortfolioProposalAccount)
 evaluation = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
 assert (E.transferTargetEntity,RDFS.domain,E.ContextTransferAssessment) in evaluation
 assert (E.transferTargetEntity,RDFS.range,E.Entity) in evaluation
 assert (E.financialAITransferCondition,RDFS.range,E.Proposition) in g

def test_ft8_predicted_is_not_realised(g):
 for account in (E.FinancialPredictionAccount,E.FinancialRecommendationAccount,E.AlgorithmicDecisionAccount,E.AlgorithmicPortfolioProposalAccount,E.DigitalClaimsAssessmentAccount):
  for disallowed in (E.PaymentActivity,E.SettlementActivity,E.InvestmentActivity,E.EconomicAgreement,E.OwnershipRight,E.AutomatedFinancialDecisionOccurrence):
   assert disallowed not in supers(g,account)
 assert (E.algorithmicDecisionWitness,RDFS.range,E.AutomatedFinancialDecisionOccurrence) in g
 assert (E.algorithmicDecisionClaim,RDFS.range,E.Proposition) in g

def test_ft8_input_data_not_validity_or_fairness(g):
 assert (E.underwritingAssessmentInput,RDFS.range,E.AlternativeFinancialDataAccount) in g
 assert E.EvidenceAssessment in supers(g,E.FinancialAIFairnessAssessment)
 assert (E.financialAIFairnessEvidence,RDFS.range,E.InformationContent) in g
 assert (E.financialAIExplanationEvidence,RDFS.range,E.InformationContent) in g
 assert E.FinancialAIFairnessAssessment not in supers(g,E.AlternativeFinancialDataAccount)

def test_ft8_oversight_and_contestability_no_execution(g):
 assert (E.financialAIWorkflowOversight,RDFS.range,E.FinancialAIHumanOversightAccount) in g
 assert (E.financialAIContestabilityProcedure,RDFS.range,E.InformationContent) in g
 assert E.AutomatedFinancialDecisionOccurrence not in supers(g,E.FinancialAIHumanOversightAccount)

def test_ft8_regulatory_context_not_compliance(g):
 assert (E.financialAIRegulatoryJurisdiction,RDFS.range,E.Jurisdiction) in g
 assert (E.financialAIRegulatoryContext,RDFS.range,E.Context) in g
 assert E.EvidenceAssessment in supers(g,E.FinancialAIRegulatoryAssessment)

def test_ft8_no_unsafe_global_axioms(g):
 forbidden={OWL.equivalentClass,OWL.sameAs,OWL.hasKey,OWL.equivalentProperty,OWL.inverseOf,OWL.propertyChainAxiom}
 assert not any(p in forbidden for _,p,_ in g)
 assert not list(g.triples((None,RDF.type,OWL.NamedIndividual)))
