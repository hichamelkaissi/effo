"""Edition-aware validation: never silently apply retired paths to active data."""
from pathlib import Path
import re
from rdflib import Graph, Namespace, RDF, OWL, URIRef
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

if __name__ == "__main__":
    import json
    print(json.dumps(list(inventory()), indent=2))
