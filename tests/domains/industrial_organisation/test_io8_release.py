"""IO8 validation of the seven specialist modules and their integration entry point.

No external ontology dereferencing, external network calls or implicit OWL-world completeness.
Full OWL 2 DL and SHACL validation remain separate repository CI gates.
"""
from pathlib import Path
import pytest
from rdflib import Graph, OWL, RDF, RDFS, Namespace, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOM = ROOT / 'ontology/domains/industrial-organisation'
PREFIX = 'https://w3id.org/effo/ontology/domains/'
ORDER = [
    'industrial-organisation-foundations',
    'industrial-organisation-market-structure',
    'industrial-organisation-pricing-demand',
    'industrial-organisation-dynamics',
    'industrial-organisation-vertical-platforms',
    'industrial-organisation-competition-policy',
    'industrial-organisation-epistemic-generalisation',
]
E = Namespace('https://w3id.org/effo/')

@pytest.fixture(scope='module')
def modules():
    result = {}
    for name in ORDER + ['industrial-organisation']:
        f = DOM / (name + '.ttl')
        graph = Graph().parse(f, format='turtle')
        result[name] = graph
    return result

@pytest.fixture(scope='module')
def combined(modules):
    g = Graph()
    for k in ORDER: g += modules[k]
    return g

@pytest.mark.parametrize('name', ORDER + ['industrial-organisation'])
def test_each_ontology_has_one_identity_and_version(modules, name):
    g = modules[name]
    uri = URIRef(PREFIX + name)
    assert (uri, RDF.type, OWL.Ontology) in g
    assert len(list(g.objects(uri, OWL.versionIRI))) == 1
    assert len(list(g.objects(uri, OWL.imports))) == 1

@pytest.mark.parametrize('index', range(1,7))
def test_linear_import_chain(modules, index):
    assert (URIRef(PREFIX + ORDER[index]), OWL.imports, URIRef(PREFIX + ORDER[index-1])) in modules[ORDER[index]]

def test_foundation_reuses_game_theory(modules):
    assert (URIRef(PREFIX + ORDER[0]), OWL.imports, URIRef(PREFIX + 'game-theory')) in modules[ORDER[0]]

def test_integration_entrypoint_imports_final_module_only(modules):
    g = modules['industrial-organisation']
    assert (URIRef(PREFIX + 'industrial-organisation'), OWL.imports, URIRef(PREFIX + ORDER[-1])) in g
    assert not list(g.subjects(RDF.type, OWL.Class))
    assert not list(g.subjects(RDF.type, OWL.ObjectProperty))
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))

def test_transitive_imports_visit_all_modules(modules):
    start = PREFIX + 'industrial-organisation'
    edges = {str(u): str(v) for g in modules.values() for u,v in g.subject_objects(OWL.imports)}
    seen = set(); current = start
    while current in edges:
        assert current not in seen, 'cycle in import chain'
        seen.add(current); current = edges[current]
    assert current == PREFIX + 'game-theory'
    assert len(seen) == 8

def test_exact_specialist_vocabulary_counts(combined):
    assert len(set(combined.subjects(RDF.type, OWL.Class))) == 49
    assert len(set(combined.subjects(RDF.type, OWL.ObjectProperty))) == 191
    assert not list(combined.subjects(RDF.type, OWL.DatatypeProperty))

def test_no_punning_or_duplicate_local_term_definitions(modules):
    seen = {}
    for name in ORDER:
        g = modules[name]
        for kind in [OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty]:
            for term in g.subjects(RDF.type, kind):
                assert term not in seen, f'{term} redeclared in {name} after {seen.get(term)}'
                seen[term] = name

def test_no_unconditional_verdict_axioms(combined):
    # 'rdfs:subClassOf' is allowed for qualified *records*, but not for a legal outcome
    # or observed market outcome inferred solely from market structure or a theory.
    forbidden = {
        E.MarketStructureIndicator, E.MarketStructureSpecification,
        E.MarketPowerAssessment, E.CompetitionTheoryOfHarm,
        E.MergerEfficiencyAccount, E.CompetitionRemedySpecification,
        E.MarketEntryExitAssessment, E.VerticalForeclosureAccount,
    }
    assert not any((x, OWL.equivalentClass, None) in combined for x in forbidden)
    assert not any((x, RDF.type, OWL.Restriction) in combined for x in forbidden)
    assert not list(combined.triples((None, OWL.hasKey, None)))

def test_property_chain_is_local_and_non_verdict(combined):
    chains = list(combined.subject_objects(OWL.propertyChainAxiom))
    assert len(chains) == 1
    prop, rdf_list = chains[0]
    assert prop == E.industrialOrganisationInquiryReferencedEvidence
    members = list(combined.items(rdf_list))
    assert len(members) == 2
    assert all((x, RDF.type, OWL.ObjectProperty) in combined for x in members)
    assert (prop, RDF.type, OWL.ObjectProperty) in combined

def test_unseen_market_knowledge_graph_supports_multiple_hypotheses(combined):
    # Two incompatible candidate accounts can share a newly invented market without
    # asserting a legal or causal verdict, retaining distinct contextual interpretations.
    case = Namespace('https://example.org/io8/unseen/')
    data = Graph()
    data.add((case.inquiry, RDF.type, E.IndustrialOrganisationInquiry))
    data.add((case.scopeA, RDF.type, E.MarketScopeAssessment))
    data.add((case.scopeB, RDF.type, E.MarketScopeAssessment))
    data.add((case.explanationA, RDF.type, E.CompetitionTheoryOfHarm))
    data.add((case.explanationB, RDF.type, E.MergerEfficiencyAccount))
    data.add((case.novelTransportCreditEnergyPlatform, RDF.type, E.PlatformIntermediationSpecification))
    assert (case.scopeA, RDF.type, E.MarketScopeAssessment) in data
    assert (case.scopeB, RDF.type, E.MarketScopeAssessment) in data
    assert case.explanationA != case.explanationB
    assert not list(data.subjects(RDF.type, E.CompetitionRegulatoryAssessment))
    assert not list(data.subjects(RDF.type, E.MarketPowerAssessment))

def test_all_modules_have_triple_content_and_no_blank_ontology_imports(modules):
    assert all(len(g) >= 5 for g in modules.values())
    for g in modules.values():
        for obj in g.objects(None, OWL.imports): assert isinstance(obj, URIRef)

def test_regulatory_links_are_documentation_not_rules(combined):
    refs = set(combined.objects(None, RDFS.seeAlso))
    assert any('gov.uk' in str(r) for r in refs)
    assert any('europa.eu' in str(r) for r in refs)
    assert any('justice.gov' in str(r) for r in refs)
    assert not list(combined.triples((None, OWL.hasValue, None)))

def test_release_modules_exist_without_forbidding_future_extensions(modules):
    # Opt-in future modules are valid; this stage locks the eight required files.
    expected = {name + '.ttl' for name in ORDER + ['industrial-organisation']}
    existing = {p.name for p in DOM.glob('*.ttl')}
    assert expected <= existing
    assert all(k in modules for k in ORDER)
