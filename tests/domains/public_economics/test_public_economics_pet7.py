"""PET7 acceptance: compose PET1–PET6, test joins, mutations and epistemic boundaries."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, URIRef, Namespace
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:pet7:fiscal:')
U=Namespace('urn:effo:pet7:unseen:')
BASE='https://w3id.org/effo/ontology/domains/public-economics/'
NAMES=['public-finance-arrangements', 'collective-provision-assessments', 'tax-incidence-assessments', 'expenditure-distribution-assessments', 'fiscal-positions-and-scenarios', 'fiscal-governance-policy-evaluation']
IRI=URIRef(BASE+'public-economics-integration-profile')
ONT='ontology/domains/public-economics/public-economics-integration-profile.ttl'
REV='constraints/domains/public-economics/pet7-integration-review.ttl'
FIN='tests/fixtures/domains/public-economics/pet7_fiscal_integration.ttl'
UN='tests/fixtures/domains/public-economics/pet7_unseen_integration.ttl'
REG='docs/specifications/domains/public-economics-pet7-competencies.json'
QUERY='PREFIX e: <https://w3id.org/effo/>\nSELECT DISTINCT ?fiscal ?provision ?incidence ?distribution ?position ?governance ?appraisal WHERE {\n ?fiscal a e:PublicFinanceArrangementSpecification ; e:publicFinanceContext ?where .\n ?provision a e:CollectiveProvisionAssessmentSpecification ; e:provisionFiscalAccount ?fiscal ; e:provisionContext ?where ; e:provisionWelfareAccount ?appraisal .\n ?incidence a e:TaxIncidenceAssessmentSpecification ; e:incidenceFiscalAccount ?fiscal ; e:incidenceContext ?where ; e:incidenceWelfareAccount ?appraisal .\n ?distribution a e:ExpenditureDistributionAssessmentSpecification ; e:distributionFiscalAccount ?fiscal ; e:distributionProvisionAccount ?provision ; e:distributionIncidenceAccount ?incidence ; e:distributionWelfareAccount ?appraisal ; e:distributionContext ?where .\n ?position a e:FiscalPositionAssessmentSpecification ; e:fiscalPositionFiscalAccount ?fiscal ; e:fiscalPositionExpenditureAccount ?distribution ; e:fiscalPositionContext ?where .\n ?governance a e:FiscalGovernanceEvaluationSpecification ; e:fiscalGovernanceFiscalAccount ?fiscal ; e:fiscalGovernancePositionAccount ?position ; e:fiscalGovernanceOversightAccount ?oversight ; e:fiscalGovernanceDecision ?choice ; e:fiscalGovernanceAlternative ?alternative ; e:fiscalGovernanceWelfareAccount ?appraisal ; e:fiscalGovernanceRule ?rule ; e:fiscalGovernanceContext ?where ; e:fiscalGovernanceModel ?model .\n ?oversight a e:InstitutionalOversightSpecification ; e:oversightRule ?rule ; e:oversightDecision ?choice ; e:oversightContext ?where .\n ?choice a e:DecisionSituation ; e:decisionScope ?where .\n ?alternative e:socialAlternativeSpecificationModel ?model .\n ?appraisal a e:WelfareEvaluationSpecification ; e:welfareEvaluationSpecificationAlternative ?alternative ; e:welfareEvaluationSpecificationModel ?model .\n}'
MUTATIONS=[('plan', 'publicFinanceContext', 'uk_2026'), ('provision', 'provisionFiscalAccount', 'plan'), ('provision', 'provisionContext', 'uk_2026'), ('provision', 'provisionWelfareAccount', 'appraisal'), ('incidence', 'incidenceFiscalAccount', 'plan'), ('incidence', 'incidenceContext', 'uk_2026'), ('incidence', 'incidenceWelfareAccount', 'appraisal'), ('distribution', 'distributionFiscalAccount', 'plan'), ('distribution', 'distributionProvisionAccount', 'provision'), ('distribution', 'distributionIncidenceAccount', 'incidence'), ('distribution', 'distributionWelfareAccount', 'appraisal'), ('distribution', 'distributionContext', 'uk_2026'), ('position', 'fiscalPositionFiscalAccount', 'plan'), ('position', 'fiscalPositionExpenditureAccount', 'distribution'), ('position', 'fiscalPositionContext', 'uk_2026'), ('governance', 'fiscalGovernanceFiscalAccount', 'plan'), ('governance', 'fiscalGovernancePositionAccount', 'position'), ('governance', 'fiscalGovernanceOversightAccount', 'oversight'), ('governance', 'fiscalGovernanceDecision', 'decision'), ('governance', 'fiscalGovernanceAlternative', 'alternative'), ('governance', 'fiscalGovernanceWelfareAccount', 'appraisal'), ('governance', 'fiscalGovernanceRule', 'rule'), ('governance', 'fiscalGovernanceContext', 'uk_2026'), ('governance', 'fiscalGovernanceModel', 'model'), ('oversight', 'oversightRule', 'rule'), ('oversight', 'oversightDecision', 'decision'), ('oversight', 'oversightContext', 'uk_2026'), ('decision', 'decisionScope', 'uk_2026'), ('alternative', 'socialAlternativeSpecificationModel', 'model'), ('appraisal', 'welfareEvaluationSpecificationAlternative', 'alternative'), ('appraisal', 'welfareEvaluationSpecificationModel', 'model')]

def graph(path): return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def profile(): return graph(ONT)
@pytest.fixture(scope='module')
def financial(): return graph(FIN)
@pytest.fixture(scope='module')
def unseen(): return graph(UN)
@pytest.fixture(scope='module')
def register(): return json.loads((ROOT/REG).read_text(encoding='utf-8'))

def joined(g,ctx):
 return {tuple(r) for r in g.query(QUERY,initBindings={'where':ctx})}

def copied_without(g,triples):
 h=Graph()
 for triple in g: h.add(triple)
 for triple in triples:h.remove(triple)
 return h

def rdfs_closure(schema,data):
 out=schema+data
 for _ in range(10):
  before=len(out)
  for prop,_,parent in list(out.triples((None,RDFS.subPropertyOf,None))):
   for s,_,o in list(out.triples((None,prop,None))):out.add((s,parent,o))
  for prop,_,cls in list(out.triples((None,RDFS.domain,None))):
   for s in list(out.subjects(prop,None)):out.add((s,RDF.type,cls))
  for prop,_,cls in list(out.triples((None,RDFS.range,None))):
   for o in list(out.objects(None,prop)):
    if isinstance(o,URIRef):out.add((o,RDF.type,cls))
  for sub,_,sup in list(out.triples((None,RDFS.subClassOf,None))):
   for s in list(out.subjects(RDF.type,sub)):out.add((s,RDF.type,sup))
  if len(out)==before:break
 return out

def test_pet7_identity(profile):
 assert set(profile.subjects(RDF.type,OWL.Ontology))=={IRI}
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in profile

def test_pet7_exact_imports(profile):
 assert set(profile.objects(IRI,OWL.imports))=={URIRef(BASE+n) for n in NAMES}

def test_pet7_no_vocabulary_or_canonical_kg(profile):
 for term in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual,OWL.Restriction):
  assert not list(profile.subjects(RDF.type,term))
 assert all(not str(x).startswith('urn:effo:pet7:') for triple in profile for x in triple)

@pytest.mark.parametrize('prop',[OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.someValuesFrom,OWL.allValuesFrom])
def test_pet7_no_universal_axioms(profile,prop):
 assert not list(profile.triples((None,prop,None)))

def test_pet7_positive_six_phase_financial(financial):
 assert joined(financial,F.uk_2026)=={(F.plan,F.provision,F.incidence,F.distribution,F.position,F.governance,F.appraisal)}

def test_pet7_positive_unseen_domain(unseen):
 assert joined(unseen,U.habitat_reuse_v3)=={(U.plan,U.provision,U.incidence,U.distribution,U.position,U.governance,U.appraisal)}

def test_pet7_old_context_isolated(financial,unseen):
 assert not joined(financial,F.uk_2024)
 assert not joined(unseen,U.habitat_old_v2)

def test_pet7_orphan_not_accepted(financial):
 assert (F.orphan_governance,RDF.type,E.FiscalGovernanceEvaluationSpecification) in financial
 assert all(r[5]!=F.orphan_governance for r in joined(financial,F.uk_2026))

@pytest.mark.parametrize('subject,prop,obj',MUTATIONS)
def test_pet7_mutation_breaks_join(financial,subject,prop,obj):
 assert not joined(copied_without(financial,[(F[subject],E[prop],F[obj])]),F.uk_2026)

@pytest.mark.parametrize('subject,prop,obj',MUTATIONS)
def test_pet7_wrong_target_breaks_join(financial,subject,prop,obj):
 h=copied_without(financial,[(F[subject],E[prop],F[obj])])
 h.add((F[subject],E[prop],F['irrelevant_'+obj]))
 assert not joined(h,F.uk_2026)

def test_pet7_no_inference_of_empirical_truth(financial,unseen):
 for g,ns in ((financial,F),(unseen,U)):
  assert (ns.planned_payment,RDF.type,E.ActivityPlan) in g
  for c in (E.PaymentActivity,E.MarketTransaction,E.EconomicActivity,E.RealisedOutcomeRecord):
   assert (ns.planned_payment,RDF.type,c) not in g
  assert (ns.governance,RDF.type,E.LegalApplicabilityRecord) not in g
  assert (ns.governance,RDF.type,E.ObservedChoiceRecord) not in g

def test_pet7_competing_model_claims(financial,unseen):
 for g,ns in ((financial,F),(unseen,U)):
  assert set(g.objects(ns.incidence,E.incidenceProposition))=={ns.claim_incidence_a,ns.claim_incidence_b}
  assert set(g.objects(ns.position,E.fiscalPositionProposition))=={ns.claim_debt_a,ns.claim_debt_b}
  assert set(g.objects(ns.governance,E.fiscalGovernanceProposition))=={ns.claim_policy_a,ns.claim_policy_b}

def test_pet7_independent_sources(financial):
 assert {F.source_fiscal,F.source_forecast,F.source_governance}==set(financial.subjects(RDF.type,E.SourceVersion))
 assert F.source_fiscal!=F.source_governance

def test_pet7_honest_source_vs_evidence(financial):
 assert (F.governance,E.fiscalGovernanceSource,F.source_governance) in financial
 assert (F.governance,E.fiscalGovernanceEvidenceAssessment,F.evidence) in financial
 assert (F.source_governance,RDF.type,E.EvidenceAssessment) not in financial

def test_pet7_rdfs_derivation_no_activity_entailment():
 schema=Graph()
 for n in NAMES:
  module=ROOT/f'ontology/domains/public-economics/{n}.ttl'
  schema.parse(module,format='turtle')
 subject=URIRef('urn:effo:pet7:proof:review'); target=URIRef('urn:effo:pet7:proof:fiscal')
 data=Graph();data.add((subject,E.fiscalGovernanceFiscalAccount,target))
 out=rdfs_closure(schema,data)
 assert (subject,RDF.type,E.FiscalGovernanceEvaluationSpecification) in out
 assert (subject,RDF.type,E.InformationContent) in out
 assert (target,RDF.type,E.PublicFinanceArrangementSpecification) in out
 for class_ in (E.PaymentActivity,E.EconomicAgent,E.LegalRule,E.ObservedChoiceRecord):
  assert (subject,RDF.type,class_) not in out

def test_pet7_all_module_iris(profile):
 for n in NAMES:
  g=graph(f'ontology/domains/public-economics/{n}.ttl')
  assert (URIRef(BASE+n),RDF.type,OWL.Ontology) in g

def test_pet7_shacl_warning_only():
 g=graph(REV);shapes=set(g.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==4
 assert all((s,SH.severity,SH.Warning) in g for s in shapes)
 assert not list(g.triples((None,SH.closed,None)))
 assert not list(g.triples((None,SH.minCount,None)))
 assert not list(g.triples((None,SH.maxCount,None)))

def test_pet7_competencies(register):
 assert register['phase']=='PET7'
 assert len(register['competency_questions'])>=30
 qs=register['competency_questions']
 assert len({x['id'] for x in qs})==len(qs)
 for row in qs:
  assert row['question'] and row['test'] in globals()
  assert row['sources'] and set(row['sources'])<=set(register['sources'])

def test_pet7_source_versions(register):
 assert {'NAGEL','GODFREYSMITH','OECD2026','GREENBOOK2026','IMFGFSM2014','BCP2024','FCA_SUP15'}<=set(register['sources'])
 assert all(v['location'] and v['supports'] for v in register['sources'].values())

def test_pet7_optional_pyshacl(financial,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL not installed in isolated staging')
 sh=graph(REV)
 for g in (financial,unseen):
  conforms,_,_=validate(g,shacl_graph=sh,advanced=True,allow_warnings=True)
  assert conforms

def test_pet7_import_closure_if_available():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Full-repository import planner not present in isolated staging')
 nodes=plan(inventory(ROOT),[str(IRI)])
 assert nodes[-1]['iri']==str(IRI)
 assert {BASE+n for n in NAMES}<={n['iri'] for n in nodes}
