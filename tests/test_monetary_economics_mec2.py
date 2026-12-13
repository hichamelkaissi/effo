"""MEC2: source-scoped monetary creation and balance-sheet representation.

Do not mistake raw RDF absent triples, advisory SHACL or SPARQL joins
for proof of legal applicability, accounting identity or OWL non-entailment.
"""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:mec2:financial:')
U = Namespace('urn:effo:mec2:unseen:')
BASE = 'monetary-economics'
IRI = URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/monetary-creation-accounts')
ONT = f'ontology/domains/{BASE}/monetary-creation-accounts.ttl'
REV = f'constraints/domains/{BASE}/monetary-creation-review.ttl'
FIN = f'tests/fixtures/domains/{BASE}/mec2_money_creation.ttl'
UN = f'tests/fixtures/domains/{BASE}/mec2_unseen.ttl'
REG = f'docs/specifications/domains/{BASE}-mec2-competencies.json'
PROPS = {
 'moneyAccountArrangement':'MonetaryArrangementSpecification',
 'moneyAccountIssuanceDescription':'InformationContent',
 'moneyAccountAssetPosition':'FinancialPosition',
 'moneyAccountLiabilityPosition':'FinancialPosition',
 'moneyAccountStock':'StockMeasurement',
 'moneyAccountFlow':'FlowMeasurement',
 'moneyAccountAggregation':'AggregationRecord',
 'moneyAccountAggregateDefinition':'InformationContent',
 'moneyAccountAccountingFramework':'AccountingFramework',
 'moneyAccountContext':'Context',
 'moneyAccountSource':'SourceVersion',
 'moneyAccountModel':'ModelSpecification',
 'moneyAccountProposition':'Proposition',
 'moneyAccountEvidenceAssessment':'EvidenceAssessment'
}


def read(path): return Graph().parse(ROOT / path, format='turtle')

@pytest.fixture(scope='module')
def schema(): return read(ONT)
@pytest.fixture(scope='module')
def finance(): return read(FIN)
@pytest.fixture(scope='module')
def unseen(): return read(UN)
@pytest.fixture(scope='module')
def registry(): return json.loads((ROOT / REG).read_text())


def bounded_rdfs(schema, records):
    result = schema + records
    for _ in range(12):
        old = len(result)
        for prop, _, domain in list(result.triples((None, RDFS.domain, None))):
            for subj in list(result.subjects(prop, None)): result.add((subj, RDF.type, domain))
        for prop, _, range_ in list(result.triples((None, RDFS.range, None))):
            for obj in list(result.objects(None, prop)):
                if isinstance(obj, URIRef): result.add((obj, RDF.type, range_))
        for sub, _, parent in list(result.triples((None, RDFS.subClassOf, None))):
            for subj in list(result.subjects(RDF.type, sub)): result.add((subj, RDF.type, parent))
        if len(result) == old: break
    return result


def accounting_join(g, arrangement, context, definition):
    """A genuine linked record, not a subject/context coincidental join."""
    q = '''PREFIX e: <https://w3id.org/effo/>
    SELECT DISTINCT ?account ?asset ?liability ?stock ?flow ?source WHERE {
      ?account a e:MonetaryCreationAccountingSpecification ;
        e:moneyAccountArrangement ?arr ;
        e:moneyAccountAssetPosition ?asset ;
        e:moneyAccountLiabilityPosition ?liability ;
        e:moneyAccountStock ?stock ;
        e:moneyAccountFlow ?flow ;
        e:moneyAccountAggregateDefinition ?def ;
        e:moneyAccountContext ?ctx ;
        e:moneyAccountSource ?source .
      ?asset a e:FinancialAssetPosition .
      ?liability a e:FinancialLiabilityPosition .
      ?stock a e:StockMeasurement .
      ?flow a e:FlowMeasurement .
    }'''
    return set(g.query(q, initBindings={'arr':arrangement, 'ctx':context, 'def':definition, 'source':F.boe_2014_source}))


def definition_join(g, account):
    q = '''PREFIX e: <https://w3id.org/effo/>
    SELECT DISTINCT ?definition ?framework ?source ?context WHERE {
      ?account e:moneyAccountAggregateDefinition ?definition ;
        e:moneyAccountAccountingFramework ?framework ;
        e:moneyAccountSource ?source ;
        e:moneyAccountContext ?context .
    }'''
    return set(g.query(q, initBindings={'account':account}))


def empty_warning_nodes():
    """Single intentionally partial example; warnings are optional review metadata."""
    g = Graph()
    g.add((URIRef('urn:mec2:test:partial'), RDF.type, E.MonetaryCreationAccountingSpecification))
    return g


def test_mec2_identity(schema):
    assert set(schema.subjects(RDF.type, OWL.Ontology)) == {IRI}
    assert (IRI, OWL.versionIRI, URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema


def test_mec2_imports_mec1_and_measurement(schema):
    assert set(schema.objects(IRI, OWL.imports)) == {
        URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/monetary-arrangements'),
        URIRef('https://w3id.org/effo/ontology/core/measurement')}


def test_mec2_one_class_and_fourteen_properties(schema):
    assert set(schema.subjects(RDF.type, OWL.Class)) == {E.MonetaryCreationAccountingSpecification}
    assert set(schema.subjects(RDF.type, OWL.ObjectProperty)) == {E[x] for x in PROPS}
    assert not list(schema.subjects(RDF.type, OWL.DatatypeProperty))


@pytest.mark.parametrize('p,range_',sorted(PROPS.items()))
def test_mec2_contract(schema,p,range_):
    assert (E[p],RDFS.domain,E.MonetaryCreationAccountingSpecification) in schema
    assert (E[p],RDFS.range,E[range_]) in schema
    assert list(schema.objects(E[p],RDFS.comment))


def test_mec2_open_world(schema):
    forbidden = {OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,
                 OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,
                 OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.oneOf}
    assert not any(p in forbidden for _,p,_ in schema)
    assert not list(schema.subjects(RDF.type,OWL.Restriction))
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))


def test_mec2_ontological_not_kg(schema):
    assert not any(str(s).startswith('urn:effo:mec2') for s in schema.subjects())
    assert not list(schema.subjects(RDF.type,OWL.FunctionalProperty))


def test_mec2_positive_inference(schema):
    g=Graph()
    a=URIRef('urn:mec2:untyped:account'); b=URIRef('urn:mec2:untyped:source')
    g.add((a,E.moneyAccountSource,b))
    closed=bounded_rdfs(schema,g)
    assert (a,RDF.type,E.MonetaryCreationAccountingSpecification) in closed
    assert (b,RDF.type,E.SourceVersion) in closed
    assert (a,RDF.type,E.InformationContent) in closed


def test_mec2_untyped_position_inferred(schema):
    g=Graph(); a=URIRef('urn:mec2:untyped:a'); b=URIRef('urn:mec2:untyped:p')
    g.add((a,E.moneyAccountAssetPosition,b))
    assert (b,RDF.type,E.FinancialPosition) in bounded_rdfs(schema,g)


def test_mec2_financial_compositional_join(finance):
    rows=accounting_join(finance,F.uk_arrangement,F.uk_2014_case,F.uk_m4ex_definition_2014)
    assert len(rows)==1
    row=next(iter(rows))
    assert row.account==F.loan_case and row.asset==F.loan_asset
    assert row.liability==F.deposit_liability and row.source==F.boe_2014_source


@pytest.mark.parametrize('link,obj',[
 ('moneyAccountArrangement',F.uk_arrangement),
 ('moneyAccountAssetPosition',F.loan_asset),
 ('moneyAccountLiabilityPosition',F.deposit_liability),
 ('moneyAccountStock',F.deposit_stock),
 ('moneyAccountFlow',F.credit_flow),
 ('moneyAccountAggregateDefinition',F.uk_m4ex_definition_2014),
 ('moneyAccountContext',F.uk_2014_case),
 ('moneyAccountSource',F.boe_2014_source),
])
def test_mec2_join_fails_on_deleted_link(finance,link,obj):
    copy=finance+Graph();copy.remove((F.loan_case,E[link],obj))
    assert not accounting_join(copy,F.uk_arrangement,F.uk_2014_case,F.uk_m4ex_definition_2014)


@pytest.mark.parametrize('link,obj',[
 ('moneyAccountArrangement',F.uk_arrangement),
 ('moneyAccountAssetPosition',F.loan_asset),
 ('moneyAccountLiabilityPosition',F.deposit_liability),
 ('moneyAccountStock',F.deposit_stock),
 ('moneyAccountFlow',F.credit_flow),
 ('moneyAccountAggregateDefinition',F.uk_m4ex_definition_2014),
 ('moneyAccountContext',F.uk_2014_case),
 ('moneyAccountSource',F.boe_2014_source),
])
def test_mec2_join_fails_on_redirect(finance,link,obj):
    copy=finance+Graph();copy.remove((F.loan_case,E[link],obj))
    copy.add((F.loan_case,E[link],URIRef('urn:mec2:unrelated:'+link)))
    assert not accounting_join(copy,F.uk_arrangement,F.uk_2014_case,F.uk_m4ex_definition_2014)


def test_mec2_frameworks_not_equivalent(finance):
    uk=definition_join(finance,F.loan_case); us=definition_join(finance,F.us_h6_case)
    assert len(uk)==len(us)==1
    assert next(iter(uk)).definition != next(iter(us)).definition
    assert next(iter(uk)).source != next(iter(us)).source
    assert next(iter(uk)).framework != next(iter(us)).framework


def test_mec2_other_system_has_no_uk_join(finance):
    assert not accounting_join(finance,F.us_arrangement,F.uk_2014_case,F.uk_m4ex_definition_2014)


def test_mec2_reserve_account_separate(finance):
    assert (F.reserves_case,E.moneyAccountLiabilityPosition,F.central_bank_reserve_liability) in finance
    assert not list(finance.objects(F.reserves_case,E.moneyAccountAssetPosition))
    assert not list(finance.objects(F.reserves_case,E.moneyAccountAggregateDefinition))
    assert not accounting_join(finance,F.reserve_arrangement,F.uk_2014_case,F.uk_m4ex_definition_2014)


def test_mec2_competing_money_creation_claims(finance):
    assert set(finance.objects(F.loan_case,E.moneyAccountProposition)) == {
        F.credit_creates_deposit_claim,F.loan_multiplier_contrary_claim}


def test_mec2_measurement_not_actual_event(schema,finance):
    closed=bounded_rdfs(schema,finance)
    for s in (F.credit_flow,F.deposit_stock,F.loan_case):
        for event in (E.PaymentActivity,E.ResourceTransfer,E.EconomicTransaction,E.FinancialLossEvent):
            assert (s,RDF.type,event) not in closed
    # Finite RDFS non-inference only; NOT OWL non-entailment or proven falsity.


def test_mec2_aggregate_record_not_money(schema,finance):
    closed=bounded_rdfs(schema,finance)
    assert (F.uk_m4ex_definition_2014,RDF.type,E.InformationContent) in closed
    assert (F.uk_m4ex_definition_2014,RDF.type,E.FinancialInstrument) not in closed
    assert (F.loan_case,RDF.type,E.MonetaryArrangementSpecification) not in closed


def test_mec2_unseen_reuses_structure(schema,unseen):
    cl=bounded_rdfs(schema,unseen)
    assert (U.oxygen_ledger,RDF.type,E.InformationContent) in cl
    assert (U.available_oxygen_stock,RDF.type,E.StockMeasurement) in cl
    assert (U.oxygen_token_system,RDF.type,E.MonetaryArrangementSpecification) in cl


def test_mec2_unseen_competing_claims(unseen):
    assert set(unseen.objects(U.oxygen_ledger,E.moneyAccountProposition)) == {
        U.fungibility_claim,U.nonfungibility_claim}


def test_mec2_unseen_not_automatically_a_bank(schema,unseen):
    cl=bounded_rdfs(schema,unseen)
    for cls in (E.Organisation,E.LegalRule,E.PaymentActivity,E.BondInstrument):
        assert (U.oxygen_ledger,RDF.type,cls) not in cl


def test_mec2_shacl_warning_only():
    sh=read(REV)
    shapes=set(sh.subjects(RDF.type,SH.NodeShape))
    assert len(shapes)==4
    assert all((s,SH.severity,SH.Warning) in sh for s in shapes)
    assert not list(sh.triples((None,SH.minCount,None)))
    assert not list(sh.triples((None,SH.closed,None)))


def test_mec2_advisory_queries_detect_missing():
    shapes=read(REV); data=empty_warning_nodes()
    target=URIRef('urn:mec2:test:partial')
    for shape in shapes.subjects(RDF.type,SH.NodeShape):
        sparql=next(shapes.objects(shape,SH.sparql))
        query=str(next(shapes.objects(sparql,SH.select))).replace('$this','?this')
        assert list(data.query(query,initBindings={'this':target}))


def test_mec2_advisory_queries_clear_complete(finance):
    shapes=read(REV)
    for shape in shapes.subjects(RDF.type,SH.NodeShape):
        sparql=next(shapes.objects(shape,SH.sparql))
        query=str(next(shapes.objects(sparql,SH.select))).replace('$this','?this')
        assert not list(finance.query(query,initBindings={'this':F.loan_case}))


def test_mec2_roundtrip(finance,unseen):
    for g in (finance,unseen):
        assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)


def test_mec2_traceability(registry):
    assert registry['phase']=='MEC2'
    names={x['id'] for x in registry['competency_questions']}
    assert len(names)==len(registry['competency_questions'])
    for x in registry['competency_questions']:
        assert x['question'] and x['test'] in globals()
        assert x['sources'] and set(x['sources']) <= set(registry['sources'])


def test_mec2_official_sources_distinct(registry):
    for k in ('BOE2014','FEDH62026','IMF2016','BCBS'):
        assert registry['sources'][k]['url'].startswith('https://')


def test_mec2_import_planner_if_available():
    try:
        from scripts.inspect_ontology_modules import inventory,plan
    except ImportError:
        pytest.skip('Complete EFFO import planner unavailable in staged package')
    modules=inventory(ROOT)
    closure={x['iri'] for x in plan(modules,[str(IRI)])}
    assert str(IRI) in closure
    assert 'https://w3id.org/effo/ontology/domains/monetary-economics/monetary-arrangements' in closure


def test_mec2_pyshacl_optional(finance,unseen):
    try:
        from pyshacl import validate
    except ImportError:
        pytest.skip('pySHACL unavailable in local runtime')
    sh=read(REV)
    for g in (finance,unseen):
        conforms,_,_=validate(g,shacl_graph=sh,advanced=True,allow_warnings=True)
        assert conforms
