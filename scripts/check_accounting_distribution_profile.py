"""Validate EFFO's accounting-only distribution independently of Phase 9.

The existing 55-document historical specialised reasoning chain remains
byte-pinned and is deliberately not a dependency of the accounting entry point.
These checks do not approve IFRS compliance, economic truth or release readiness.
"""
from hashlib import sha256
import json
from pathlib import Path

from rdflib import Graph, OWL, RDF, RDFS, URIRef

from scripts.release_inventory import ontology_inventory

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'docs/validation/accounting-distribution-profile-lock.json'
ENTRY = 'https://w3id.org/effo/ontology/profiles/effo-accounting'
ACCOUNTING_MODULE = 'https://w3id.org/effo/ontology/domains/accounting-digital-interoperability'


def require(condition, reason):
    if not condition:
        raise ValueError('Accounting distribution: ' + reason)


def check(root=ROOT):
    """Fail closed on changed profile bytes, scope drift or unreviewed imports."""
    root = Path(root).resolve()
    contract = json.loads((root / LOCK).read_text(encoding='utf-8'))
    require(contract['status'] == 'development_distribution_profile_not_release_authorisation'
            and contract['release_ready'] is False, 'invalid acceptance boundary')
    require(contract['ontology'] == ENTRY, 'unexpected entry IRI')
    require(contract['version'] == ENTRY + '/0.1.0-alpha.1', 'unexpected version IRI')
    require(contract['path'] == 'ontology/profiles/effo-accounting.ttl', 'unexpected profile path')
    require(contract['direct_imports'] == [ACCOUNTING_MODULE], 'unexpected direct import lock')

    file = root / contract['path']
    require(file.is_file(), 'missing standalone profile')
    require(sha256(file.read_bytes()).hexdigest() == contract['sha256'], 'changed profile bytes')
    graph = Graph().parse(file, format='turtle')
    node = URIRef(ENTRY)
    require(set(graph.subjects(RDF.type, OWL.Ontology)) == {node}, 'missing or duplicate ontology declaration')
    require(set(graph.objects(node, OWL.versionIRI)) == {URIRef(contract['version'])},
            'unexpected version metadata')
    require(set(graph.objects(node, OWL.imports)) == {URIRef(ACCOUNTING_MODULE)},
            'unexpected import metadata')
    allowed = {RDF.type, OWL.versionIRI, OWL.imports, RDFS.label, RDFS.comment}
    require(all(s == node and p in allowed and
                (p != RDF.type or o == OWL.Ontology)
                for s, p, o in graph), 'profile includes additional semantic axioms')

    entries = ontology_inventory(root)
    require(ENTRY in entries, 'unregistered standalone profile')
    require(entries[ENTRY]['path'] == contract['path'] and
            entries[ENTRY]['sha256'] == contract['sha256'] and
            entries[ENTRY]['version'] == contract['version'], 'profile inventory mismatch')
    visiting = set()
    visited = set()

    def visit(iri):
        require(iri in entries, 'unresolved local import: ' + iri)
        require(iri not in visiting, 'cyclic import: ' + iri)
        if iri in visited:
            return
        visiting.add(iri)
        for dep in entries[iri]['imports']:
            visit(dep)
        visiting.remove(iri)
        visited.add(iri)

    visit(ENTRY)
    actual = {entries[iri]['path'] for iri in visited}
    expected = contract['expected_local_import_closure_paths']
    require(len(expected) == len(set(expected)) == 23, 'invalid closure inventory')
    require(actual == set(expected), 'accounting import closure differs from locked independent scope')
    require(all(path == contract['path'] or path == 'ontology/effo.ttl'
                or path.startswith(('ontology/foundations/', 'ontology/core/',
                                     'ontology/domains/accounting/'))
                for path in actual), 'accounting closure imports unrelated specialist domain')
    require(len([p for p in actual if p.startswith('ontology/domains/accounting/')]) == 8,
            'missing accounting domain module')

    historical = root / contract['historical_phase9_profile_path']
    require(contract['historical_phase9_profile_path'] ==
            'ontology/profiles/effo-accounting-phase9-closure.ttl',
            'unexpected historical profile path')
    require(historical.is_file() and
            sha256(historical.read_bytes()).hexdigest() == contract['historical_phase9_sha256'],
            'historical Phase 9 profile changed')
    return {'root': ENTRY, 'closure_documents': len(visited),
            'accounting_documents': 8, 'historical_phase9_preserved': True,
            'release_certified': False}


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
