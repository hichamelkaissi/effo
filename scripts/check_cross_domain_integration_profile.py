"""Byte-identical historical profile, verified additive semantic bridge.

Structural validation is not a substitute for the independent Java OWL reasoner.
"""
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph
from hashlib import sha256
import json
from rdflib import Graph, URIRef, RDF, OWL, RDFS

ROOT = Path(__file__).resolve().parents[1]

def check():
    prior = json.loads((ROOT / 'docs/validation/global-games-selection-profile-lock.json').read_text())
    current = json.loads((ROOT / 'docs/validation/cross-domain-integration-profile-lock.json').read_text())
    modules = current['modules']
    assert len(modules) == len(prior['modules']) + 1 == 30
    assert all(modules[k] == v for k, v in prior['modules'].items())
    new_root = current['root']
    assert new_root not in prior['modules']
    assert modules[new_root]['imports'] == [prior['root']]
    seen, visiting = set(), set()
    def walk(iri):
        assert iri in modules and iri not in visiting
        if iri in seen:
            return
        visiting.add(iri)
        for imported in modules[iri]['imports']:
            walk(imported)
        visiting.remove(iri)
        seen.add(iri)
    walk(new_root)
    assert seen == set(modules)
    for iri, record in modules.items():
        file = ROOT / record['path']
        assert file.is_file()
        assert sha256(historical_bytes(ROOT, record['path'])).hexdigest() == record['sha256']
        graph = historical_graph(ROOT, record['path'])
        node = URIRef(iri)
        assert list(graph.subjects(RDF.type, OWL.Ontology)) == [node]
        assert set(map(str, graph.objects(node, OWL.imports))) == set(record['imports'])
        assert list(map(str, graph.objects(node, OWL.versionIRI))) == [record['version']]
        if iri == new_root:
            assert not any(list(graph.subjects(RDF.type, kind)) for kind in
                           (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty))
            e = 'https://w3id.org/effo/'
            assert (URIRef(e+'GlobalGameSpecification'),RDFS.subClassOf,URIRef(e+'GlobalGame')) in graph
            assert (URIRef(e+'GlobalGameEquilibriumCandidate'),RDFS.subClassOf,URIRef(e+'GameEquilibriumCandidate')) in graph
    print('PASS: 30 modules, historical profile unchanged, cross-domain links present')
    return 30

if __name__ == '__main__':
    check()
