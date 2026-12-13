"""Unit tests for the read-only evaluation inventory, independent of EFFO domain claims."""
from pathlib import Path
from scripts.evaluation_baseline import assess


def repo(tmp_path: Path):
    (tmp_path / 'ontology').mkdir()
    (tmp_path / 'constraints').mkdir()
    (tmp_path / 'tests').mkdir()
    (tmp_path / 'ontology' / 'a.ttl').write_text('''
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix x: <urn:test:> .
<urn:ont:a> a owl:Ontology .
x:Thing a owl:Class ; rdfs:subClassOf x:Other .
x:related a owl:ObjectProperty ; rdfs:domain x:Thing ; rdfs:range x:Other .
''', encoding='utf-8')
    return tmp_path


def test_counts_are_structural_and_read_only(tmp_path):
    root = repo(tmp_path)
    original = (root/'ontology/a.ttl').read_bytes()
    result = assess(root)
    assert result['summary']['ontology_classes_declared'] == 1
    assert result['summary']['ontology_object_properties_declared'] == 1
    assert result['summary']['ontology_axiom_counts']['subclass'] == 1
    assert result['summary']['unresolved_imports'] == 0
    assert result['interpretation']['benchmark_status'].startswith('unassessed')
    assert (root/'ontology/a.ttl').read_bytes() == original


def test_missing_import_and_duplicate_iri_are_visible(tmp_path):
    root = repo(tmp_path)
    with (root/'ontology/a.ttl').open('a', encoding='utf-8') as f:
        f.write('<urn:ont:a> <http://www.w3.org/2002/07/owl#imports> <urn:missing> .\n')
    (root/'ontology/b.ttl').write_text('''
@prefix owl: <http://www.w3.org/2002/07/owl#> .
<urn:ont:a> a owl:Ontology .
''', encoding='utf-8')
    result = assess(root)
    assert result['summary']['unresolved_imports'] == 1
    assert result['summary']['duplicate_ontology_iris'] == 1
    assert result['findings']['unresolved_imports'][0]['import_iri'] == 'urn:missing'


def test_constraints_and_tests_are_inventory_not_proof(tmp_path):
    root = repo(tmp_path)
    (root/'constraints/c.ttl').write_text('''
@prefix sh: <http://www.w3.org/ns/shacl#> .
<urn:shape> a sh:NodeShape ; sh:severity sh:Warning ; sh:targetClass <urn:test:Thing> .
''', encoding='utf-8')
    (root/'tests/test_example.py').write_text('def test_example():\n    assert True\n', encoding='utf-8')
    result = assess(root)
    assert result['summary']['constraint_counts']['node_shapes'] == 1
    assert result['summary']['constraint_counts']['warning_declarations'] == 1
    assert result['summary']['static_test_functions'] == 1
    assert 'not_research_validation' in result['kind']
