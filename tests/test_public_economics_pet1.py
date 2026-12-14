"""PET1: bounded cross-domain fiscal-ontology acceptance, not a tax-law determination.

Only RDF/RDFS and finite SPARQL competencies are claimed by this test file.
No legal compliance, collection event, behavioural causal effect or truth is inferred.
"""
from pathlib import Path
import json

import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:pet1:finance:')
U = Namespace('urn:effo:pet1:unseen:')
BASE = 'public-economics'
IRI = URIRef(f'https://w3id.org/effo/ontology/domains/{BASE}/public-finance-arrangements')
ONT = f'ontology/domains/{BASE}/public-finance-arrangements.ttl'
REV = f'constraints/domains/{BASE}/public-finance-review.ttl'
FIN = f'tests/fixtures/domains/{BASE}/pet1_public_finance.ttl'
UN = f'tests/fixtures/domains/{BASE}/pet1_unseen.ttl'
REG = f'docs/specifications/domains/{BASE}-pet1-competencies.json'
PROPS = {
    'publicFinanceSubject': 'Entity',
    'publicFinanceCounterparty': 'Entity',
    'publicFinanceRule': 'InstitutionalRule',
    'publicFinanceActivityAccount': 'InformationContent',
    'publicFinanceMeasurement': 'EconomicMeasurementRecord',
    'publicFinanceDistributionAccount': 'InformationContent',
    'publicFinanceProposition': 'Proposition',
    'publicFinanceContext': 'Context',
    'publicFinanceSource': 'SourceVersion',
    'publicFinanceModel': 'ModelSpecification',
    'publicFinanceEvidenceAssessment': 'EvidenceAssessment',
}


def read(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def schema(): return read(ONT)


@pytest.fixture(scope='module')
def financial(): return read(FIN)


@pytest.fixture(scope='module')
def unseen(): return read(UN)


@pytest.fixture(scope='module')
def register(): return json.loads((ROOT / REG).read_text(encoding='utf-8'))


def bounded_rdfs(schema, records):
    """Finite positive domain/range/subclass/subproperty closure; no open-world negation."""
    result = schema + records
    for _ in range(10):
        old = len(result)
        for prop, _, sup in list(result.triples((None, RDFS.subPropertyOf, None))):
            for s, _, o in list(result.triples((None, prop, None))):
                result.add((s, sup, o))
        for prop, _, cls in list(result.triples((None, RDFS.domain, None))):
            for s in list(result.subjects(prop, None)):
                result.add((s, RDF.type, cls))
        for prop, _, cls in list(result.triples((None, RDFS.range, None))):
            for o in list(result.objects(None, prop)):
                if isinstance(o, URIRef):
                    result.add((o, RDF.type, cls))
        for sub, _, sup in list(result.triples((None, RDFS.subClassOf, None))):
            for s in list(result.subjects(RDF.type, sub)):
                result.add((s, RDF.type, sup))
        if old == len(result):
            break
    return result


def scoped_cases(g, subject, context):
    query = '''PREFIX e: <https://w3id.org/effo/>
    SELECT ?case WHERE {
        ?case a e:PublicFinanceArrangementSpecification ;
          e:publicFinanceSubject ?who ; e:publicFinanceContext ?ctx .
    }'''
    return {r.case for r in g.query(query, initBindings={'who': subject, 'ctx': context})}


def welfare_join(g, subject, context):
    """Require an actual link from the selected account to a distributional analysis."""
    query = '''PREFIX e: <https://w3id.org/effo/>
    SELECT ?case ?welfare ?source WHERE {
        ?case a e:PublicFinanceArrangementSpecification ;
          e:publicFinanceSubject ?who ; e:publicFinanceContext ?ctx ;
          e:publicFinanceDistributionAccount ?welfare ;
          e:publicFinanceSource ?source .
        ?welfare a e:WelfareEvaluationSpecification .
    }'''
    return set(g.query(query, initBindings={'who': subject, 'ctx': context}))


def test_pet1_ontology_identity(schema):
    assert list(schema.subjects(RDF.type, OWL.Ontology)) == [IRI]
    assert (IRI, OWL.versionIRI, URIRef(str(IRI) + '/0.1.0-alpha.1')) in schema


def test_pet1_reuses_core(schema):
    assert set(schema.objects(IRI, OWL.imports)) == {
        URIRef('https://w3id.org/effo/ontology/core/measurement')}


def test_pet1_vocabulary_counts(schema):
    assert set(schema.subjects(RDF.type, OWL.Class)) == {E.PublicFinanceArrangementSpecification}
    assert set(schema.subjects(RDF.type, OWL.ObjectProperty)) == {E[p] for p in PROPS}
    assert not list(schema.subjects(RDF.type, OWL.DatatypeProperty))


@pytest.mark.parametrize('prop,cls', sorted(PROPS.items()))
def test_pet1_semantic_contracts(schema, prop, cls):
    p = E[prop]
    assert (p, RDFS.domain, E.PublicFinanceArrangementSpecification) in schema
    assert (p, RDFS.range, E[cls]) in schema
    assert list(schema.objects(p, RDFS.label))
    assert list(schema.objects(p, RDFS.comment))


def test_pet1_no_closed_world_axioms(schema):
    forbidden = {OWL.disjointWith, OWL.equivalentClass, OWL.propertyChainAxiom,
                 OWL.cardinality, OWL.minCardinality, OWL.maxCardinality,
                 OWL.someValuesFrom, OWL.allValuesFrom, OWL.oneOf, OWL.hasValue}
    assert not any(p in forbidden for _, p, _ in schema)
    assert not list(schema.subjects(RDF.type, OWL.Restriction))
    assert not list(schema.subjects(RDF.type, OWL.FunctionalProperty))


def test_pet1_no_canonical_kg(schema):
    assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))
    assert not any(str(s).startswith('urn:effo:pet1:') for s in schema.subjects())


def test_pet1_positive_domain_and_range(schema):
    data = Graph()
    record = URIRef('urn:effo:pet1:proof:untyped_account')
    source = URIRef('urn:effo:pet1:proof:untyped_source')
    data.add((record, E.publicFinanceSource, source))
    closure = bounded_rdfs(schema, data)
    assert (record, RDF.type, E.PublicFinanceArrangementSpecification) in closure
    assert (source, RDF.type, E.SourceVersion) in closure


def test_pet1_positive_subclass(schema, financial):
    assert (F.tax_uk_2026, RDF.type, E.InformationContent) in bounded_rdfs(schema, financial)


def test_pet1_financial_context_isolation(financial):
    assert scoped_cases(financial, F.jurisdiction_unit, F.uk_2026) == {F.tax_uk_2026, F.transfer_uk_2026}
    assert scoped_cases(financial, F.jurisdiction_unit, F.uk_2024) == {F.tax_uk_2024}
    assert scoped_cases(financial, F.another_unit, F.uk_2026) == set()


def test_pet1_legal_economic_incidence_distinct(financial):
    assert {F.legal_liability_claim, F.economic_burden_claim} == set(
        financial.objects(F.tax_uk_2026, E.publicFinanceProposition))
    assert F.legal_liability_claim != F.economic_burden_claim
    assert (F.economic_burden_claim, RDF.type, E.Proposition) in financial
    assert (F.legal_liability_claim, RDF.type, E.Proposition) in financial


def test_pet1_transfer_not_tax(financial):
    assert (F.transfer_uk_2026, E.publicFinanceActivityAccount, F.benefit_plan) in financial
    assert (F.tax_uk_2026, E.publicFinanceActivityAccount, F.contribution_plan) in financial
    assert (F.transfer_uk_2026, E.publicFinanceRule, F.tax_rule_account) not in financial


def test_pet1_measure_not_payment(schema, financial):
    inferred = bounded_rdfs(schema, financial)
    for cls in (E.PaymentActivity, E.EconomicActivity, E.EconomicTransaction):
        assert (F.forecast_flow, RDF.type, cls) not in inferred
        assert (F.contribution_plan, RDF.type, cls) not in inferred
    assert (F.forecast_flow, RDF.type, E.EconomicMeasurementRecord) in inferred


def test_pet1_rule_not_legal_fact(schema, financial):
    inferred = bounded_rdfs(schema, financial)
    assert (F.tax_rule_account, RDF.type, E.InstitutionalRule) in inferred
    assert (F.tax_rule_account, RDF.type, E.LegalRule) not in inferred
    assert (F.jurisdiction_unit, RDF.type, E.InstitutionalApplicability) not in inferred
    assert (F.actor_one, RDF.type, E.EconomicAgent) not in inferred


def test_pet1_source_not_truth(schema, financial):
    inferred = bounded_rdfs(schema, financial)
    assert (F.source_a, RDF.type, E.SourceVersion) in inferred
    assert (F.legal_liability_claim, RDF.type, E.EvidenceAssessment) not in inferred
    assert (F.economic_burden_claim, RDF.type, E.EvidenceAssessment) not in inferred


def test_pet1_unseen_domain_same_class(schema, unseen):
    inferred = bounded_rdfs(schema, unseen)
    assert (U.habitat_levy_case, RDF.type, E.InformationContent) in inferred
    assert (U.water_quota_plan, RDF.type, E.InformationContent) in inferred
    assert (U.collective_benefit_claim, RDF.type, E.Proposition) in inferred


def test_pet1_unseen_context_isolation(unseen):
    assert scoped_cases(unseen, U.water_collective, U.drought_scenario) == {U.habitat_levy_case}
    assert scoped_cases(unseen, U.water_collective, U.normal_scenario) == {U.alternative_habitat_case}


def test_pet1_unseen_competing_claims(unseen):
    assert set(unseen.objects(U.habitat_levy_case, E.publicFinanceProposition)) == {
        U.collective_benefit_claim, U.displacement_cost_claim}


def test_pet1_unseen_no_government_status(schema, unseen):
    inferred = bounded_rdfs(schema, unseen)
    for cls in (E.EconomicAgent, E.Organisation, E.LegalRule, E.PaymentActivity, E.EconomicActivity):
        assert (U.water_collective, RDF.type, cls) not in inferred
        assert (U.habitat_levy_case, RDF.type, cls) not in inferred


def test_pet1_query_welfare_join(financial):
    assert welfare_join(financial, F.jurisdiction_unit, F.uk_2026) == {
        (F.tax_uk_2026, F.incidence_model_account, F.source_a)}


def test_pet1_query_missing_link_rejected(financial):
    copy = financial + Graph()
    copy.remove((F.tax_uk_2026, E.publicFinanceDistributionAccount, F.incidence_model_account))
    assert not welfare_join(copy, F.jurisdiction_unit, F.uk_2026)
    # A same-subject, same-context object cannot substitute for a declared link.
    copy.add((F.transfer_uk_2026, E.publicFinanceDistributionAccount, F.incidence_model_account))
    assert welfare_join(copy, F.jurisdiction_unit, F.uk_2026) == {
        (F.transfer_uk_2026, F.incidence_model_account, F.source_b)}


def test_pet1_multiple_accounts_same_context(financial):
    assert F.tax_uk_2026 != F.transfer_uk_2026
    assert set(financial.objects(F.transfer_uk_2026, E.publicFinanceProposition)) == {F.welfare_benefit_claim}


def test_pet1_shapes_advisory():
    graph = read(REV)
    shapes = set(graph.subjects(RDF.type, SH.NodeShape))
    assert len(shapes) == 3
    assert all((s, SH.severity, SH.Warning) in graph for s in shapes)
    for forbidden in (SH.minCount, SH.maxCount, SH.closed, SH.datatype, SH['class']):
        assert not list(graph.triples((None, forbidden, None)))


def test_pet1_roundtrip(financial, unseen):
    for data in (financial, unseen):
        assert len(Graph().parse(data=data.serialize(format='turtle'), format='turtle')) == len(data)


def test_pet1_traceability(register):
    assert register['phase'] == 'PET1'
    assert len(register['competency_questions']) >= 25
    assert len({q['id'] for q in register['competency_questions']}) == len(register['competency_questions'])
    for q in register['competency_questions']:
        assert q['question'] and q['test'] in globals(), q
        assert q['sources'] and set(q['sources']) <= set(register['sources'])
    assert all(s['location'] and s['supports'] for s in register['sources'].values())


def test_pet1_official_scope(register):
    for k in ('OECD2026', 'GFSM2014', 'HMRC'):
        assert register['sources'][k]['url'].startswith('https://')
    description = next(iter(read(ONT).objects(IRI, RDFS.comment)))
    assert 'no universal tax categories' in str(description).lower()


def test_pet1_full_import_planner_if_available():
    try:
        from scripts.inspect_ontology_modules import inventory, plan
    except ImportError:
        pytest.skip('Full-repository import planner not staged')
    modules = inventory(ROOT)
    closure = plan(modules, [str(IRI)])
    assert closure[-1]['iri'] == str(IRI)
    assert any(x['iri'] == 'https://w3id.org/effo/ontology/core/measurement' for x in closure)


def test_pet1_optional_pyshacl(financial, unseen):
    try:
        from pyshacl import validate
    except ImportError:
        pytest.skip('pySHACL unavailable locally')
    shapes = read(REV)
    for data in (financial, unseen):
        conforms, _, _ = validate(data, shacl_graph=shapes, advanced=True, allow_warnings=True)
        assert conforms


def test_pet1_source_framework_classifications_distinct(financial, schema):
    """Different statistical frameworks can classify the same contribution differently."""
    assert scoped_cases(financial, F.jurisdiction_unit, F.comparison_2026) == {
        F.oecd_classification_case, F.imf_classification_case}
    assert (F.oecd_classification_case, E.publicFinanceSource, F.oecd_edition) in financial
    assert (F.imf_classification_case, E.publicFinanceSource, F.imf_gfs_edition) in financial
    assert (F.oecd_classification_case, E.publicFinanceProposition, F.oecd_classification_claim) in financial
    assert (F.imf_classification_case, E.publicFinanceProposition, F.imf_classification_claim) in financial
    inferred = bounded_rdfs(schema, financial)
    assert (F.oecd_classification_claim, OWL.sameAs, F.imf_classification_claim) not in inferred
    assert (F.imf_classification_claim, RDF.type, E.LegalRule) not in inferred
