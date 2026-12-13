"""PET2 cross-domain public provision and spillovers: bounded, evidence-qualified competencies.

These are positive and non-entailment checks on selected RDF graphs. Absence in
an open-world graph is not logical negation, and this suite is not a legal or
empirical determination or a substitute for independent OWL 2 DL validation.
"""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:pet2:finance:')
U=Namespace('urn:effo:pet2:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/public-economics/collective-provision-assessments')
ONT='ontology/domains/public-economics/collective-provision-assessments.ttl'
REV='constraints/domains/public-economics/collective-provision-review.ttl'
FIN='tests/fixtures/domains/public-economics/pet2_public_goods.ttl'
UN='tests/fixtures/domains/public-economics/pet2_unseen.ttl'
REG='docs/specifications/domains/public-economics-pet2-competencies.json'
NAMES={
'provisionSubject': E.Entity,
'provisionAffectedParty': E.Entity,
'provisionFiscalAccount': E.PublicFinanceArrangementSpecification,
'provisionAlternative': E.SocialAlternativeSpecification,
'provisionWelfareAccount': E.WelfareEvaluationSpecification,
'provisionClaim': E.Proposition,
'provisionContext': E.Context,
'provisionSource': E.SourceVersion,
'provisionModel': E.ModelSpecification,
'provisionEvidenceAssessment': E.EvidenceAssessment,
}

def read(path):return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def schema():return read(ONT)
@pytest.fixture(scope='module')
def financial():return read(FIN)
@pytest.fixture(scope='module')
def unseen():return read(UN)
@pytest.fixture(scope='module')
def register():return json.loads((ROOT/REG).read_text(encoding='utf-8'))

def closure(schema,records):
    """Positive, shallow entailment over a local graph; not an OWL DL reasoner."""
    g=schema+records
    for _ in range(8):
        before=len(g)
        for p,_,superprop in list(g.triples((None,RDFS.subPropertyOf,None))):
            for s,_,o in list(g.triples((None,p,None))):g.add((s,superprop,o))
        for p,_,cls in list(g.triples((None,RDFS.domain,None))):
            for s in list(g.subjects(p,None)):g.add((s,RDF.type,cls))
        for p,_,cls in list(g.triples((None,RDFS.range,None))):
            for o in list(g.objects(None,p)):
                if isinstance(o,URIRef):g.add((o,RDF.type,cls))
        for sub,_,sup in list(g.triples((None,RDFS.subClassOf,None))):
            for s in list(g.subjects(RDF.type,sub)):g.add((s,RDF.type,sup))
        if len(g)==before:break
    return g

# A cross-domain query MUST require real links. Mere co-occurrence of a
# financial account and a welfare record in one context is insufficient.
QUERY="""PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?assessment ?finance ?welfare ?option WHERE {
  ?assessment a e:CollectiveProvisionAssessmentSpecification ;
    e:provisionSubject ?subject ;
    e:provisionContext ?context ;
    e:provisionFiscalAccount ?finance ;
    e:provisionWelfareAccount ?welfare ;
    e:provisionAlternative ?option .
  ?finance a e:PublicFinanceArrangementSpecification ;
    e:publicFinanceContext ?context .
  ?welfare a e:WelfareEvaluationSpecification .
  ?option a e:SocialAlternativeSpecification .
}"""
def matches(graph, subject, context):
    return {tuple(r) for r in graph.query(QUERY,initBindings={'subject':subject,'context':context})}

def test_pet2_identity(schema):
    assert list(schema.subjects(RDF.type,OWL.Ontology))==[IRI]
    assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema

def test_pet2_imports(schema):
    assert set(schema.objects(IRI,OWL.imports))=={
        URIRef('https://w3id.org/effo/ontology/domains/public-economics/public-finance-arrangements'),
        URIRef('https://w3id.org/effo/ontology/domains/microeconomics-welfare-social-choice')}

def test_pet2_vocabulary(schema):
    assert set(schema.subjects(RDF.type,OWL.Class))=={E.CollectiveProvisionAssessmentSpecification}
    assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[n] for n in NAMES}
    assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))

def test_pet2_contracts(schema):
    for prop,target in NAMES.items():
        assert (E[prop],RDFS.domain,E.CollectiveProvisionAssessmentSpecification) in schema
        assert (E[prop],RDFS.range,target) in schema
        assert list(schema.objects(E[prop],RDFS.comment))
        assert list(schema.objects(E[prop],RDFS.label))

def test_pet2_no_rigid_axioms(schema):
    prohibited={OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.inverseOf,
                OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,OWL.allValuesFrom,OWL.someValuesFrom}
    assert not any(p in prohibited for _,p,_ in schema)
    assert not list(schema.subjects(RDF.type,OWL.Restriction))

def test_pet2_no_individuals(schema):
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
    assert not any(str(s).startswith('urn:effo:pet2:') for s in schema.subjects())

def test_pet2_positive_inference(schema):
    g=Graph()
    g.add((F.untyped,E.provisionWelfareAccount,F.untyped_welfare))
    out=closure(schema,g)
    assert (F.untyped,RDF.type,E.CollectiveProvisionAssessmentSpecification) in out
    assert (F.untyped_welfare,RDF.type,E.WelfareEvaluationSpecification) in out

def test_pet2_welfare_subclass(schema,financial):
    out=closure(schema,financial)
    assert (F.flood_appraisal,RDF.type,E.InformationContent) in out

def test_pet2_financial_join(financial):
    assert matches(financial,F.flood_barrier,F.uk_2026_flood)=={
        (F.flood_appraisal,F.flood_funding_plan,F.welfare_review,F.option_barrier),
        (F.flood_appraisal,F.flood_funding_plan,F.welfare_review,F.option_no_build)}

def test_pet2_unseen_join(unseen):
    assert matches(unseen,U.meteor_shield,U.scarce_energy_scenario)=={
        (U.shared_shield_review,U.mutual_pool_plan,U.mutual_welfare_account,U.shared_shield_option),
        (U.shared_shield_review,U.mutual_pool_plan,U.mutual_welfare_account,U.private_shield_option)}

def test_pet2_remove_fiscal_link(financial):
    m=financial-GRAPH_REMOVE(financial, (F.flood_appraisal,E.provisionFiscalAccount,F.flood_funding_plan))
    assert not matches(m,F.flood_barrier,F.uk_2026_flood)

def GRAPH_REMOVE(graph,triple):
    g=Graph()
    g.add(triple)
    return g

def test_pet2_remove_welfare_link(financial):
    m=financial-GRAPH_REMOVE(financial,(F.flood_appraisal,E.provisionWelfareAccount,F.welfare_review))
    assert not matches(m,F.flood_barrier,F.uk_2026_flood)

def test_pet2_wrong_context(financial):
    assert not matches(financial,F.flood_barrier,F.uk_2020_flood)
    assert not matches(financial,F.tutoring_service,F.uk_2026_flood)

def test_pet2_wrong_fiscal_account(financial):
    g=Graph()
    for triple in financial:g.add(triple)
    g.remove((F.flood_appraisal,E.provisionFiscalAccount,F.flood_funding_plan))
    g.add((F.flood_appraisal,E.provisionFiscalAccount,F.unrelated_plan))
    g.add((F.unrelated_plan,RDF.type,E.PublicFinanceArrangementSpecification))
    g.add((F.unrelated_plan,E.publicFinanceContext,F.uk_2024_flood))
    assert not matches(g,F.flood_barrier,F.uk_2026_flood)

def test_pet2_wrong_alternative(financial):
    g=financial-GRAPH_REMOVE(financial,(F.flood_appraisal,E.provisionAlternative,F.option_barrier))
    g=g-GRAPH_REMOVE(g,(F.flood_appraisal,E.provisionAlternative,F.option_no_build))
    assert not matches(g,F.flood_barrier,F.uk_2026_flood)

def test_pet2_different_sources(financial):
    assert (F.flood_appraisal,E.provisionSource,F.appraisal_draft_2026) in financial
    assert (F.historical_flood_appraisal,E.provisionSource,F.appraisal_2020) in financial
    assert F.appraisal_2020!=F.appraisal_draft_2026

def test_pet2_third_party(financial):
    assert (F.private_education_appraisal,E.provisionAffectedParty,F.neighbouring_learners) in financial
    assert (F.private_education_appraisal,E.provisionSubject,F.tutoring_service) in financial
    assert F.neighbouring_learners!=F.tutoring_service

def test_pet2_nonrival_claim_not_fact(schema,financial):
    g=closure(schema,financial)
    assert (F.claim_nonexcludability,RDF.type,E.Proposition) in g
    for cls in (E.PublicGood,E.EconomicResource,E.EconomicActivity):
        assert (F.flood_barrier,RDF.type,cls) not in g

def test_pet2_contradictory_claims(financial):
    assert set(financial.objects(F.private_education_appraisal,E.provisionClaim))=={
        F.claim_positive_externality,F.claim_no_spillover}

def test_pet2_no_policy_adoption(schema,financial):
    g=closure(schema,financial)
    assert (F.option_barrier,RDF.type,E.SocialAlternativeSpecification) in g
    for cls in (E.EconomicActivity,E.PaymentActivity,E.ProductionActivity):
        assert (F.option_barrier,RDF.type,cls) not in g

def test_pet2_no_observed_impact(schema,financial):
    g=closure(schema,financial)
    assert (F.claim_expected_spillover,RDF.type,E.Proposition) in g
    assert (F.claim_expected_spillover,RDF.type,E.EconomicActivity) not in g

def test_pet2_no_automatic_pareto(schema,financial):
    g=closure(schema,financial)
    assert (F.welfare_review,RDF.type,E.WelfareEvaluationSpecification) in g
    assert (F.welfare_review,RDF.type,E.EconomicActivity) not in g
    assert not list(g.triples((F.option_barrier,E.isParetoEfficient,None)))

def test_pet2_source_not_truth(schema,financial):
    g=closure(schema,financial)
    assert (F.appraisal_draft_2026,RDF.type,E.SourceVersion) in g
    assert (F.claim_expected_spillover,RDF.type,E.EvidenceAssessment) not in g

def test_pet2_non_state_collective(schema,unseen):
    g=closure(schema,unseen)
    for cls in (E.Government,E.Organisation,E.Bank,E.EconomicAgent):
        assert (U.habitat_ring,RDF.type,cls) not in g

def test_pet2_unseen_context(unseen):
    assert not matches(unseen,U.meteor_shield,U.abundant_energy_scenario)
    assert (U.alternative_shield_review,E.provisionContext,U.abundant_energy_scenario) in unseen
    assert (U.shared_shield_review,E.provisionContext,U.scarce_energy_scenario) in unseen

def test_pet2_roundtrip(financial,unseen):
    for g in (financial,unseen):
        h=Graph().parse(data=g.serialize(format='turtle'),format='turtle')
        assert len(h)==len(g)

def test_pet2_shapes_advisory():
    sh=read(REV)
    shapes=set(sh.subjects(RDF.type,SH.NodeShape))
    assert len(shapes)==3
    assert all((s,SH.severity,SH.Warning) in sh for s in shapes)
    assert not list(sh.triples((None,SH.minCount,None)))
    assert not list(sh.triples((None,SH.closed,None)))
    assert not list(sh.triples((None,SH.maxCount,None)))

def test_pet2_shapes_scope():
    sh=read(REV)
    assert set(sh.objects(None,SH.targetClass))=={E.CollectiveProvisionAssessmentSpecification}

def test_pet2_official_source_scope(register,schema):
    assert register['sources']['UK_GREEN_BOOK_2026']['url'].startswith('https://www.gov.uk/')
    assert '2014' in register['sources']['IMF_GFSM2014']['work']
    assert not any('green book' in str(p).lower() for p,_,_ in schema.triples((None,RDF.type,OWL.Class)))

def test_pet2_register(register):
    qs=register['competency_questions']
    assert register['phase']=='PET2'
    assert len(qs)==32
    assert len({q['id'] for q in qs})==len(qs)
    for q in qs:
        assert q['question'] and q['test'] in globals()
        assert q['sources'] and set(q['sources'])<=set(register['sources'])

def test_pet2_optional_pyshacl(financial,unseen):
    try:from pyshacl import validate
    except ImportError:pytest.skip('pySHACL not installed in isolated staging')
    for g in (financial,unseen):
        conforms,_,_=validate(g,shacl_graph=read(REV),advanced=True,allow_warnings=True)
        assert conforms

def test_pet2_full_planner_if_available():
    try:from scripts.inspect_ontology_modules import inventory,plan
    except ImportError:pytest.skip('Full repository import planner unavailable in package staging')
    items=plan(inventory(ROOT),[str(IRI)])
    assert items[-1]['iri']==str(IRI)
    deps={i['iri'] for i in items}
    assert 'https://w3id.org/effo/ontology/domains/public-economics/public-finance-arrangements' in deps
    assert 'https://w3id.org/effo/ontology/domains/microeconomics-welfare-social-choice' in deps
