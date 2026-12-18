"""Architecture regression: retain independently usable accounting semantics.

These structural controls never certify source truth or release readiness.
"""
from pathlib import Path
import pytest
from rdflib import Graph, OWL, RDF, RDFS, URIRef
from scripts.audit_architecture import inspect, ROOT


@pytest.fixture(scope='module')
def inventory():
    return inspect(ROOT)


def test_existing_architecture_boundaries(inventory):
    assert inventory['ontology_documents'] > 0
    assert inventory['shacl_documents'] > 0
    assert inventory['accounting_domain_documents'] > 0
    assert inventory['release_certified'] is False


def test_accounting_only_and_historical_validation_closures_are_distinct(inventory):
    accounting = set(inventory['accounting_only_closure'])
    historical = set(inventory['historical_phase9_closure'])
    assert accounting < historical
    assert not any('/game-theory/' in p or '/macroeconomics/' in p or '/microeconomics/' in p
                   for p in accounting)
    assert any('/macroeconomics/' in p for p in historical)


def _write_ontology(root, path, uri, imports=()):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    graph = Graph()
    node = URIRef(uri)
    graph.add((node, RDF.type, OWL.Ontology))
    graph.add((node, OWL.versionIRI, URIRef(uri + '/v1')))
    for other in imports:
        graph.add((node, OWL.imports, URIRef(other)))
    graph.serialize(target, format='turtle')


def _minimal_model(root):
    base = 'urn:effo:architecture-test:'
    _write_ontology(root, 'ontology/effo.ttl', base + 'foundation')
    _write_ontology(root, 'ontology/core/core.ttl', base + 'core', (base+'foundation',))
    _write_ontology(root, 'ontology/domains/accounting/accounting-digital-interoperability.ttl',
                    base + 'accounting', (base+'core',))
    _write_ontology(root, 'ontology/domains/macroeconomics/model.ttl',
                    base + 'macro', (base+'core',))
    _write_ontology(root, 'ontology/profiles/effo-accounting-phase9-closure.ttl',
                    base+'historical', (base+'accounting', base+'macro'))
    shape = root / 'constraints' / 'data.ttl'
    shape.parent.mkdir(parents=True, exist_ok=True)
    shape.write_text('@prefix sh: <http://www.w3.org/ns/shacl#> .\n'
                     '<urn:test:shape> a sh:NodeShape .\n', encoding='utf-8')
    return base


def test_structural_control_accepts_independently_scoped_synthetic_modules(tmp_path):
    _minimal_model(tmp_path)
    result = inspect(tmp_path)
    assert result['ontology_documents'] == 5
    assert len(result['accounting_only_closure']) == 3
    assert len(result['historical_phase9_closure']) == 5


def test_structural_control_rejects_hidden_cross_domain_import(tmp_path):
    base = _minimal_model(tmp_path)
    _write_ontology(tmp_path, 'ontology/domains/accounting/accounting-digital-interoperability.ttl',
                    base + 'accounting', (base+'macro',))
    with pytest.raises(ValueError, match='accounting domain imports unrelated specialist'):
        inspect(tmp_path)


def test_structural_control_rejects_unresolved_import(tmp_path):
    base = _minimal_model(tmp_path)
    _write_ontology(tmp_path, 'ontology/core/core.ttl', base+'core', (base+'missing',))
    with pytest.raises(ValueError, match='unresolved local imports'):
        inspect(tmp_path)


def test_structural_control_rejects_shacl_rule_materialisation(tmp_path):
    _minimal_model(tmp_path)
    shape = tmp_path / 'constraints' / 'data.ttl'
    shape.write_text('@prefix sh: <http://www.w3.org/ns/shacl#> .\n'
                     '<urn:test:shape> a sh:NodeShape ; sh:rule [ a sh:TripleRule ] .\n',
                     encoding='utf-8')
    with pytest.raises(ValueError, match='rule-based triple materialisation'):
        inspect(tmp_path)


def test_structural_control_rejects_ontology_import_cycle(tmp_path):
    base = _minimal_model(tmp_path)
    _write_ontology(tmp_path, 'ontology/effo.ttl', base+'foundation', (base+'core',))
    with pytest.raises(ValueError, match='Cyclic ontology imports'):
        inspect(tmp_path)


def test_structural_control_rejects_implicit_unimported_domain_vocabulary(tmp_path):
    base = _minimal_model(tmp_path)
    macro = tmp_path / 'ontology/domains/macroeconomics/model.ttl'
    g = Graph().parse(macro, format='turtle')
    alien = URIRef(base+'macroClass')
    g.add((alien, RDF.type, OWL.Class))
    g.serialize(macro, format='turtle')
    accounting = tmp_path / 'ontology/domains/accounting/accounting-digital-interoperability.ttl'
    g = Graph().parse(accounting, format='turtle')
    g.add((URIRef(base+'accountingRecord'), RDFS.subClassOf, alien))
    g.serialize(accounting, format='turtle')
    with pytest.raises(ValueError, match='references specialist vocabulary outside accounting closure'):
        inspect(tmp_path)


def test_structural_control_rejects_unreviewed_identity_promotion(tmp_path):
    _minimal_model(tmp_path)
    accounting = tmp_path / 'ontology/domains/accounting/accounting-digital-interoperability.ttl'
    g = Graph().parse(accounting, format='turtle')
    g.add((URIRef('urn:effo:source:claimed'), OWL.sameAs, URIRef('urn:effo:world:actual')))
    g.serialize(accounting, format='turtle')
    with pytest.raises(ValueError, match='unreviewed identity/equivalence assertion'):
        inspect(tmp_path)


def test_structural_control_rejects_undisclosed_semantic_profile_axiom(tmp_path):
    _minimal_model(tmp_path)
    profile = tmp_path / 'ontology/profiles/effo-accounting-phase9-closure.ttl'
    g = Graph().parse(profile, format='turtle')
    g.add((URIRef('urn:effo:source:claimed'), RDFS.subClassOf,
           URIRef('urn:effo:world:actual')))
    g.serialize(profile, format='turtle')
    with pytest.raises(ValueError, match='import-only profile asserts extra axioms'):
        inspect(tmp_path)


def test_rr1_one_way_alignment_profile_is_not_mistaken_for_import_only(tmp_path):
    base = _minimal_model(tmp_path)
    profile = tmp_path / 'ontology/profiles/effo-representation-referent-integration.ttl'
    _write_ontology(tmp_path, 'ontology/profiles/effo-representation-referent-integration.ttl',
                    base + 'rr1-profile')
    g = Graph().parse(profile, format='turtle')
    g.add((URIRef('https://w3id.org/effo/externalRelationSubject'), RDFS.subPropertyOf,
           URIRef('https://w3id.org/effo/representationAbout')))
    g.serialize(profile, format='turtle')
    assert inspect(tmp_path)['ontology_documents'] == 6


def test_rr1_alignment_profile_cannot_inject_unrelated_axioms(tmp_path):
    base = _minimal_model(tmp_path)
    profile = tmp_path / 'ontology/profiles/effo-representation-referent-integration.ttl'
    _write_ontology(tmp_path, 'ontology/profiles/effo-representation-referent-integration.ttl',
                    base + 'rr1-profile')
    g = Graph().parse(profile, format='turtle')
    g.add((URIRef('https://w3id.org/effo/description'), RDFS.subClassOf,
           URIRef('https://w3id.org/effo/PaymentActivity')))
    g.serialize(profile, format='turtle')
    with pytest.raises(ValueError, match='unreviewed RR1 alignment axiom'):
        inspect(tmp_path)
