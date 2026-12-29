"""Stage 2 controls: exact roles are not interchangeable with broader edges."""
import pytest
from rdflib import Graph, RDF, URIRef, Literal
from scripts import active_constraint_profiles as profiles
from scripts import effo_migrate

E = profiles.E
S, O, R, D = map(URIRef, ("urn:s", "urn:o", "urn:r", "urn:d"))
OLD = E.retiredTestRole

@pytest.fixture
def registry(monkeypatch):
    monkeypatch.setattr(effo_migrate, "mappings", lambda: {
        OLD: {"status": "record-only", "designator": str(D)}})

def test_exact_role_is_transient_and_requires_current_record(registry):
    g = Graph()
    for triple in [(R, RDF.type, E.QualifiedRelationRecord),
                   (R, E.qualifiedRelationSubject, S),
                   (R, E.qualifiedRelationObject, O),
                   (R, E.qualifiedRelationDesignator, D),
                   (D, E.predicateIRI, Literal(str(OLD)))]:
        g.add(triple)
    assert (S, OLD, O) in profiles.exact_role_view(g)
    assert (S, OLD, O) not in g
    g.remove((R, RDF.type, E.QualifiedRelationRecord))
    assert (S, OLD, O) not in profiles.exact_role_view(g)

def test_retired_direct_assertion_rejected(registry):
    g = Graph()
    g.add((S, OLD, O))
    with pytest.raises(ValueError, match="retired direct"):
        profiles.exact_role_view(g)

def test_retired_path_and_query_detected(registry):
    sh = profiles.SH
    g = Graph()
    g.bind("e", E)
    g.add((R, sh.path, OLD))
    assert profiles.retired_roles(g, Graph()) == [str(OLD)]
    g.remove((R, sh.path, OLD))
    g.add((R, sh.select, Literal("SELECT ?this WHERE { ?this e:retiredTestRole ?o }")))
    assert profiles.retired_roles(g, Graph()) == [str(OLD)]


def test_repository_profile_inventory_covers_audited_roles():
    entries = list(profiles.inventory())
    assert len(entries) == 180
    affected = [e for e in entries if e["retired_roles"]]
    assert len(affected) == 140
    assert len({r for e in affected for r in e["retired_roles"]}) == 1246
    assert sum(e["advanced"] for e in entries) == 26


def test_custom_target_positive_and_negative():
    from pyshacl import validate
    shapes = Graph().parse(data="""
        @prefix sh: <http://www.w3.org/ns/shacl#> .
        @prefix ex: <urn:focus:> .
        ex:Shape a sh:NodeShape ;
          sh:target [ a sh:SPARQLTarget ;
                      sh:select "SELECT ?this WHERE { ?this a <urn:focus:Record> }" ] ;
          sh:property [ sh:path ex:required ; sh:minCount 1 ] .
    """, format="turtle")
    graph = Graph().parse(data="<urn:focus:item> a <urn:focus:Record> .", format="turtle")
    assert any("urn:focus:item" in nodes for nodes in profiles.focus_nodes(shapes, graph).values())
    assert not validate(graph, shacl_graph=shapes, advanced=True)[0]
    graph.add((URIRef("urn:focus:item"), URIRef("urn:focus:required"), Literal("present")))
    assert validate(graph, shacl_graph=shapes, advanced=True)[0]
