"""Domain regression: actual game-theory profile, not a synthetic replacement shape."""
import pytest
from rdflib import Graph, RDF, URIRef, Literal
from pyshacl import validate
from scripts import active_constraint_profiles as p
from scripts import effo_migrate as m

E = p.E
G, M, P, C = map(URIRef, ("urn:game:g", "urn:game:m", "urn:game:p", "urn:game:c"))
PATH = "constraints/domains/game-theory/game-theory.ttl"

def original():
    graph = Graph()
    for triple in [(G,RDF.type,E.GameSpecification),
                   (M,RDF.type,E.ModelSpecification),
                   (P,RDF.type,E.GameParticipantAttribution),
                   (C,RDF.type,E.Proposition),
                   (G,E.gameSpecificationModel,M),
                   (G,E.gameSpecificationParticipant,P),
                   (G,E.gameSpecificationClaim,C),
                   (P,E.gameParticipantAttributionModel,M)]:
        graph.add(triple)
    return graph

def migrated(graph):
    active = Graph()
    registry = m.mappings()
    for i,(s,pred,o) in enumerate(graph):
        if pred not in registry or registry[pred]["status"] == "keep":
            active.add((s,pred,o))
            continue
        record = URIRef(f"urn:game:relation:{i}")
        designator = URIRef(registry[pred]["designator"])
        for triple in [(record,RDF.type,E.QualifiedRelationRecord),
                       (record,E.qualifiedRelationSubject,s),
                       (record,E.qualifiedRelationObject,o),
                       (record,E.qualifiedRelationDesignator,designator),
                       (designator,E.predicateIRI,Literal(str(pred)))]:
            active.add(triple)
    return active

@pytest.mark.parametrize("missing", [None,E.gameSpecificationModel,
                                    E.gameSpecificationParticipant,E.gameSpecificationClaim,
                                    E.gameParticipantAttributionModel])
def test_game_profile_migrated_required_roles(missing):
    graph = original()
    if missing is not None:
        graph.remove((None,missing,None))
    shapes = Graph().parse(p.ROOT / PATH)
    p.bind_query_prefixes(shapes)
    active = migrated(graph)
    view = p.exact_role_view(active)
    assert set(graph) <= set(view)
    assert not any(pred in set(active.predicates()) for pred in
                   (E.gameSpecificationModel,E.gameSpecificationParticipant,E.gameSpecificationClaim))
    # Use the same active schema on both sides to isolate representation changes.
    schema = Graph().parse(p.ROOT / "effo-complete.ttl")
    before = validate(graph, shacl_graph=shapes, ont_graph=schema,
                      inference="rdfs", advanced=True)[0]
    after = validate(view, shacl_graph=shapes, ont_graph=schema,
                     inference="rdfs", advanced=True)[0]
    assert before == after == (missing is None)
