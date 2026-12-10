"""Static live-ontology contracts plus independent tests of the planning harness."""
from pathlib import Path

import pytest
from rdflib import Graph, RDF, RDFS, OWL

from scripts.inspect_ontology_modules import inventory
from scripts.plan_modular_competencies import (
    CASES, Case, Link, E, selected_plan, load_selected, check_vocabulary, write_case,
)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def modules():
    return inventory(ROOT)


@pytest.mark.parametrize('case', CASES, ids=lambda c: c.name)
def test_live_selected_domain_contract(modules, case):
    entries = selected_plan(modules, case)
    check_vocabulary(load_selected(ROOT, entries), case)


def tiny_case(tmp_path):
    folder = tmp_path / 'ontology'
    folder.mkdir()
    path = folder / 'example.ttl'
    path.write_text('''@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
<urn:test:module> a owl:Ontology .
e:Description a owl:Class ; rdfs:subClassOf e:InformationContent ; owl:disjointWith e:Occurrence .
e:InformationContent a owl:Class .
e:Occurrence a owl:Class .
e:Agent a owl:Class .
e:describes a owl:ObjectProperty ; rdfs:domain e:Description ; rdfs:range e:Agent .
''', encoding='utf-8')
    case = Case('example', ('urn:test:module',), (),
                (Link('description', 'describes', 'agent', 'Description', 'Agent',
                      'InformationContent', 'Occurrence', True),))
    return case, inventory(tmp_path)


def test_plan_and_tsv_are_deterministic(tmp_path):
    case, modules = tiny_case(tmp_path)
    assert write_case(tmp_path, modules, case, tmp_path / 'out') == 1
    text = (tmp_path / 'out/example.tsv').read_text()
    assert text == ('case\texample\nmodule\turn:test:module\tontology/example.ttl\n'
                    'root\turn:test:module\nlink\tdescription\tdescribes\tagent\tDescription\tAgent\t'
                    'InformationContent\tOccurrence\ttrue\n')
    assert write_case(tmp_path, modules, case, tmp_path / 'other') == 1
    assert (tmp_path / 'other/example.tsv').read_text() == text


def test_forbidden_dependency_is_not_silently_loaded(tmp_path):
    case, modules = tiny_case(tmp_path)
    modules['urn:test:other'] = {'path': 'ontology/other.ttl', 'imports': []}
    modules['urn:test:module']['imports'].append('urn:test:other')
    bad = Case(case.name, case.roots, ('urn:test:other',), case.links)
    with pytest.raises(ValueError, match='unintended dependency'):
        selected_plan(modules, bad)


@pytest.mark.parametrize('triple, message', [
    ((E.Agent, RDF.type, OWL.Class), 'undeclared class'),
    ((E.describes, RDFS.range, E.Agent), 'missing property contract'),
    ((E.Description, RDFS.subClassOf, E.InformationContent), 'missing named superclass'),
    ((E.Description, OWL.disjointWith, E.Occurrence), 'missing explicit disjointness'),
])
def test_vocabulary_contract_fails_closed(tmp_path, triple, message):
    case, modules = tiny_case(tmp_path)
    graph = load_selected(tmp_path, selected_plan(modules, case))
    graph.remove(triple)
    with pytest.raises(ValueError, match=message):
        check_vocabulary(graph, case)


def test_missing_import_fails_closed(tmp_path):
    case, modules = tiny_case(tmp_path)
    modules['urn:test:module']['imports'].append('urn:test:missing')
    with pytest.raises(ValueError, match='Unresolved ontology IRI'):
        selected_plan(modules, case)


def test_optional_combination_deduplicates_shared_dependencies(tmp_path):
    modules = {
        'urn:shared': {'path': 'ontology/shared.ttl', 'imports': []},
        'urn:left': {'path': 'ontology/left.ttl', 'imports': ['urn:shared']},
        'urn:right': {'path': 'ontology/right.ttl', 'imports': ['urn:shared']},
        'urn:unrelated': {'path': 'ontology/unrelated.ttl', 'imports': []},
    }
    case = Case('pair', ('urn:left', 'urn:right'), ('urn:unrelated',), ())
    entries = selected_plan(modules, case)
    assert [e['iri'] for e in entries] == ['urn:shared', 'urn:left', 'urn:right']
