"""Offline module discovery and selective OWL import planning; no graph mutation."""
import argparse
import json
from pathlib import Path
from rdflib import Graph, RDF, OWL, URIRef


def inventory(root):
    root = Path(root).resolve()
    modules = {}
    for path in sorted((root / 'ontology').rglob('*.ttl')):
        graph = Graph().parse(path, format='turtle')
        ids = set(graph.subjects(RDF.type, OWL.Ontology))
        if len(ids) != 1 or not isinstance(next(iter(ids)), URIRef):
            raise ValueError(f'Expected one ontology IRI: {path}')
        iri = str(next(iter(ids)))
        if iri in modules:
            raise ValueError(f'Duplicate ontology IRI: {iri}')
        imports = list(graph.objects(URIRef(iri), OWL.imports))
        if any(not isinstance(x, URIRef) for x in imports):
            raise ValueError(f'Non-IRI import: {iri}')
        modules[iri] = {'path': path.relative_to(root).as_posix(),
                        'imports': sorted(map(str, imports))}
    if not modules:
        raise ValueError('No ontology modules found')
    return modules


def plan(modules, roots):
    """Dependency-first order; shared imports appear once; cycles fail explicitly."""
    done, active, order = set(), [], []
    def visit(iri):
        if iri in active:
            raise ValueError('Import cycle: ' + ' -> '.join(active + [iri]))
        if iri in done:
            return
        if iri not in modules:
            raise ValueError(f'Unresolved ontology IRI: {iri}')
        active.append(iri)
        for dep in modules[iri]['imports']:
            visit(dep)
        active.pop()
        done.add(iri)
        order.append(iri)
    for iri in sorted(set(roots)):
        visit(iri)
    return [{'iri': iri, **modules[iri]} for iri in order]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--select', action='append', default=[], metavar='IRI')
    args = parser.parse_args()
    modules = inventory(args.repo)
    plan(modules, modules)  # audit all local imports, including disconnected cycles
    heads = sorted(set(modules) - {d for m in modules.values() for d in m['imports']})
    result = {'heads': heads, 'modules': modules} if not args.select else {
        'selected': sorted(set(args.select)), 'load_order': plan(modules, args.select)}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
