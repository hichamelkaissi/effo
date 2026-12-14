"""PET3: context-qualified incidence. Synthetic RDF tests are not legal advice or full OWL DL proofs."""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:pet3:finance:')
U=Namespace('urn:effo:pet3:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/public-economics/tax-incidence-assessments')
ONT='ontology/domains/public-economics/tax-incidence-assessments.ttl'
REV='constraints/domains/public-economics/tax-incidence-review.ttl'
FIN='tests/fixtures/domains/public-economics/pet3_tax_incidence.ttl'
UN='tests/fixtures/domains/public-economics/pet3_unseen.ttl'
REG='docs/specifications/domains/public-economics-pet3-competencies.json'
PROPS={
'incidenceFiscalAccount':'PublicFinanceArrangementSpecification',
'incidenceRule':'InstitutionalRule',
'incidenceStatutoryParty':'Entity',
'incidenceEconomicParty':'Entity',
'incidenceBehaviourAccount':'InformationContent',
'incidenceWelfareAccount':'WelfareEvaluationSpecification',
'incidenceProposition':'Proposition',
'incidenceContext':'Context',
'incidenceSource':'SourceVersion',
'incidenceModel':'ModelSpecification',
'incidenceEvidenceAssessment':'EvidenceAssessment',
}

def read(p):return Graph().parse(ROOT/p,format='turtle')
@pytest.fixture(scope='module')
def schema():return read(ONT)
@pytest.fixture(scope='module')
def finance():return read(FIN)
@pytest.fixture(scope='module')
def unseen():return read(UN)
@pytest.fixture(scope='module')
def register():return json.loads((ROOT/REG).read_text(encoding='utf-8'))

def closure(schema,data):
    """Minimal positive RDFS fragment only; not an OWL 2 DL reasoner."""
    g=schema+data
    for _ in range(7):
        previous=len(g)
        for p,_,parent in list(g.triples((None,RDFS.subPropertyOf,None))):
            for s,_,o in list(g.triples((None,p,None))):g.add((s,parent,o))
        for p,_,cls in list(g.triples((None,RDFS.domain,None))):
            for s in list(g.subjects(p,None)):g.add((s,RDF.type,cls))
        for p,_,cls in list(g.triples((None,RDFS.range,None))):
            for o in list(g.objects(None,p)):
                if isinstance(o,URIRef):g.add((o,RDF.type,cls))
        for a,_,b in list(g.triples((None,RDFS.subClassOf,None))):
            for x in list(g.subjects(RDF.type,a)):g.add((x,RDF.type,b))
        if len(g)==previous:break
    return g

# Require a specific, explicit link from an incidence review to an account
# with the same context. Simply co-occurring in the graph is insufficient.
QUERY='''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?ass ?account ?legalParty ?economicParty WHERE {
 ?ass a e:TaxIncidenceAssessmentSpecification ;
   e:incidenceFiscalAccount ?account ;
   e:incidenceStatutoryParty ?legalParty ;
   e:incidenceEconomicParty ?economicParty ;
   e:incidenceContext ?context .
 ?account a e:PublicFinanceArrangementSpecification ;
   e:publicFinanceContext ?context .
}'''
def matches(g,ctx):return {tuple(r) for r in g.query(QUERY,initBindings={'context':ctx})}
def without(g,triple):
    x=Graph()
    for t in g:x.add(t)
    x.remove(triple)
    return x

def test_pet3_identity(schema):
    assert list(schema.subjects(RDF.type,OWL.Ontology))==[IRI]
    assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema

def test_pet3_imports_pet2(schema):
    assert set(schema.objects(IRI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/public-economics/collective-provision-assessments')}

def test_pet3_exact_class_count(schema):
    assert set(schema.subjects(RDF.type,OWL.Class))=={E.TaxIncidenceAssessmentSpecification}

def test_pet3_exact_property_count(schema):
    assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[p] for p in PROPS}
    assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))

def test_pet3_subclass(schema):
    assert (E.TaxIncidenceAssessmentSpecification,RDFS.subClassOf,E.InformationContent) in schema

def test_pet3_property_contracts(schema):
    for p,r in PROPS.items():
        assert (E[p],RDFS.domain,E.TaxIncidenceAssessmentSpecification) in schema
        assert (E[p],RDFS.range,E[r]) in schema
        assert list(schema.objects(E[p],RDFS.comment))
        assert list(schema.objects(E[p],RDFS.label))

def test_pet3_no_rigid_taxonomy(schema):
    forbidden={OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.inverseOf,OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,OWL.allValuesFrom,OWL.someValuesFrom}
    assert not any(p in forbidden for _,p,_ in schema)
    assert not list(schema.subjects(RDF.type,OWL.Restriction))

def test_pet3_no_population_in_tbox(schema):
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
    assert not any(str(s).startswith('urn:effo:pet3:') for s in schema.subjects())

def test_pet3_positive_domain_range_inference(schema):
    d=Graph();d.add((F.untagged,E.incidenceFiscalAccount,F.untagged_account))
    c=closure(schema,d)
    assert (F.untagged,RDF.type,E.TaxIncidenceAssessmentSpecification) in c
    assert (F.untagged_account,RDF.type,E.PublicFinanceArrangementSpecification) in c

def test_pet3_positive_information_content(schema,finance):
    assert (F.tax_incidence_2026,RDF.type,E.InformationContent) in closure(schema,finance)

def test_pet3_financial_join(finance):
    assert matches(finance,F.uk_2026)=={
        (F.tax_incidence_2026,F.consumption_arrangement,F.retailer,F.consumers),
        (F.tax_incidence_2026,F.consumption_arrangement,F.retailer,F.producers)}

def test_pet3_unseen_join(unseen):
    assert matches(unseen,U.habitat_era)=={(U.levy_review,U.shared_reserves,U.resource_collector,U.remote_settlements)}

def test_pet3_old_context_isolation(finance):
    assert not matches(finance,F.uk_2024)

def test_pet3_unknown_context_isolation(unseen):
    assert not matches(unseen,U.alternative_era)

def test_pet3_remove_fiscal_link(finance):
    assert not matches(without(finance,(F.tax_incidence_2026,E.incidenceFiscalAccount,F.consumption_arrangement)),F.uk_2026)

def test_pet3_remove_legal_party(finance):
    assert not matches(without(finance,(F.tax_incidence_2026,E.incidenceStatutoryParty,F.retailer)),F.uk_2026)

def test_pet3_remove_all_economic_parties(finance):
    g=without(finance,(F.tax_incidence_2026,E.incidenceEconomicParty,F.consumers))
    g=without(g,(F.tax_incidence_2026,E.incidenceEconomicParty,F.producers))
    assert not matches(g,F.uk_2026)

def test_pet3_wrong_account_context(finance):
    g=without(finance,(F.tax_incidence_2026,E.incidenceFiscalAccount,F.consumption_arrangement))
    g.add((F.tax_incidence_2026,E.incidenceFiscalAccount,F.obsolete_arrangement))
    assert not matches(g,F.uk_2026)

def test_pet3_remove_account_context(finance):
    assert not matches(without(finance,(F.consumption_arrangement,E.publicFinanceContext,F.uk_2026)),F.uk_2026)

def test_pet3_remove_review_context(finance):
    assert not matches(without(finance,(F.tax_incidence_2026,E.incidenceContext,F.uk_2026)),F.uk_2026)

def test_pet3_separate_statutory_and_economic_parties(finance):
    assert F.retailer not in set(finance.objects(F.tax_incidence_2026,E.incidenceEconomicParty))
    assert F.consumers not in set(finance.objects(F.tax_incidence_2026,E.incidenceStatutoryParty))

def test_pet3_rival_economic_shares(finance):
    assert set(finance.objects(F.tax_incidence_2026,E.incidenceProposition))=={F.consumer_share_high,F.consumer_share_low}

def test_pet3_unseen_rival_response(unseen):
    assert set(unseen.objects(U.levy_review,E.incidenceProposition))=={U.claim_high_cost,U.claim_no_change}

def test_pet3_legal_claim_does_not_establish_liability(schema,finance):
    c=closure(schema,finance)
    for cls in [E.EconomicAgent,E.Organisation,E.InstitutionalApplicability,E.LegalRule,E.EconomicObligation]:
        assert (F.retailer,RDF.type,cls) not in c

def test_pet3_incidence_is_not_payment(schema,finance):
    c=closure(schema,finance)
    for cls in [E.PaymentActivity,E.EconomicTransaction,E.EconomicActivity]:
        assert (F.tax_incidence_2026,RDF.type,cls) not in c
        assert (F.retailer,RDF.type,cls) not in c

def test_pet3_model_not_evidence(schema,finance):
    c=closure(schema,finance)
    assert (F.elasticities_model,RDF.type,E.ModelSpecification) in c
    assert (F.consumer_share_high,RDF.type,E.EvidenceAssessment) not in c

def test_pet3_proposal_not_observed_activity(schema,finance):
    c=closure(schema,finance)
    for cls in (E.PaymentActivity,E.EconomicActivity):
        assert (F.proposed_cash_payment,RDF.type,cls) not in c

def test_pet3_unseen_not_government(schema,unseen):
    c=closure(schema,unseen)
    for cls in (E.Organisation,E.EconomicAgent,E.LegalRule):
        assert (U.resource_collector,RDF.type,cls) not in c

def test_pet3_no_welfare_conclusion(schema,finance):
    c=closure(schema,finance)
    assert (F.welfare_2026,RDF.type,E.WelfareEvaluationSpecification) in c
    assert (F.consumer_share_low,RDF.type,E.WelfareEvaluationSpecification) not in c

def test_pet3_distinct_source_versions(finance):
    assert (F.tax_incidence_2026,E.incidenceSource,F.source_2026) in finance
    assert (F.tax_incidence_old,E.incidenceSource,F.source_2024) in finance

def test_pet3_hypothesis_not_observed_response(schema,finance):
    c=closure(schema,finance)
    assert (F.pass_through_hypothesis,RDF.type,E.InformationContent) in c
    assert (F.pass_through_hypothesis,RDF.type,E.EconomicActivity) not in c

def test_pet3_advisory_review_shapes():
    s=read(REV);targets=set(s.subjects(RDF.type,SH.NodeShape))
    assert len(targets)==3
    assert all((x,SH.severity,SH.Warning) in s for x in targets)
    assert all(list(s.objects(x,SH.sparql)) for x in targets)
    assert not list(s.triples((None,SH.closed,None)))
    assert not list(s.triples((None,SH.minCount,None)))

def test_pet3_fixture_roundtrip(finance,unseen):
    for g in (finance,unseen):
        assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)

def test_pet3_competency_registry(register):
    assert register['phase']=='PET3'
    assert len(register['competency_questions'])>=30
    assert len(set(q['id'] for q in register['competency_questions']))==len(register['competency_questions'])
    for q in register['competency_questions']:
        assert q['test'] in globals() and q['test'].startswith('test_')
        assert q['question'].strip() and all(x in register['sources'] for x in q['sources'])

def test_pet3_source_support(register):
    assert {'OECD2026','IMF_GFSM2014','HMRC_TII','HMT_GREENBOOK2026','NAGEL','GODFREYSMITH','EFFO_REUSE'} <= set(register['sources'])
    assert all(v['location'] and v['supports'] for v in register['sources'].values())

def test_pet3_oecd_imf_classification_not_equivalence(register,schema):
    assert 'social contributions' in register['sources']['IMF_GFSM2014']['supports'].lower()
    assert not list(schema.triples((None,OWL.equivalentClass,None)))

def test_pet3_optional_pyshacl(finance,unseen):
    try:from pyshacl import validate
    except ImportError:pytest.skip('pySHACL not available in isolated local environment')
    for dataset in (finance,unseen):
        conforms,_,_=validate(dataset,shacl_graph=read(REV),advanced=True,allow_warnings=True)
        assert conforms

def test_pet3_optional_full_import_planner():
    try:from scripts.inspect_ontology_modules import inventory,plan
    except ImportError:pytest.skip('Complete repository import planner not available in isolated local environment')
    order=plan(inventory(ROOT),[str(IRI)])
    assert order[-1]['iri']==str(IRI)
    assert 'https://w3id.org/effo/ontology/domains/public-economics/collective-provision-assessments' in {x['iri'] for x in order}
