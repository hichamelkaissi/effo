"""PET6: contextual fiscal governance, social choice and policy evaluation."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:pet6:fiscal:')
U=Namespace('urn:effo:pet6:unseen:')
BASE='https://w3id.org/effo/ontology/domains/public-economics/'
IRI=URIRef(BASE+'fiscal-governance-policy-evaluation')
ONT='ontology/domains/public-economics/fiscal-governance-policy-evaluation.ttl'
REV='constraints/domains/public-economics/fiscal-governance-review.ttl'
FIN='tests/fixtures/domains/public-economics/pet6_fiscal_governance.ttl'
UN='tests/fixtures/domains/public-economics/pet6_unseen.ttl'
REG='docs/specifications/domains/public-economics-pet6-competencies.json'
CLS=E.FiscalGovernanceEvaluationSpecification
PROPS={'fiscalGovernanceFiscalAccount': 'PublicFinanceArrangementSpecification', 'fiscalGovernancePositionAccount': 'FiscalPositionAssessmentSpecification', 'fiscalGovernanceOversightAccount': 'InstitutionalOversightSpecification', 'fiscalGovernanceDecision': 'DecisionSituation', 'fiscalGovernanceAlternative': 'SocialAlternativeSpecification', 'fiscalGovernanceWelfareAccount': 'WelfareEvaluationSpecification', 'fiscalGovernanceRule': 'InstitutionalRule', 'fiscalGovernanceContext': 'Context', 'fiscalGovernanceSource': 'SourceVersion', 'fiscalGovernanceModel': 'ModelSpecification', 'fiscalGovernanceProposition': 'Proposition', 'fiscalGovernanceEvidenceAssessment': 'EvidenceAssessment'}
def graph(path):return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def schema():return graph(ONT)
@pytest.fixture(scope='module')
def fin():return graph(FIN)
@pytest.fixture(scope='module')
def unseen():return graph(UN)
@pytest.fixture(scope='module')
def reg():return json.loads((ROOT/REG).read_text(encoding='utf8'))
def without(g,*triples):
 h=Graph()
 for t in g:h.add(t)
 for t in triples:h.remove(t)
 return h
QUERY="""PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?review ?fiscal ?position ?oversight ?choice ?alternative ?evaluation WHERE {
 ?review a e:FiscalGovernanceEvaluationSpecification ;
   e:fiscalGovernanceFiscalAccount ?fiscal ; e:fiscalGovernancePositionAccount ?position ;
   e:fiscalGovernanceOversightAccount ?oversight ; e:fiscalGovernanceDecision ?choice ;
   e:fiscalGovernanceAlternative ?alternative ; e:fiscalGovernanceWelfareAccount ?evaluation ;
   e:fiscalGovernanceRule ?rule ; e:fiscalGovernanceModel ?model ; e:fiscalGovernanceContext ?context .
 ?fiscal a e:PublicFinanceArrangementSpecification ; e:publicFinanceContext ?context .
 ?position a e:FiscalPositionAssessmentSpecification ; e:fiscalPositionFiscalAccount ?fiscal ; e:fiscalPositionContext ?context .
 ?oversight a e:InstitutionalOversightSpecification ; e:oversightDecision ?choice ; e:oversightRule ?rule ; e:oversightContext ?context .
 ?choice a e:DecisionSituation ; e:decisionScope ?context .
 ?evaluation a e:WelfareEvaluationSpecification ; e:wfEvaluationAlternative ?alternative ; e:wfEvaluationModel ?model .
 ?alternative e:wfAlternativeModel ?model .
}"""
def joined(g,context):return {tuple(r) for r in g.query(QUERY,initBindings={'context':context})}
def closure(schema,data):
 out=schema+data
 for _ in range(6):
  old=len(out)
  for p,_,r in list(out.triples((None,RDFS.domain,None))):
   for s in list(out.subjects(p,None)):out.add((s,RDF.type,r))
  for p,_,r in list(out.triples((None,RDFS.range,None))):
   for o in list(out.objects(None,p)):
    if isinstance(o,URIRef):out.add((o,RDF.type,r))
  for sub,_,sup in list(out.triples((None,RDFS.subClassOf,None))):
   for s in list(out.subjects(RDF.type,sub)):out.add((s,RDF.type,sup))
  if len(out)==old:break
 return out

def test_pet6_ontology_identity(schema):
 assert set(schema.subjects(RDF.type,OWL.Ontology))=={IRI}
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema

def test_pet6_imports(schema):
 assert set(schema.objects(IRI,OWL.imports))=={URIRef(BASE+'fiscal-positions-and-scenarios'),URIRef('https://w3id.org/effo/ontology/domains/microeconomics-welfare-social-choice'),URIRef('https://w3id.org/effo/ontology/domains/banking-institutional-oversight')}

def test_pet6_exact_vocabulary(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={CLS}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[k] for k in PROPS}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))

def test_pet6_class_parent(schema):assert (CLS,RDFS.subClassOf,E.InformationContent) in schema

@pytest.mark.parametrize('p,range_name',list(PROPS.items()))
def test_pet6_property_contract(schema,p,range_name):
 assert (E[p],RDFS.domain,CLS) in schema
 assert (E[p],RDFS.range,E[range_name]) in schema
 assert list(schema.objects(E[p],RDFS.comment))

def test_pet6_no_universal_assertions(schema):
 forbidden={OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,OWL.someValuesFrom,OWL.allValuesFrom}
 assert not any(p in forbidden for _,p,_ in schema)
 assert not list(schema.subjects(RDF.type,OWL.Restriction))
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert not any(str(t).startswith('urn:effo:pet6:') for triple in schema for t in triple)

def test_pet6_positive_domain_range(schema):
 d=Graph();d.add((F.untyped,E.fiscalGovernanceOversightAccount,F.untyped_oversight))
 result=closure(schema,d)
 assert (F.untyped,RDF.type,CLS) in result
 assert (F.untyped,RDF.type,E.InformationContent) in result
 assert (F.untyped_oversight,RDF.type,E.InstitutionalOversightSpecification) in result
 assert (F.untyped,RDF.type,E.PaymentActivity) not in result

def test_pet6_fiscal_join(fin):
 assert joined(fin,F.uk_review_2026)=={(F.policy_review,F.fiscal_plan,F.debt_forecast,F.oversight,F.budget_choice,F.alternative_a,F.appraisal)}

def test_pet6_unseen_join(unseen):
 assert joined(unseen,U.habitat_council_cycle)=={(U.collective_review,U.allocation,U.resource_outlook,U.oversight,U.collective_vote,U.reuse_water,U.appraisal)}

def test_pet6_wrong_period(fin):assert not joined(fin,F.uk_review_2024)
def test_pet6_wrong_unseen_period(unseen):assert not joined(unseen,U.old_cycle)

def test_pet6_orphan_not_joined(fin):
 assert (F.orphan,RDF.type,CLS) in fin
 assert all(r[0]!=F.orphan for r in joined(fin,F.uk_review_2026))

@pytest.mark.parametrize('s,p,o',[
 (F.policy_review,E.fiscalGovernanceFiscalAccount,F.fiscal_plan),
 (F.policy_review,E.fiscalGovernancePositionAccount,F.debt_forecast),
 (F.policy_review,E.fiscalGovernanceOversightAccount,F.oversight),
 (F.policy_review,E.fiscalGovernanceDecision,F.budget_choice),
 (F.policy_review,E.fiscalGovernanceAlternative,F.alternative_a),
 (F.policy_review,E.fiscalGovernanceWelfareAccount,F.appraisal),
 (F.policy_review,E.fiscalGovernanceRule,F.budget_rule),
 (F.policy_review,E.fiscalGovernanceModel,F.appraisal_model),
 (F.policy_review,E.fiscalGovernanceContext,F.uk_review_2026),
 (F.fiscal_plan,E.publicFinanceContext,F.uk_review_2026),
 (F.debt_forecast,E.fiscalPositionFiscalAccount,F.fiscal_plan),
 (F.debt_forecast,E.fiscalPositionContext,F.uk_review_2026),
 (F.oversight,E.oversightDecision,F.budget_choice),
 (F.oversight,E.oversightRule,F.budget_rule),
 (F.oversight,E.oversightContext,F.uk_review_2026),
 (F.budget_choice,E.decisionScope,F.uk_review_2026),
 (F.appraisal,E.wfEvaluationAlternative,F.alternative_a),
 (F.appraisal,E.wfEvaluationModel,F.appraisal_model),
 (F.alternative_a,E.wfAlternativeModel,F.appraisal_model),
])
def test_pet6_mutation_required_financial_join(fin,s,p,o):
 assert not joined(without(fin,(s,p,o)),F.uk_review_2026)

def test_pet6_mismatched_oversight(fin):
 g=without(fin,(F.oversight,E.oversightDecision,F.budget_choice))
 g.add((F.oversight,E.oversightDecision,F.other_choice))
 assert not joined(g,F.uk_review_2026)

def test_pet6_mismatched_welfare(fin):
 g=without(fin,(F.appraisal,E.wfEvaluationAlternative,F.alternative_a))
 g.add((F.appraisal,E.wfEvaluationAlternative,F.unlisted_alternative))
 assert not joined(g,F.uk_review_2026)

def test_pet6_mismatched_position(fin):
 g=without(fin,(F.debt_forecast,E.fiscalPositionFiscalAccount,F.fiscal_plan))
 g.add((F.debt_forecast,E.fiscalPositionFiscalAccount,F.historical_plan))
 assert not joined(g,F.uk_review_2026)

def test_pet6_financial_competing_propositions(fin):
 assert set(fin.objects(F.policy_review,E.fiscalGovernanceProposition))=={F.claim_cost_effective,F.claim_ineffective}

def test_pet6_unseen_competing_propositions(unseen):
 assert set(unseen.objects(U.collective_review,E.fiscalGovernanceProposition))=={U.claim_support,U.claim_opposition}

def test_pet6_mismatched_oversight_rule(fin):
 g=without(fin,(F.oversight,E.oversightRule,F.budget_rule))
 g.add((F.oversight,E.oversightRule,F.alternative_rule))
 assert not joined(g,F.uk_review_2026)

def test_pet6_mismatched_appraisal_model(fin):
 g=without(fin,(F.appraisal,E.wfEvaluationModel,F.appraisal_model))
 g.add((F.appraisal,E.wfEvaluationModel,F.other_model))
 assert not joined(g,F.uk_review_2026)

def test_pet6_stated_rule_not_legal_authorisation(fin):
 assert (F.policy_review,E.fiscalGovernanceRule,F.budget_rule) in fin
 assert (F.budget_rule,RDF.type,E.LegalRule) not in fin
 assert (F.policy_review,RDF.type,E.LegalApplicabilityRecord) not in fin

def test_pet6_appraisal_is_not_enactment(fin,unseen):
 for g,record,action in ((fin,F.policy_review,F.proposed_investment),(unseen,U.collective_review,U.future_transfer)):
  assert (record,RDF.type,CLS) in g
  assert (action,RDF.type,E.ActivityPlan) in g
  for c in (E.EconomicActivity,E.PaymentActivity,E.MarketTransaction,E.ObservedChoiceRecord,E.RealisedOutcomeRecord):
   assert (record,RDF.type,c) not in g
   assert (action,RDF.type,c) not in g

def test_pet6_no_automatic_adoption(fin,unseen):
 for g in (fin,unseen):
  assert not list(g.subjects(RDF.type,E.ObservedChoiceRecord))
  assert not list(g.subjects(RDF.type,E.PaymentActivity))

def test_pet6_shacl_advisory_only():
 g=graph(REV); shs=set(g.subjects(RDF.type,SH.NodeShape))
 assert len(shs)==3
 assert all((s,SH.severity,SH.Warning) in g for s in shs)
 assert not list(g.triples((None,SH.closed,None)))
 assert not list(g.triples((None,SH.minCount,None)))
 assert not list(g.triples((None,SH.maxCount,None)))

def test_pet6_competency_register(reg):
 assert reg['phase']=='PET6'
 assert len(reg['competency_questions'])>=35
 assert len({q['id'] for q in reg['competency_questions']})==len(reg['competency_questions'])
 for q in reg['competency_questions']:
  assert q['question'] and q['test'] in globals()
  assert q['sources'] and set(q['sources'])<=set(reg['sources'])

def test_pet6_source_scope(reg):
 assert {'NAGEL','GODFREYSMITH','UK_GREENBOOK2026','UK_MAGENTABOOK2026','IMF_FISCAL_CODE','EFFO_PET5','EFFO_WELFARE'}<=set(reg['sources'])
 assert all(x['location'] and x['supports'] for x in reg['sources'].values())

def test_pet6_fixture_roundtrip(fin,unseen):
 for g in (fin,unseen):
  assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)

def test_pet6_optional_pyshacl(fin,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL not installed locally')
 shapes=graph(REV)
 for data in (fin,unseen):
  conforms,_,_=validate(data,shacl_graph=shapes,allow_warnings=True,advanced=True)
  assert conforms

def test_pet6_import_planner_if_available():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Complete repository import planner unavailable in ZIP staging')
 selected=plan(inventory(ROOT),[str(IRI)])
 assert selected[-1]['iri']==str(IRI)
 assert {str(i) for i in graph(ONT).objects(IRI,OWL.imports)}<={v['iri'] for v in selected}
