"""Offline module discovery and selective OWL import planning; no graph mutation."""
import argparse
import json
from pathlib import Path
from rdflib import Graph, RDF, OWL, URIRef
from xml.etree import ElementTree as XML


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


def write_catalogue(root, modules, output):
    """Write a local XML catalogue relative to the repository root."""
    root = root.resolve()
    output = output.resolve()
    if output.parent != root:
        raise ValueError("The catalogue must be next to effo-complete.ttl")
    paths = {iri: item["path"] for iri, item in modules.items()}
    documents = list(paths.values())
    if (root / "effo-complete.ttl").is_file():
        documents.append("effo-complete.ttl")
    versions = {}
    for path in documents:
        graph = Graph().parse(root / path)
        for document in graph.subjects(RDF.type, OWL.Ontology):
            if str(document) in paths and paths[str(document)] != path:
                raise ValueError(f"Conflicting ontology identifier: {document}")
            paths[str(document)] = path
            for version in graph.objects(document, OWL.versionIRI):
                if not isinstance(version, URIRef) or (str(version) in versions and versions[str(version)] != path):
                    raise ValueError(f"Invalid or conflicting ontology version: {version}")
                versions[str(version)] = path
    namespace = "urn:oasis:names:tc:entity:xmlns:xml:catalog"
    XML.register_namespace("", namespace)
    catalogue = XML.Element(f"{{{namespace}}}catalog", {"prefer": "system"})
    for identifier, path in sorted(paths.items()):
        XML.SubElement(catalogue, f"{{{namespace}}}uri", {"name": identifier, "uri": path})
    for version, path in sorted(versions.items()):
        if version in paths:
            if paths[version] != path:
                raise ValueError(f"Ontology version shadows another module: {version}")
        else:
            XML.SubElement(catalogue, f"{{{namespace}}}uri", {"name": version, "uri": path})
    XML.indent(catalogue)
    XML.ElementTree(catalogue).write(output, encoding="UTF-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--select', action='append', default=[], metavar='IRI')
    parser.add_argument('--catalogue', type=Path, help='Write a local XML catalogue in the repository root')
    args = parser.parse_args()
    modules = inventory(args.repo)
    plan(modules, modules)  # audit all local imports, including disconnected cycles
    if args.catalogue:
        write_catalogue(args.repo, modules, args.catalogue)
    heads = sorted(set(modules) - {d for m in modules.values() for d in m['imports']})
    result = {'heads': heads, 'modules': modules} if not args.select else {
        'selected': sorted(set(args.select)), 'load_order': plan(modules, args.select)}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
