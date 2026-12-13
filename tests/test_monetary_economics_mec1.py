'''MEC1: bounded monetary ontology, source/claim/model separation and context-sensitive joins.

RDFS tests are not OWL2 DL proof; non-assertion is not OWL non-entailment.
No monetary law, central-bank powers, performed payments or causal truth follows.
'''
from pathlib import Path
import json
import pytest
from rdflib import Graph, URIRef, Namespace
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:mec1:finance:')
U=Namespace('urn:effo:mec1:unseen:')
BASE='monetary-economics'
IRI=URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/monetary-arrangements')
ONT=f'ontology/domains/{BASE}/monetary-arrangements.ttl'
REV=f'constraints/domains/{BASE}/monetary-arrangement-review.ttl'
FIN=f'tests/fixtures/domains/{BASE}/mec1_monetary_systems.ttl'
UN=f'tests/fixtures/domains/{BASE}/mec1_unseen.ttl'
REG=f'docs/specifications/domains/{BASE}-mec1-competencies.json'
PROPS={
'monetarySubject':'Entity','monetaryFunction':'InformationContent',
'monetaryIssuerAccount':'InformationContent','monetaryInstrument':'FinancialInstrument',
'monetaryPaymentAccount':'InformationContent','monetaryMeasurement':'EconomicMeasurementRecord',
'monetaryInstitutionalRule':'InstitutionalRule','monetaryContext':'Context',
'monetarySource':'SourceVersion','monetaryModel':'ModelSpecification',
'monetaryProposition':'Proposition','monetaryEvidenceAssessment':'EvidenceAssessment'}

def read(path): return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def schema(): return read(ONT)
@pytest.fixture(scope='module')
def financial(): return read(FIN)
@pytest.fixture(scope='module')
def unseen(): return read(UN)
@pytest.fixture(scope='module')
def register():return json.loads((ROOT/REG).read_text())

def bounded_rdfs(schema,data):
    g=schema+data
    for _ in range(12):
        previous=len(g)
        for prop,_,cls in list(g.triples((None,RDFS.domain,None))):
            for s in list(g.subjects(prop,None)): g.add((s,RDF.type,cls))
        for prop,_,cls in list(g.triples((None,RDFS.range,None))):
            for o in list(g.objects(None,prop)):
                if isinstance(o,URIRef):g.add((o,RDF.type,cls))
        for sub,_,sup in list(g.triples((None,RDFS.subClassOf,None))):
            for s in list(g.subjects(RDF.type,sub)):g.add((s,RDF.type,sup))
        if len(g)==previous:break
    return g

def matched(g,subject,context):
    query='''PREFIX e: <https://w3id.org/effo/>
    SELECT ?case WHERE { ?case a e:MonetaryArrangementSpecification ;
        e:monetarySubject ?subject ; e:monetaryContext ?context . }'''
    return {r.case for r in g.query(query,initBindings={'subject':subject,'context':context})}

def source_function_claim(g,subject,context):
    query='''PREFIX e: <https://w3id.org/effo/>
    SELECT DISTINCT ?case ?source ?claim ?function WHERE {
      ?case a e:MonetaryArrangementSpecification ;
      e:monetarySubject ?subject ; e:monetaryContext ?context ;
      e:monetaryFunction ?function ; e:monetarySource ?source ;
      e:monetaryProposition ?claim .
      ?source a e:SourceVersion . ?claim a e:Proposition .
      ?function a e:InformationContent . }'''
    return set(g.query(query,initBindings={'subject':subject,'context':context}))

def issuer_model_join(g,subject,context):
    query='''PREFIX e: <https://w3id.org/effo/>
    SELECT DISTINCT ?account ?issuer ?model ?source WHERE {
      ?account a e:MonetaryArrangementSpecification ;
      e:monetarySubject ?subject ; e:monetaryContext ?context ;
      e:monetaryIssuerAccount ?issuer ; e:monetaryModel ?model ;
      e:monetarySource ?source .
      ?issuer a e:InformationContent . ?model a e:ModelSpecification .
      ?source a e:SourceVersion . }'''
    return set(g.query(query,initBindings={'subject':subject,'context':context}))

def test_mec1_identity(schema):
    assert set(schema.subjects(RDF.type,OWL.Ontology))=={IRI}
    assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema

def test_mec1_reuses_core(schema):
    assert set(schema.objects(IRI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/core/measurement')}

def test_mec1_one_class_twelve_links(schema):
    assert set(schema.subjects(RDF.type,OWL.Class))=={E.MonetaryArrangementSpecification}
    assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[n] for n in PROPS}
    assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))

@pytest.mark.parametrize('name,range_name',sorted(PROPS.items()))
def test_mec1_property_contract(schema,name,range_name):
    prop=E[name]
    assert (prop,RDFS.domain,E.MonetaryArrangementSpecification) in schema
    assert (prop,RDFS.range,E[range_name]) in schema
    assert list(schema.objects(prop,RDFS.comment)) and list(schema.objects(prop,RDFS.label))

def test_mec1_information_not_event(schema):
    assert (E.MonetaryArrangementSpecification,RDFS.subClassOf,E.InformationContent) in schema
    assert (E.MonetaryArrangementSpecification,RDFS.subClassOf,E.PaymentActivity) not in schema

def test_mec1_no_universal_ontology_claims(schema):
    prohibited={OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,
      OWL.someValuesFrom,OWL.allValuesFrom,OWL.minCardinality,OWL.maxCardinality,
      OWL.cardinality,OWL.oneOf,OWL.hasValue}
    assert not any(p in prohibited for _,p,_ in schema)
    assert not list(schema.subjects(RDF.type,OWL.Restriction))
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))

def test_mec1_domain_range_inference(schema):
    data=Graph()
    a=URIRef('urn:effo:mec1:proof:untyped')
    src=URIRef('urn:effo:mec1:proof:untyped_source')
    data.add((a,E.monetarySource,src))
    inferred=bounded_rdfs(schema,data)
    assert (a,RDF.type,E.MonetaryArrangementSpecification) in inferred
    assert (src,RDF.type,E.SourceVersion) in inferred
    assert (a,RDF.type,E.InformationContent) in inferred

def test_mec1_deposits_reserves_separate(financial):
    assert matched(financial,F.deposit_system,F.retail_context)=={F.deposit_account}
    assert matched(financial,F.reserves_system,F.wholesale_context)=={F.reserves_account}
    assert matched(financial,F.reserves_system,F.retail_context)==set()

def test_mec1_money_functions_nonexclusive(financial):
    assert set(financial.objects(F.deposit_account,E.monetaryFunction))=={F.exchange_function,F.store_function}
    assert set(financial.objects(F.currency_account,E.monetaryFunction))=={F.exchange_function,F.account_function}

def test_mec1_claims_not_truth(financial):
    assert {F.deposit_creation_claim,F.deposit_creation_counterclaim}==set(financial.objects(F.deposit_account,E.monetaryProposition))
    assert F.deposit_creation_claim!=F.deposit_creation_counterclaim

def test_mec1_issuer_description_not_actual_issuer(schema,financial):
    inferred=bounded_rdfs(schema,financial)
    for c in (E.EconomicAgent,E.Organisation,E.PaymentActivity,E.EconomicActivity,E.LegalRule):
        assert (F.bank_liability_account,RDF.type,c) not in inferred
        assert (F.deposit_account,RDF.type,c) not in inferred
    assert (F.bank_liability_account,RDF.type,E.InformationContent) in inferred

def test_mec1_source_not_fact(schema,financial):
    inferred=bounded_rdfs(schema,financial)
    assert (F.boe_2014_source,RDF.type,E.SourceVersion) in inferred
    assert (F.deposit_creation_claim,RDF.type,E.EvidenceAssessment) not in inferred
    assert (F.deposit_creation_claim,RDF.type,E.PaymentActivity) not in inferred

def test_mec1_measure_not_supply_mechanism(schema,financial):
    inferred=bounded_rdfs(schema,financial)
    assert (F.deposit_stock_measure,RDF.type,E.EconomicMeasurementRecord) in inferred
    assert (F.deposit_stock_measure,RDF.type,E.PaymentActivity) not in inferred

def test_mec1_source_function_query(financial):
    rows=source_function_claim(financial,F.deposit_system,F.retail_context)
    assert len(rows)==4
    assert all(r[0]==F.deposit_account and r[1]==F.boe_2014_source for r in rows)

def test_mec1_context_mismatch_query(financial):
    assert not source_function_claim(financial,F.reserves_system,F.retail_context)

def test_mec1_issuer_model_join(financial):
    assert issuer_model_join(financial,F.deposit_system,F.retail_context)=={
      (F.deposit_account,F.bank_liability_account,F.institutional_money_model,F.boe_2014_source)}

def test_mec1_mutation_disconnected_issuer(financial):
    c=financial+Graph(); c.remove((F.deposit_account,E.monetaryIssuerAccount,F.bank_liability_account))
    assert not issuer_model_join(c,F.deposit_system,F.retail_context)
    c.add((F.reserves_account,E.monetaryIssuerAccount,F.bank_liability_account))
    assert not issuer_model_join(c,F.deposit_system,F.retail_context)

def test_mec1_mutation_disconnected_model(financial):
    c=financial+Graph(); c.remove((F.deposit_account,E.monetaryModel,F.institutional_money_model))
    assert not issuer_model_join(c,F.deposit_system,F.retail_context)

def test_mec1_mutation_disconnected_source(financial):
    c=financial+Graph(); c.remove((F.deposit_account,E.monetarySource,F.boe_2014_source))
    assert not issuer_model_join(c,F.deposit_system,F.retail_context)

def test_mec1_mutation_disconnected_context(financial):
    c=financial+Graph(); c.remove((F.deposit_account,E.monetaryContext,F.retail_context))
    assert not issuer_model_join(c,F.deposit_system,F.retail_context)

def test_mec1_unseen_supports_nonfinancial_resources(schema,unseen):
    g=bounded_rdfs(schema,unseen)
    assert (U.network_account,RDF.type,E.InformationContent) in g
    assert (U.protocol_issuance_hypothesis,RDF.type,E.InformationContent) in g
    assert (U.convertibility_claim,RDF.type,E.Proposition) in g
    assert matched(unseen,U.distributed_reputation_ledger,U.habitat_scenario)=={U.network_account}
    assert matched(unseen,U.distributed_reputation_ledger,U.emergency_scenario)=={U.alternative_account}

def test_mec1_unseen_conflicting_claims(unseen):
    assert set(unseen.objects(U.network_account,E.monetaryProposition))=={U.convertibility_claim,U.illiquidity_claim}

def test_mec1_unseen_not_bank(schema,unseen):
    g=bounded_rdfs(schema,unseen)
    for c in (E.Organisation,E.EconomicAgent,E.LegalRule,E.PaymentActivity,E.FinancialInstrument):
        assert (U.distributed_reputation_ledger,RDF.type,c) not in g
        assert (U.network_account,RDF.type,c) not in g

def test_mec1_unseen_issuer_model_join(unseen):
    assert issuer_model_join(unseen,U.distributed_reputation_ledger,U.habitat_scenario)=={
      (U.network_account,U.protocol_issuance_hypothesis,U.coordination_model,U.fictional_report)}

def test_mec1_shacl_advisory():
    g=read(REV)
    shapes=set(g.subjects(RDF.type,SH.NodeShape))
    assert len(shapes)==4
    assert all((x,SH.severity,SH.Warning) in g for x in shapes)
    for forbidden in (SH.minCount,SH.maxCount,SH.closed,SH['class'],SH.datatype):
        assert not list(g.triples((None,forbidden,None)))

def test_mec1_shape_warnings_incomplete():
    shapes=read(REV)
    case=URIRef('urn:effo:mec1:proof:incomplete')
    data=Graph();data.add((case,RDF.type,E.MonetaryArrangementSpecification))
    # Evaluate individual warning selectors using rdflib (pySHACL optional below).
    for select in shapes.objects(None,SH.select):
        assert len(list(data.query(str(select).replace('$this','?this'),initBindings={'this':case})))==1

def test_mec1_shape_warnings_complete():
    shapes=read(REV)
    case=URIRef('urn:effo:mec1:proof:complete')
    data=Graph();data.add((case,RDF.type,E.MonetaryArrangementSpecification))
    for prop in ('monetarySource','monetaryContext','monetaryFunction','monetaryEvidenceAssessment'):
        data.add((case,E[prop],URIRef('urn:effo:mec1:proof:'+prop)))
    for select in shapes.objects(None,SH.select):
        assert not list(data.query(str(select).replace('$this','?this'),initBindings={'this':case}))

def test_mec1_roundtrip(financial,unseen):
    for g in (financial,unseen):
        assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)

def test_mec1_register(register):
    assert register['phase']=='MEC1'
    assert len(register['competency_questions'])>=25
    ids=[q['id'] for q in register['competency_questions']]
    assert len(ids)==len(set(ids))
    for q in register['competency_questions']:
        assert q['question'] and q['test'] in globals(),q
        assert q['sources'] and set(q['sources'])<=set(register['sources'])
    assert all(s['location'] and s['supports'] for s in register['sources'].values())

def test_mec1_reference_scoping(register):
    assert all(register['sources'][key]['url'].startswith('https://') for key in ('BOE2014','BCBS2024','FCA_SUP15'))
    assert 'knowledge graph' in next(iter(read(ONT).objects(IRI,RDFS.comment))).lower()

def test_mec1_optional_full_repo_import_planner():
    try:from scripts.inspect_ontology_modules import inventory,plan
    except ImportError:pytest.skip('Full-repository import planner not staged')
    modules=inventory(ROOT)
    closure=plan(modules,[str(IRI)])
    assert closure[-1]['iri']==str(IRI)
    assert any(x['iri']=='https://w3id.org/effo/ontology/core/measurement' for x in closure)

def test_mec1_optional_pyshacl(financial,unseen):
    try:from pyshacl import validate
    except ImportError:pytest.skip('pySHACL not installed')
    shapes=read(REV)
    for data in (financial,unseen):
        conforms,_,_=validate(data,shacl_graph=shapes,advanced=True,allow_warnings=True)
        assert conforms
