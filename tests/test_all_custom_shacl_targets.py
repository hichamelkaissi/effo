"""Exercise every actual custom target reference with positive and negative data."""
import re
from rdflib import Graph, RDF, URIRef, Literal, Namespace
from pyshacl import validate
from scripts import active_constraint_profiles as p

SH = p.SH
REQUIRES = URIRef("http://purl.org/dc/terms/requires")
OTHER = URIRef("urn:target-test:other")
MARKER = URIRef("urn:target-test:required")

def test_all_custom_target_references():
    definitions = set()
    references = files = 0
    for path in sorted((p.ROOT / "constraints").rglob("*.ttl")):
        shapes = Graph().parse(path)
        pairs = list(shapes.subject_objects(SH.target))
        if not pairs:
            continue
        files += 1
        for shape, target in pairs:
            references += 1
            query = str(shapes.value(target, SH.select, any=False))
            assert (target, RDF.type, SH.SPARQLTarget) in shapes
            definitions.add((str(target), query))
            # All current targets use explicit dcterms:requires profile membership.
            iris = set(map(URIRef, re.findall(r"<([^>]+)>", query))) - {REQUIRES}
            assert iris and str(REQUIRES) in query, (path, target)
            graph = Graph()
            expected = set()
            for i, iri in enumerate(sorted(iris)):
                node = URIRef(f"urn:target-test:positive:{i}")
                graph.add((node, REQUIRES, iri))
                expected.add(node)
            graph.add((OTHER, REQUIRES, URIRef("urn:target-test:unrelated-profile")))
            actual = {row.asdict()["this"] for row in graph.query(query, initNs=p.query_prefixes(shapes,target))}
            assert actual == expected, (path, target)
            # Keep the actual target, isolate a sentinel constraint to verify
            # that the SHACL engine really invokes it on precisely those nodes.
            isolated = Graph()
            isolated.add((shape,RDF.type,SH.NodeShape))
            isolated.add((shape,SH.target,target))
            isolated += shapes.triples((target,None,None))
            prop = URIRef("urn:target-test:property")
            isolated.add((shape,SH.property,prop))
            isolated.add((prop,SH.path,MARKER))
            isolated.add((prop,SH.minCount,Literal(1)))
            ok, report, _ = validate(graph,shacl_graph=isolated,advanced=True)
            assert not ok, (path,target)
            assert set(report.objects(None,SH.focusNode)) == expected, (path,target)
            for node in expected:
                graph.add((node,MARKER,Literal(True)))
            assert validate(graph,shacl_graph=isolated,advanced=True)[0], (path,target)
    assert files == 26
    assert references == 97
    assert len(definitions) >= 30
