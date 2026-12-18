"""Fail-closed checks for local ontology dependency inventory and byte identity.

An inventory entry is not independent evidence of licence or semantic approval.
"""
from hashlib import sha256
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph
from rdflib import RDF, OWL
from scripts.rdf_graph_cache import parse_turtle
from scripts.validate_expressions import iri


def foundation_paths(root):
    """Foundation scope excludes the separately versioned core, domain, extension and profile trees."""
    base = Path(root) / "ontology"
    return sorted(p for p in base.rglob("*.ttl")
                  if p.relative_to(base).parts[0] not in {"core", "domains", "extensions", "profiles"})


def foundation_inventory(root, *, historical=False):
    return ontology_inventory(root, paths=foundation_paths(root), historical=historical)


def ontology_inventory(root, *, paths=None, historical=False):
    root = Path(root)
    entries = {}
    for path in sorted((root / 'ontology').rglob('*.ttl') if paths is None else paths):
        relative = path.relative_to(root).as_posix()
        raw = historical_bytes(root, relative) if historical else path.read_bytes()
        g = historical_graph(root, relative) if historical else parse_turtle(path)
        ids = list(g.subjects(RDF.type, OWL.Ontology))
        if len(ids) != 1 or not iri(ids[0]) or str(ids[0]) in entries:
            raise ValueError(f'Invalid or duplicate ontology identifier: {path}')
        identifier = ids[0]
        for predicate in (OWL.versionIRI, OWL.imports):
            if any(subject != identifier for subject in g.subjects(predicate, None)):
                raise ValueError(f'Misplaced ontology metadata: {path}')
        versions = list(g.objects(identifier, OWL.versionIRI))
        if len(versions) != 1 or not iri(versions[0]):
            raise ValueError(f'Missing or ambiguous version: {path}')
        imports = list(g.objects(identifier, OWL.imports))
        if not all(iri(x) for x in imports):
            raise ValueError(f'Invalid import identifier: {path}')
        entries[str(identifier)] = {'path': path.relative_to(root).as_posix(),
            'version': str(versions[0]), 'sha256': sha256(raw).hexdigest(),
            'imports': sorted(str(x) for x in imports)}
    if not entries:
        raise ValueError('Empty ontology inventory')
    return entries


def require_local_imports(entries):
    """Current foundation policy: only the local import closure is admitted.

    External imports require a later reviewed, versioned inventory policy.
    """
    unknown = sorted({dep for entry in entries.values() for dep in entry['imports']} - set(entries))
    if unknown:
        raise ValueError('Unreviewed external import: ' + ', '.join(unknown))


def require_same_version_bytes(previous, current):
    """Flag changes under an identical version; not a semantic equivalence test."""
    for identifier in previous.keys() & current.keys():
        old, new = previous[identifier], current[identifier]
        if old['version'] == new['version'] and old['sha256'] != new['sha256']:
            raise ValueError(f'Changed bytes under same version: {identifier}')
