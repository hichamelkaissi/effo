"""MEC3 bounded ontology acceptance: no monetary policy, legality or observation is inferred."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:mec3:financial:')
U = Namespace('urn:effo:mec3:unseen:')
IRI = URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/central-bank-operations')
ONT = 'ontology/domains/monetary-economics/central-bank-operations.ttl'
REV = 'constraints/domains/monetary-economics/central-bank-operations-review.ttl'
FIN = 'tests/fixtures/domains/monetary-economics/mec3_central_bank_operations.ttl'
UN = 'tests/fixtures/domains/monetary-economics/mec3_unseen.ttl'
REG = 'docs/specifications/domains/monetary-economics-mec3-competencies.json'
PROPS = {'centralOperationMoneyAccount': 'MonetaryCreationAccountingSpecification', 'centralOperationArrangement': 'MonetaryArrangementSpecification', 'centralOperationAuthorityAccount': 'InformationContent', 'centralOperationInstrument': 'FinancialInstrument', 'centralOperationAssetPosition': 'FinancialPosition', 'centralOperationLiabilityPosition': 'FinancialPosition', 'centralOperationCollateralAccount': 'InformationContent', 'centralOperationFacilityAccount': 'InformationContent', 'centralOperationPolicyDecision': 'DecisionSituation', 'centralOperationMeasurement': 'EconomicMeasurementRecord', 'centralOperationContext': 'Context', 'centralOperationSource': 'SourceVersion', 'centralOperationModel': 'ModelSpecification', 'centralOperationProposition': 'Proposition', 'centralOperationEvidenceAssessment': 'EvidenceAssessment'}
QUERY = 'PREFIX e: <https://w3id.org/effo/>\nSELECT ?case ?asset ?liability ?collateral ?source WHERE {\n  ?case a e:CentralBankOperationAssessmentSpecification ;\n    e:centralOperationMoneyAccount ?account ;\n    e:centralOperationArrangement ?arrangement ;\n    e:centralOperationAssetPosition ?asset ;\n    e:centralOperationLiabilityPosition ?liability ;\n    e:centralOperationCollateralAccount ?collateral ;\n    e:centralOperationFacilityAccount ?facility ;\n    e:centralOperationContext ?context ;\n    e:centralOperationSource ?source .\n  ?account a e:MonetaryCreationAccountingSpecification .\n  ?arrangement a e:MonetaryArrangementSpecification .\n  ?asset a e:FinancialAssetPosition .\n  ?liability a e:FinancialLiabilityPosition .\n  FILTER (?context = <urn:effo:mec3:financial:uk_repo_scenario>)\n  FILTER (?source = <urn:effo:mec3:financial:boe_smf_source>)\n}'


def read(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def schema(): return read(ONT)


@pytest.fixture(scope='module')
def financial(): return read(FIN)


@pytest.fixture(scope='module')
def unseen(): return read(UN)


def bounded_rdfs(schema, data):
    g = schema + data
    for _ in range(12):
        before = len(g)
        for prop, _, domain in list(g.triples((None, RDFS.domain, None))):
            for subject in list(g.subjects(prop, None)): g.add((subject, RDF.type, domain))
        for prop, _, rng in list(g.triples((None, RDFS.range, None))):
            for obj in list(g.objects(None, prop)):
                if isinstance(obj, URIRef): g.add((obj, RDF.type, rng))
        for child, _, parent in list(g.triples((None, RDFS.subClassOf, None))):
            for subject in list(g.subjects(RDF.type, child)): g.add((subject, RDF.type, parent))
        if before == len(g): break
    return g


def matches(g):
    return set(tuple(row) for row in g.query(QUERY))


def test_mec3_class_and_import(schema):
    assert list(schema.subjects(RDF.type, OWL.Ontology)) == [IRI]
    assert (E.CentralBankOperationAssessmentSpecification, RDFS.subClassOf, E.InformationContent) in schema
    assert set(schema.objects(IRI, OWL.imports)) == {
        URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/monetary-creation-accounts'),
        URIRef('https://w3id.org/effo/ontology/core/decisions')}


@pytest.mark.parametrize('name,rng', sorted(PROPS.items()))
def test_mec3_property_contract(schema, name, rng):
    prop = E[name]
    assert (prop, RDF.type, OWL.ObjectProperty) in schema
    assert (prop, RDFS.domain, E.CentralBankOperationAssessmentSpecification) in schema
    assert (prop, RDFS.range, E[rng]) in schema
    assert list(schema.objects(prop, RDFS.comment))


def test_mec3_no_canonical_individual(schema):
    assert set(schema.subjects(RDF.type, OWL.Class)) == {E.CentralBankOperationAssessmentSpecification}
    assert set(schema.subjects(RDF.type, OWL.ObjectProperty)) == {E[k] for k in PROPS}
    assert not list(schema.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))
    forbidden = {OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom, OWL.maxCardinality,
                 OWL.minCardinality, OWL.someValuesFrom, OWL.allValuesFrom, OWL.oneOf}
    assert not any(predicate in forbidden for _, predicate, _ in schema)


def test_mec3_rdfs_inference(schema):
    a = URIRef('urn:mec3:untyped:account')
    b = URIRef('urn:mec3:untyped:source')
    data = Graph(); data.add((a, E.centralOperationSource, b))
    g = bounded_rdfs(schema, data)
    assert (a, RDF.type, E.CentralBankOperationAssessmentSpecification) in g
    assert (a, RDF.type, E.InformationContent) in g
    assert (b, RDF.type, E.SourceVersion) in g


def test_mec3_complete_join(financial):
    got = matches(financial)
    assert got == {(X.boe_repo_case, X.repo_asset, X.reserves_liability,
                    X.gilt_haircut_terms, X.boe_smf_source)}


REQUIRED = ['centralOperationMoneyAccount','centralOperationArrangement',
            'centralOperationAssetPosition','centralOperationLiabilityPosition',
            'centralOperationCollateralAccount','centralOperationFacilityAccount',
            'centralOperationContext','centralOperationSource']


@pytest.mark.parametrize('property_name',REQUIRED)
def test_mec3_broken_link(financial, property_name):
    g = financial + Graph()
    for obj in list(g.objects(X.boe_repo_case, E[property_name])):
        g.remove((X.boe_repo_case, E[property_name], obj))
    assert not matches(g)


def test_mec3_redirected_source(financial):
    g = financial + Graph()
    g.remove((X.boe_repo_case, E.centralOperationSource, X.boe_smf_source))
    g.add((X.boe_repo_case, E.centralOperationSource, X.fed_dec_2026_source))
    assert not matches(g)


def test_mec3_separate_fed_context(financial):
    assert X.fed_standing_repo_case not in {row[0] for row in matches(financial)}
    assert X.boe_repo_case != X.fed_standing_repo_case
    assert (X.fed_standing_repo_case, E.centralOperationContext, X.fed_2026_scenario) in financial


def test_mec3_hqla_distinction(schema, financial):
    inferred = bounded_rdfs(schema, financial)
    assert (X.basel_hqla_case, E.centralOperationCollateralAccount, X.hqla_analysis) in financial
    assert (X.basel_hqla_case, E.centralOperationFacilityAccount, X.boe_repo_facility) not in financial
    assert (X.hqla_analysis, RDF.type, E.FinancialInstrument) not in inferred
    assert (X.basel_hqla_case, RDF.type, E.EconomicActivity) not in inferred


def test_mec3_assets_liabilities(financial):
    assert (X.boe_repo_case, E.centralOperationAssetPosition, X.repo_asset) in financial
    assert (X.boe_repo_case, E.centralOperationLiabilityPosition, X.reserves_liability) in financial
    assert X.repo_asset != X.reserves_liability


def test_mec3_competing_claims(financial, unseen):
    assert set(financial.objects(X.boe_repo_case, E.centralOperationProposition)) == {
        X.reserves_change_hypothesis, X.contrary_reserves_hypothesis}
    assert len(set(unseen.objects(U.habitat_support, E.centralOperationProposition))) == 2


def test_mec3_source_not_truth(schema, financial):
    inferred = bounded_rdfs(schema, financial)
    for term in (X.boe_smf_source, X.reserves_change_hypothesis, X.gilt_haircut_terms):
        assert (term, RDF.type, E.LegalRule) not in inferred
        assert (term, RDF.type, E.PaymentActivity) not in inferred
    assert (X.boe_repo_case, RDF.type, E.PaymentActivity) not in inferred


def test_mec3_unseen_reuse(schema, unseen):
    inferred = bounded_rdfs(schema, unseen)
    assert (U.habitat_support, RDF.type, E.InformationContent) in inferred
    assert (U.habitat_ledger, RDF.type, E.MonetaryCreationAccountingSpecification) in inferred
    assert (U.research_note_v2, RDF.type, E.SourceVersion) in inferred
    for term in (U.habitat_support, U.allocation_system):
        assert (term, RDF.type, E.EconomicAgent) not in inferred
        assert (term, RDF.type, E.PaymentActivity) not in inferred


def test_mec3_shacl_advisory():
    shapes = read(REV)
    nodes = set(shapes.subjects(RDF.type, SH.NodeShape))
    assert len(nodes) == 4
    assert all((node, SH.severity, SH.Warning) in shapes for node in nodes)
    for keyword in (SH.minCount, SH.maxCount, SH.closed):
        assert not list(shapes.triples((None, keyword, None)))


def test_mec3_competency_register():
    reg=json.loads((ROOT / REG).read_text(encoding='utf8'))
    assert reg['phase']=='MEC3'
    assert reg['object_properties_added']==len(PROPS)
    cases=reg['competency_questions']
    assert len(cases)>=15
    assert len({case['id'] for case in cases}) == len(cases)
    assert all(case['test'] in globals() and case['sources'] for case in cases)
    assert all(source['location'] and source['supports'] for source in reg['sources'].values())


def test_mec3_full_import_planner_if_available():
    try:
        from scripts.inspect_ontology_modules import inventory, plan
    except ImportError:
        pytest.skip('Complete repository import planner is not staged locally')
    closure = plan(inventory(ROOT), [str(IRI)])
    assert closure[-1]['iri'] == str(IRI)
    for name in ('monetary-arrangements','monetary-creation-accounts'):
        assert any(item['iri'].endswith('/'+name) for item in closure)


def test_mec3_pyshacl_if_available(financial, unseen):
    try:
        from pyshacl import validate
    except ImportError:
        pytest.skip('pySHACL is not installed locally')
    shapes = read(REV)
    for data in (financial, unseen):
        conforms, _, _ = validate(data, shacl_graph=shapes, advanced=True, allow_warnings=True)
        assert conforms
    minimal = Graph(); minimal.add((U.unreviewed, RDF.type, E.CentralBankOperationAssessmentSpecification))
    conforms, report, _ = validate(minimal, shacl_graph=shapes, advanced=True, allow_warnings=True)
    assert conforms
    assert len(list(report.subjects(RDF.type, SH.ValidationResult))) >= 3
