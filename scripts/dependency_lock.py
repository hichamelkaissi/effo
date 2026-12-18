"""Resolve and verify the reviewed local versioned import closure.

This is a byte-level local lock, not a public version-IRI resolver or a
third-party licence/semantic approval mechanism.
"""
import json
from pathlib import Path
from scripts.release_inventory import foundation_inventory, require_local_imports
from scripts.validate_expressions import iri
from rdflib import URIRef

ENTRY = 'https://w3id.org/effo/ontology/effo'
LOCK = 'docs/validation/dependency-lock-alpha11.json'
HISTORICAL_LOCK = 'docs/validation/dependency-lock-alpha10.json'


def resolve(entries, *, entry=ENTRY):
    require_local_imports(entries)
    if entry not in entries:
        raise ValueError('Missing root ontology')
    versions = [v['version'] for v in entries.values()]
    if len(set(versions)) != len(versions) or not all(iri(URIRef(x)) for x in versions):
        raise ValueError('Invalid or duplicate version IRI')
    if set(versions) & set(entries):
        raise ValueError('Version IRI collides with ontology identifier')
    visiting, visited = set(), set()
    def visit(node):
        if node in visiting:
            raise ValueError('Cyclic ontology dependency')
        if node in visited:
            return
        visiting.add(node)
        for dep in entries[node]['imports']:
            visit(dep)
        visiting.remove(node)
        visited.add(node)
    visit(entry)
    if visited != set(entries):
        raise ValueError('Unreachable ontology module')
    return {'profile': 'local-byte-pinned-' + entries[entry]['version'].rsplit('/', 1)[-1].replace('0.1.0-alpha.', 'alpha') if entry == ENTRY else 'local-extension-review', 'root': entry,
            'modules': {key: {**value, 'resolved_imports': [
                {'ontology': dep, 'version': entries[dep]['version'],
                 'sha256': entries[dep]['sha256']} for dep in value['imports']]}
                for key, value in sorted(entries.items())},
            'external_imports': []}


def verify(root, *, lock_path=LOCK):
    root = Path(root)
    expected = json.loads((root / lock_path).read_text(encoding='utf-8'))
    actual = resolve(foundation_inventory(root, historical=lock_path == LOCK))
    if actual != expected:
        raise ValueError('Dependency lock mismatch; review version and bytes')
    return actual
