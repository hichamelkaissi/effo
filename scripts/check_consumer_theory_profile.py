"""Fail-closed, byte-pinned closure verification for EFFO Phase 3.2c.

Versioned Alpha 11 and integrated epistemic historical profiles are NOT changed.
This verifies ontology imports, module identity and byte integrity; it does NOT
establish mathematical proof, OWL 2 DL satisfiability or empirical validity.
"""
import hashlib
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph
import sys
from rdflib import Graph, RDF, OWL, RDFS

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / 'docs/validation/consumer-theory-profile-lock.json'
OLD_LOCK = ROOT / 'docs/validation/integrated-epistemic-profile-lock.json'


def check():
    new = json.loads(LOCK.read_text(encoding='utf-8'))
    old = json.loads(OLD_LOCK.read_text(encoding='utf-8'))
    mods = new['modules']
    root = new['root']
    if root not in mods or new.get('excluded_non_transitive_modules'):
        raise ValueError('Consumer profile missing root or has excluded modules')
    if len(mods) != len(old['modules']) + 1:
        raise ValueError('Consumer profile must add precisely one module')
    if any(mods.get(k) != value for k, value in old['modules'].items()):
        raise ValueError('Historical integrated profile changed')
    if mods[root]['imports'] != [old['root']]:
        raise ValueError('Consumer module must import the integrated epistemology profile')
    visited, active = set(), set()
    def visit(uri):
        if uri in active:
            raise ValueError('Cyclic dependency: '+uri)
        if uri in visited:
            return
        if uri not in mods:
            raise ValueError('Missing dependency: '+uri)
        active.add(uri)
        for dep in mods[uri]['imports']:
            visit(dep)
        active.remove(uri)
        visited.add(uri)
    visit(root)
    if visited != set(mods):
        raise ValueError('Unreachable ontology modules')
    for uri, meta in mods.items():
        path = ROOT / meta['path']
        if not path.is_file():
            raise ValueError('Missing module: '+str(path))
        if hashlib.sha256(historical_bytes(ROOT, meta['path'])).hexdigest() != meta['sha256']:
            raise ValueError('Changed module bytes without updated profile: '+str(path))
        graph = historical_graph(ROOT, meta['path'])
        ids = list(graph.subjects(RDF.type, OWL.Ontology))
        if len(ids) != 1 or str(ids[0]) != uri:
            raise ValueError('Wrong ontology identity: '+uri)
        if {str(x) for x in graph.objects(ids[0], OWL.imports)} != set(meta['imports']):
            raise ValueError('Import mismatch: '+uri)
        if [str(x) for x in graph.objects(ids[0], OWL.versionIRI)] != [meta['version']]:
            raise ValueError('Version mismatch: '+uri)
    # No accidental minting of a term with a pre-existing canonical identifier.
    existing = set()
    for uri, meta in old['modules'].items():
        graph = Graph().parse(ROOT/meta['path'], format='turtle')
        for kind in [OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty]:
            existing.update(graph.subjects(RDF.type, kind))
    g = Graph().parse(ROOT/mods[root]['path'], format='turtle')
    minted = set()
    for kind in [OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty]:
        minted.update(g.subjects(RDF.type, kind))
    if existing & minted:
        raise ValueError('New consumer terms collide with existing ontology identifiers')
    for term in minted:
        if not any(g.objects(term, RDFS.label)) or not any(g.objects(term, RDFS.comment)):
            raise ValueError('Missing term documentation: '+str(term))
    print(f'PASS: {len(visited)} modules in model-aware consumer profile; historical bytes unchanged; {len(minted)} new terms registered in RDF')
    return len(visited)

if __name__ == '__main__':
    try:
        check()
    except (ValueError, OSError) as exc:
        print('FAIL:', exc, file=sys.stderr)
        raise SystemExit(1)
