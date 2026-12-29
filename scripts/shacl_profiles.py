"""Validate a single data graph against native, exact-role or historical SHACL."""
import argparse
from functools import cache
import json
from pathlib import Path
import re

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, URIRef

from scripts.effo_migrate import (
    AUTHORING_LEDGER, METADATA_GRAPH, ROOT, exact_edges, graph_at, legacy_view, read_data, require_active_data,
    retired_predicates,
)
from scripts.general_consolidation_source import materialise

SH = Namespace("http://www.w3.org/ns/shacl#")
NATIVE = "native"
EXACT = "exact-role"
HISTORICAL = "historical"
# Include SPARQL property paths, comparisons and targets. String literals and
# comments in the query are skipped before looking for vocabulary references.
TOKENS = re.compile(
    r'\"\"\"[\s\S]*?\"\"\"|\x27\x27\x27[\s\S]*?\x27\x27\x27'
    r'|\"(?:[^\\"\n]|\\.)*\"|\x27(?:[^\\\x27\n]|\\.)*\x27'
    r'|<[^<>\s]*>|\#[^\n]*|(?<![\w?:$])[\w-]*:[\w-]*'
)
PREFIX = re.compile(r"(?i)\bPREFIX\s+([\w-]*):\s*<([^<>\s]+)>")
QUERY_TERMS = (SH.select, SH.ask, SH.construct)


def references(graph):
    """Collect registered retired IRIs occurring as RDF terms or in queries."""
    retired = retired_predicates()
    found = {term for triple in graph for term in triple if term in retired}
    for subject, predicate, query in graph:
        if predicate not in QUERY_TERMS:
            continue
        namespaces = {str(prefix): str(namespace) for prefix, namespace in graph.namespaces()}
        for declarations in graph.objects(subject, SH.prefixes):
            for declaration in graph.objects(declarations, SH.declare):
                namespaces[str(graph.value(declaration, SH.prefix))] = str(graph.value(declaration, SH.namespace))
        namespaces.update(PREFIX.findall(str(query)))
        for match in TOKENS.finditer(str(query)):
            token = match.group()
            if token.startswith("<"):
                term = URIRef(token[1:-1])
            elif token[0] not in "'\"#" and ":" in token:
                prefix, local = token.split(":", 1)
                term = URIRef(namespaces[prefix] + local) if prefix in namespaces else None
            else:
                continue
            if term in retired:
                found.add(term)
    return found


@cache
def shape_template(path):
    return Graph().parse(path, format="turtle")


def merged_shapes(paths):
    shapes = Graph()
    for path in paths:
        source = shape_template(path.resolve())
        for prefix, namespace in source.namespaces():
            shapes.bind(prefix, namespace)
        shapes += source
    return shapes


@cache
def active_schema(root):
    return Graph().parse(root / "effo-complete.ttl", format="turtle")


def validate_profile(dataset, shapes, profile, *, graph_id=None, root=ROOT, historical_schema=None):
    """Return the pySHACL triple for one named graph or the default graph."""
    if profile not in {NATIVE, EXACT, HISTORICAL}:
        raise ValueError(f"Unknown validation profile: {profile}")
    if graph_id in {METADATA_GRAPH, AUTHORING_LEDGER}:
        raise ValueError("Migration metadata cannot be validated as authoring data")
    for target in set(shapes.objects(None, SH.target)):
        queries = set(shapes.objects(target, SH.select))
        if (target, RDF.type, SH.SPARQLTarget) not in shapes or len(queries) != 1 or not all(
            isinstance(query, Literal) and str(query).strip() for query in queries
        ):
            raise ValueError(f"Missing or ambiguous SPARQL target definition: {target}")
    if graph_id is None or graph_id == dataset.default_graph.identifier:
        graph = dataset.default_graph
    else:
        graph = next((item for item in dataset.graphs() if item.identifier == graph_id), None)
        if graph is None:
            raise ValueError(f"Named graph does not exist: {graph_id}")
    if set(graph.subjects(RDF.type, OWL.Ontology)) or any(graph.triples((None, OWL.imports, None))):
        raise ValueError("Provide instance data separately from the ontology edition")
    if profile == HISTORICAL:
        if historical_schema is None:
            raise ValueError("Supply the schema from the pinned historical release")
        schema = historical_schema
    else:
        dependencies = references(shapes)
        if profile == NATIVE and dependencies:
            raise ValueError("Native shapes use retired roles: " + ", ".join(sorted(map(str, dependencies))))
        schema = active_schema(root)
        if profile == EXACT:
            exact = legacy_view(dataset)
            graph = graph_at(exact, graph.identifier)
        else:
            require_active_data(dataset)
            exact_edges(dataset)  # Check registered identities without injecting any projected edges.
    return validate(graph, shacl_graph=shapes, ont_graph=schema, inference="none", advanced=True)


def inventory(root=ROOT):
    files = sorted((root / "constraints").rglob("*.ttl"))
    roles_by_file = {}
    definitions, target_references, target_files = set(), set(), set()
    for path in files:
        graph = shape_template(path)
        name = path.relative_to(root).as_posix()
        roles = references(graph)
        if roles:
            roles_by_file[name] = sorted(map(str, roles))
        for target in graph.subjects(RDF.type, SH.SPARQLTarget):
            definitions.add(str(target))
        for shape, target in graph.subject_objects(SH.target):
            target_files.add(name)
            target_references.add((name, str(shape), str(target)))
    return {
        "constraint_files": len(files),
        "files_with_retired_roles": len(roles_by_file),
        "retired_roles": len(set().union(*map(set, roles_by_file.values()))),
        "roles_by_file": roles_by_file,
        "custom_target_definitions": sorted(definitions),
        "custom_target_references": sorted(target_references),
        "custom_target_files": sorted(target_files),
        "undefined_custom_targets": sorted({target for _, _, target in target_references} - definitions),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inventory")
    run = commands.add_parser("validate")
    run.add_argument("profile", choices=(NATIVE, EXACT, HISTORICAL))
    run.add_argument("data", type=Path)
    run.add_argument("shapes", type=Path, nargs="+", help="Shape files, relative to the selected edition")
    run.add_argument("--graph", type=URIRef)
    run.add_argument("--report", type=Path)
    run.add_argument("--legacy-tree", type=Path, help="Directory to populate with the pinned legacy Git tree")
    args = parser.parse_args()
    try:
        if args.command == "inventory":
            print(json.dumps(inventory(), indent=2))
            return 0
        from scripts.effo_migrate import catalog, read_schema
        schema = None
        root = ROOT
        if args.profile == HISTORICAL:
            if args.legacy_tree is None:
                parser.error("historical validation requires --legacy-tree")
            root = materialise(args.legacy_tree)
            schema = read_schema([catalog()["entry_points"]["legacy"]], "legacy")
        paths = [(root / path).resolve() for path in args.shapes]
        if any(not path.is_relative_to(root.resolve()) for path in paths):
            parser.error("Shape files must come from the selected edition")
        data = read_data(args.data)
        conforms, report, detail = validate_profile(
            data, merged_shapes(paths), args.profile, graph_id=args.graph, historical_schema=schema,
        )
        if args.report:
            report.serialize(destination=args.report, format="turtle")
        print(detail)
        return 0 if conforms else 1
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
