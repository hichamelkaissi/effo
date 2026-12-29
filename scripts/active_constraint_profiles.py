"""Edition-aware validation: never silently apply retired paths to active data."""
from pathlib import Path
import re
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, BNode, Literal
from pyshacl import validate

ROOT = Path(__file__).resolve().parents[1]
SH = Namespace("http://www.w3.org/ns/shacl#")
E = Namespace("https://w3id.org/effo/")

def retired_roles(shapes, schema):
    from scripts.effo_migrate import mappings
    retired = {p for p, row in mappings().items() if row["status"] != "keep"
               and (p, RDF.type, OWL.ObjectProperty) not in schema
               and (p, RDF.type, OWL.DatatypeProperty) not in schema}
    positions = {SH.path, SH.inversePath, SH.targetSubjectsOf, SH.targetObjectsOf,
                 SH.equals, SH.disjoint, SH.lessThan, SH.lessThanOrEquals, RDF.first}
    found = {o for _, p, o in shapes if p in positions and o in retired}
    for _, p, body in shapes:
        if p in {SH.select, SH.ask, SH.construct}:
            query = str(body)
            prefixes = dict(shapes.namespaces())
            for bundle in shapes.objects(_, SH.prefixes):
                for declaration in shapes.objects(bundle, SH.declare):
                    prefixes[str(shapes.value(declaration, SH.prefix))] = str(shapes.value(declaration, SH.namespace))
            prefixes.update(re.findall(r"(?i)PREFIX\s+([\w-]*)\s*:\s*<([^>]+)>", query))
            for role in retired:
                local = str(role).removeprefix(str(E))
                if "<" + str(role) + ">" in query or any(
                    str(ns) == str(E) and re.search(r"(?<![\w:/])" + re.escape(prefix) + ":" + re.escape(local) + r"(?![\w-])", query)
                    for prefix, ns in prefixes.items()):
                    found.add(role)
    return sorted(map(str, found))

def inventory(schema=None):
    if schema is None:
        schema = Graph().parse(ROOT / "effo-complete.ttl")
    for path in sorted((ROOT / "constraints").rglob("*.ttl")):
        shapes = Graph().parse(path)
        roles = retired_roles(shapes, schema)
        yield {"path": path.relative_to(ROOT).as_posix(),
               "mode": "legacy-view-required" if roles else "native",
               "retired_roles": roles, "advanced": bool(list(shapes.objects(None, SH.target)))}

def validate_native(graph, paths):
    schema = Graph().parse(ROOT / "effo-complete.ttl")
    shapes = Graph()
    for path in paths:
        part = Graph().parse(ROOT / path)
        roles = retired_roles(part, schema)
        if roles:
            raise ValueError(f"{path} requires an exact legacy-role view: {roles}")
        shapes += part
    ok, _, report = validate(graph, shacl_graph=shapes, ont_graph=schema,
                             inference="rdfs", advanced=True)
    return {"conforms": bool(ok), "report": str(report)}

def exact_role_view(graph):
    """Reconstruct only live, registry-backed exact roles; never replay stale ledgers."""
    from scripts.effo_migrate import mappings
    registry = mappings()
    retired = {p for p, row in registry.items() if row["status"] != "keep"}
    if set(graph.predicates()) & retired:
        raise ValueError("Active graph contains retired direct predicates")
    view = Graph() + graph
    def one(node, predicate):
        values = set(graph.objects(node, predicate))
        if len(values) != 1:
            raise ValueError(f"Expected one {predicate} on {node}")
        return next(iter(values))
    for record in graph.subjects(RDF.type, E.QualifiedRelationRecord):
        subject = one(record, E.qualifiedRelationSubject)
        obj = one(record, E.qualifiedRelationObject)
        designator = one(record, E.qualifiedRelationDesignator)
        role = URIRef(str(one(designator, E.predicateIRI)))
        if role not in retired or not isinstance(subject, (URIRef, BNode)) or not isinstance(obj, (URIRef, BNode)):
            raise ValueError(f"Invalid exact role record {record}")
        if str(designator) != registry[role]["designator"]:
            raise ValueError(f"Registry designator mismatch: {record}")
        view.add((subject, role, obj))
    return view


def validate_compatibility(graph, paths):
    """Validate an explicitly selected compatibility profile, not a native profile."""
    schema = Graph().parse(ROOT / "effo-complete.ttl")
    view = exact_role_view(graph)
    shapes = Graph()
    for path in paths:
        part = Graph().parse(ROOT / path)
        for prefix, namespace in part.namespaces():
            shapes.bind(prefix, namespace)
        shapes += part
    ok, _, report = validate(view, shacl_graph=shapes, ont_graph=schema,
                             inference="rdfs", advanced=True)
    return {"conforms": bool(ok), "report": str(report),
            "mode": "exact-role-compatibility", "projection_ledger_used": False}


if __name__ == "__main__":
    import json
    print(json.dumps(list(inventory()), indent=2))
