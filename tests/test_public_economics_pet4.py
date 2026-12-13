"""PET4: open-world expenditure and redistribution composition; no legal or empirical verification implied."""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:pet4:finance:')
U=Namespace('urn:effo:pet4:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/public-economics/expenditure-distribution-assessments')
ONT='ontology/domains/public-economics/expenditure-distribution-assessments.ttl'
REV='constraints/domains/public-economics/expenditure-distribution-review.ttl'
FIN='tests/fixtures/domains/public-economics/pet4_expenditure_social_insurance.ttl'
UN='tests/fixtures/domains/public-economics/pet4_unseen.ttl'
REG='docs/specifications/domains/public-economics-pet4-competencies.json'
PROPS={
'distributionFiscalAccount':'PublicFinanceArrangementSpecification',
'distributionProvisionAccount':'CollectiveProvisionAssessmentSpecification',
'distributionIncidenceAccount':'TaxIncidenceAssessmentSpecification',
'distributionAffectedParty':'Entity',
'distributionSocialRiskAccount':'InformationContent',
'distributionWelfareAccount':'WelfareEvaluationSpecification',
'distributionProposition':'Proposition',
'distributionContext':'Context',
'distributionSource':'SourceVersion',
'distributionModel':'ModelSpecification',
'distributionEvidenceAssessment':'EvidenceAssessment',
}
def read(path):return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def schema():return read(ONT)
@pytest.fixture(scope='module')
def finance():return read(FIN)
@pytest.fixture(scope='module')
def unseen():return read(UN)
@pytest.fixture(scope='module')
def register():return json.loads((ROOT/REG).read_text())
def without(g,*triples):
 x=Graph()
 for t in g:x.add(t)
 for t in triples:x.remove(t)
 return x

def limited_rdfs(schema,data):
 """Positive RDFS domain/range/subclass fragment only; neither full OWL nor negative entailment proof."""
 g=schema+data
 for _ in range(8):
  previous=len(g)
  for p,_,parent in list(g.triples((None,RDFS.subPropertyOf,None))):
   for subject,_,obj in list(g.triples((None,p,None))):g.add((subject,parent,obj))
  for p,_,cls in list(g.triples((None,RDFS.domain,None))):
   for subject in list(g.subjects(p,None)):g.add((subject,RDF.type,cls))
  for p,_,cls in list(g.triples((None,RDFS.range,None))):
   for obj in list(g.objects(None,p)):
    if isinstance(obj,URIRef):g.add((obj,RDF.type,cls))
  for child,_,parent in list(g.triples((None,RDFS.subClassOf,None))):
   for subject in list(g.subjects(RDF.type,child)):g.add((subject,RDF.type,parent))
  if len(g)==previous:break
 return g

# Require actual link chain, shared context, and programme-specific association;
# never infer linkage by co-occurring account holders or familiar vocabulary.
QUERY="""PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?ass ?fiscal ?provision ?incidence ?party WHERE {
 ?ass a e:ExpenditureDistributionAssessmentSpecification ;
      e:distributionFiscalAccount ?fiscal ; e:distributionProvisionAccount ?provision ;
      e:distributionIncidenceAccount ?incidence ; e:distributionAffectedParty ?party ;
      e:distributionContext ?context .
 ?fiscal a e:PublicFinanceArrangementSpecification ; e:publicFinanceContext ?context .
 ?provision a e:CollectiveProvisionAssessmentSpecification ; e:provisionFiscalAccount ?fiscal ; e:provisionContext ?context .
 ?incidence a e:TaxIncidenceAssessmentSpecification ; e:incidenceFiscalAccount ?fiscal ; e:incidenceContext ?context .
}"""
def linked(g,context):return {tuple(x) for x in g.query(QUERY,initBindings={'context':context})}

def test_pet4_identity(schema):
 assert list(schema.subjects(RDF.type,OWL.Ontology))==[IRI]
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema

def test_pet4_imports_pet3(schema):
 assert set(schema.objects(IRI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/public-economics/tax-incidence-assessments')}

def test_pet4_exact_vocabulary(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={E.ExpenditureDistributionAssessmentSpecification}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[p] for p in PROPS}
 assert not set(schema.subjects(RDF.type,OWL.DatatypeProperty))

def test_pet4_subclass_information(schema):
 assert (E.ExpenditureDistributionAssessmentSpecification,RDFS.subClassOf,E.InformationContent) in schema

def test_pet4_property_contracts(schema):
 for p,range_ in PROPS.items():
  assert (E[p],RDFS.domain,E.ExpenditureDistributionAssessmentSpecification) in schema
  assert (E[p],RDFS.range,E[range_]) in schema
  assert list(schema.objects(E[p],RDFS.label))
  assert list(schema.objects(E[p],RDFS.comment))

def test_pet4_no_rigid_taxonomy(schema):
 forbidden={OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.inverseOf,OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,OWL.allValuesFrom,OWL.someValuesFrom}
 assert not any(p in forbidden for _,p,_ in schema)
 assert not list(schema.subjects(RDF.type,OWL.Restriction))

def test_pet4_no_canonical_populated_graph(schema):
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert not any(str(t).startswith('urn:effo:pet4:') for triple in schema for t in triple)

def test_pet4_rdfs_domain_and_range(schema):
 d=Graph();d.add((F.untagged,E.distributionFiscalAccount,F.fiscal_untagged))
 g=limited_rdfs(schema,d)
 assert (F.untagged,RDF.type,E.ExpenditureDistributionAssessmentSpecification) in g
 assert (F.fiscal_untagged,RDF.type,E.PublicFinanceArrangementSpecification) in g

def test_pet4_rdfs_information_superclass(schema,finance):
 assert (F.redistribution_2026,RDF.type,E.InformationContent) in limited_rdfs(schema,finance)

def test_pet4_financial_join(finance):
 assert linked(finance,F.uk_2026)=={
 (F.redistribution_2026,F.programme_2026,F.provision_2026,F.levy_incidence,F.households_low_income),
 (F.redistribution_2026,F.programme_2026,F.provision_2026,F.levy_incidence,F.households_high_income)}

def test_pet4_unseen_join(unseen):
 assert linked(unseen,U.habitat_scenario)=={
 (U.resilience_review,U.oxygen_allocation,U.provision_shelters,U.contribution_assessment,U.colonies),
 (U.resilience_review,U.oxygen_allocation,U.provision_shelters,U.contribution_assessment,U.remote_collective)}

def test_pet4_old_context_isolated(finance):
 assert not linked(finance,F.uk_2022)

def test_pet4_unknown_context_isolated(unseen):
 assert not linked(unseen,U.prior_scenario)

def test_pet4_disconnected_report_not_joined(finance):
 assert F.orphan_report not in {row[0] for row in linked(finance,F.uk_2026)}

def test_pet4_remove_fiscal_link(finance):
 assert not linked(without(finance,(F.redistribution_2026,E.distributionFiscalAccount,F.programme_2026)),F.uk_2026)

def test_pet4_remove_provision_link(finance):
 assert not linked(without(finance,(F.redistribution_2026,E.distributionProvisionAccount,F.provision_2026)),F.uk_2026)

def test_pet4_remove_incidence_link(finance):
 assert not linked(without(finance,(F.redistribution_2026,E.distributionIncidenceAccount,F.levy_incidence)),F.uk_2026)

def test_pet4_remove_affected_parties(finance):
 g=without(finance,(F.redistribution_2026,E.distributionAffectedParty,F.households_low_income),(F.redistribution_2026,E.distributionAffectedParty,F.households_high_income))
 assert not linked(g,F.uk_2026)

def test_pet4_remove_provision_programme_link(finance):
 assert not linked(without(finance,(F.provision_2026,E.provisionFiscalAccount,F.programme_2026)),F.uk_2026)

def test_pet4_remove_incidence_programme_link(finance):
 assert not linked(without(finance,(F.levy_incidence,E.incidenceFiscalAccount,F.programme_2026)),F.uk_2026)

def test_pet4_remove_provision_context(finance):
 assert not linked(without(finance,(F.provision_2026,E.provisionContext,F.uk_2026)),F.uk_2026)

def test_pet4_remove_incidence_context(finance):
 assert not linked(without(finance,(F.levy_incidence,E.incidenceContext,F.uk_2026)),F.uk_2026)

def test_pet4_remove_fiscal_context(finance):
 assert not linked(without(finance,(F.programme_2026,E.publicFinanceContext,F.uk_2026)),F.uk_2026)

def test_pet4_remove_assessment_context(finance):
 assert not linked(without(finance,(F.redistribution_2026,E.distributionContext,F.uk_2026)),F.uk_2026)

def test_pet4_mismatched_programme_rejected(finance):
 g=without(finance,(F.redistribution_2026,E.distributionFiscalAccount,F.programme_2026))
 g.add((F.redistribution_2026,E.distributionFiscalAccount,F.programme_2022))
 assert not linked(g,F.uk_2026)

def test_pet4_unseen_rival_claims(unseen):
 assert set(unseen.objects(U.resilience_review,E.distributionProposition))=={U.claim_reliable,U.claim_fragile}

def test_pet4_financial_rival_claims(finance):
 assert set(finance.objects(F.redistribution_2026,E.distributionProposition))=={F.takeup_high,F.takeup_low}

def test_pet4_source_versions_not_equivalent(finance):
 assert set(finance.objects(F.redistribution_2026,E.distributionSource))=={F.source_analysis_v2}
 assert set(finance.objects(F.older_redistribution,E.distributionSource))=={F.source_analysis_v1}
 assert F.source_analysis_v1!=F.source_analysis_v2

def test_pet4_risk_account_is_not_actual_event(schema,unseen):
 g=limited_rdfs(schema,unseen)
 assert (U.life_support_shortfall_hypothesis,RDF.type,E.InformationContent) in g
 for c in (E.EconomicActivity,E.PaymentActivity,E.MarketTransaction,E.EconomicObligation):
  assert (U.life_support_shortfall_hypothesis,RDF.type,c) not in g

def test_pet4_social_risk_not_benefit_entitlement(schema,finance):
 g=limited_rdfs(schema,finance)
 for c in (E.EconomicObligation,E.PaymentActivity,E.InstitutionalApplicability):
  assert (F.unemployment_risk_report,RDF.type,c) not in g

def test_pet4_proposal_not_payment(finance,unseen):
 for g,proposal in ((finance,F.proposed_payment),(unseen,U.proposed_shelter_provision)):
  assert (proposal,RDF.type,E.ActivityPlan) in g
  for cls in (E.PaymentActivity,E.ResourceTransfer,E.EconomicActivity):
   assert (proposal,RDF.type,cls) not in g

def test_pet4_welfare_not_empirical_certainty(schema,finance):
 g=limited_rdfs(schema,finance)
 assert (F.distributive_evaluation,RDF.type,E.WelfareEvaluationSpecification) in g
 for cls in (E.EconomicActivity,E.EvidenceAssessment,E.PaymentActivity):
  assert (F.distributive_evaluation,RDF.type,cls) not in g

def test_pet4_no_government_status_from_link(schema,finance):
 g=limited_rdfs(schema,finance)
 for party in (F.households_low_income,F.households_high_income):
  for cls in (E.Organisation,E.EconomicAgent,E.InstitutionalApplicability,E.LegalRule):
   assert (party,RDF.type,cls) not in g

def test_pet4_rdf_parse_integrity():
 for path in (ONT,REV,FIN,UN):
  assert len(read(path))>10

def test_pet4_shape_advisory_only():
 shapes=read(REV)
 targets=set(shapes.subjects(RDF.type,SH.NodeShape))
 assert len(targets)==3
 assert all((node,SH.severity,SH.Warning) in shapes for node in targets)
 assert all((node,SH.targetClass,E.ExpenditureDistributionAssessmentSpecification) in shapes for node in targets)
 assert not any(p in {SH.closed,SH.minCount,SH.maxCount} for _,p,_ in shapes)

def test_pet4_competency_register(register):
 assert register['phase']=='PET4'
 qs=register['competency_questions'];assert len(qs)>=32
 assert len({x['id'] for x in qs})==len(qs)
 for q in qs:
  assert q['question'] and q['test'] in globals()
  assert set(q['sources'])<=set(register['sources']) and q['sources']

def test_pet4_official_reference_scope(register):
 assert {'IMF_GFSM2014','OECD_SOCX','HMT_GREENBOOK2026','NAGEL','GODFREYSMITH','EFFO_REUSE'}<=set(register['sources'])
 assert all(v['location'] and v['supports'] for v in register['sources'].values())

def test_pet4_synthetic_roundtrip(finance,unseen):
 for g in (finance,unseen):
  assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)

def test_pet4_optional_pyshacl(finance,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL not installed in local staging')
 sh=read(REV)
 for data in (finance,unseen):
  valid,_,_=validate(data,shacl_graph=sh,advanced=True,allow_warnings=True)
  assert valid

def test_pet4_full_import_planner_if_available():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Full repository import planner unavailable in staging')
 selected=plan(inventory(ROOT),[str(IRI)])
 assert selected[-1]['iri']==str(IRI)
 iriset={x['iri'] for x in selected}
 for module in ('public-finance-arrangements','collective-provision-assessments','tax-incidence-assessments'):
  assert 'https://w3id.org/effo/ontology/domains/public-economics/'+module in iriset
