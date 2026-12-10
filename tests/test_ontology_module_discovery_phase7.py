from pathlib import Path
import pytest
from scripts.inspect_ontology_modules import inventory, plan

ROOT = Path(__file__).resolve().parents[1]
NS = 'https://w3id.org/effo/ontology/'


def test_every_repository_module_is_locally_resolvable_and_acyclic():
    modules = inventory(ROOT)
    assert {x['iri'] for x in plan(modules, modules)} == set(modules)


def test_selective_theory_loading_preserves_independence():
    modules = inventory(ROOT)
    en = NS + 'domains/financial-network-clearing'
    strategic = NS + 'domains/financial-network-strategic-repayment'
    support = NS + 'domains/contingent-financial-support'
    topology = NS + 'domains/financial-network-topology'
    def closure(*roots):
        return {x['iri'] for x in plan(modules, roots)}
    assert closure(en) == closure(topology) | {en}
    assert closure(strategic) == closure(topology) | {strategic}
    assert not {en, strategic, topology} & closure(support)
    assert closure(en, strategic, support) == closure(en) | closure(strategic) | closure(support)


def test_shared_dependencies_loaded_once_and_before_consumers():
    modules = {'a': {'imports': ['c']}, 'b': {'imports': ['c']}, 'c': {'imports': []}}
    assert [x['iri'] for x in plan(modules, ['b', 'a', 'a'])] == ['c', 'a', 'b']


@pytest.mark.parametrize('modules, message', [
    ({'a': {'imports': ['missing']}}, 'Unresolved'),
    ({'a': {'imports': ['a']}}, 'cycle'),
    ({'a': {'imports': ['b']}, 'b': {'imports': ['a']}}, 'cycle'),
])
def test_invalid_imports_fail_closed(modules, message):
    with pytest.raises(ValueError, match=message):
        plan(modules, ['a'])


def test_rdf_import_lists_and_duplicate_identifiers(tmp_path):
    directory = tmp_path / 'ontology'; directory.mkdir()
    (directory / 'a.ttl').write_text('@prefix owl: <http://www.w3.org/2002/07/owl#> . <urn:a> a owl:Ontology ; owl:imports <urn:b>, <urn:c> .')
    for name in ('b', 'c'):
        (directory / (name + '.ttl')).write_text(f'@prefix owl: <http://www.w3.org/2002/07/owl#> . <urn:{name}> a owl:Ontology .')
    modules = inventory(tmp_path)
    assert [x['iri'] for x in plan(modules, ['urn:a'])] == ['urn:b', 'urn:c', 'urn:a']
    (directory / 'duplicate.ttl').write_bytes((directory / 'a.ttl').read_bytes())
    with pytest.raises(ValueError, match='Duplicate ontology IRI'):
        inventory(tmp_path)
