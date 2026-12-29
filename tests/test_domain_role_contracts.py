"""Repository-wide domain compatibility regression, using actual property constraints.

This tests individual property contracts in isolation; full-domain fixtures and
custom target semantics are separate coverage requirements.
"""
import pytest
from rdflib import Graph, RDF, URIRef, Literal
from pyshacl import validate
from scripts import active_constraint_profiles as p
from scripts import effo_migrate as m

SH = p.SH
E = p.E
S = URIRef("urn:domain:subject")
O = URIRef("urn:domain:object")

ENTRIES = [e for e in p.inventory() if e["retired_roles"]]

@pytest.fixture(params=ENTRIES, ids=[e["path"] for e in ENTRIES])
def entries(request):
    return [request.param]


def test_domain_inventory_coverage():
    assert len(ENTRIES) == 140
    assert len({role for e in ENTRIES for role in e["retired_roles"]}) == 1246

def test_all_domain_role_paths(entries):
    registry = m.mappings()
    covered = set()
    for entry in entries:
        shapes = Graph().parse(p.ROOT / entry["path"])
        roles = set(map(URIRef, entry["retired_roles"]))
        for role in roles:
            # Exercise the exact role using the real registry and a live record.
            active = Graph()
            record = URIRef("urn:domain:record")
            designator = URIRef(registry[role]["designator"])
            for triple in [(record,RDF.type,E.QualifiedRelationRecord),
                           (record,E.qualifiedRelationSubject,S),
                           (record,E.qualifiedRelationObject,O),
                           (record,E.qualifiedRelationDesignator,designator),
                           (designator,E.predicateIRI,Literal(str(role)))]:
                active.add(triple)
            view = p.exact_role_view(active)
            assert (S,role,O) in view, (entry["path"],role)
            # Use actual minimum-count property constraints where available.
            for prop in shapes.subjects(SH.path, role):
                minimum = shapes.value(prop, SH.minCount)
                if minimum is None or int(minimum) != 1:
                    continue
                isolated = Graph()
                node = URIRef("urn:domain:shape")
                isolated.add((node,RDF.type,SH.NodeShape))
                isolated.add((node,SH.targetNode,S))
                isolated.add((node,SH.property,prop))
                for predicate in (SH.path,SH.minCount):
                    isolated += shapes.triples((prop,predicate,None))
                assert validate(view,shacl_graph=isolated,advanced=True)[0], (entry["path"],role)
                assert not validate(active,shacl_graph=isolated,advanced=True)[0], (entry["path"],role)
            covered.add((entry["path"],role))
    assert covered == {(e["path"], URIRef(role)) for e in entries for role in e["retired_roles"]}


def test_domain_endpoint_and_cardinality_contracts(entries):
    registry = m.mappings()
    exercised = {"class": 0, "maxCount": 0}
    for entry in entries:
        shapes = Graph().parse(p.ROOT / entry["path"])
        for role in map(URIRef, entry["retired_roles"]):
            for prop in shapes.subjects(SH.path, role):
                for kind in ("class", "maxCount"):
                    values = list(shapes.objects(prop, SH[kind]))
                    if not values:
                        continue
                    isolated = Graph()
                    node = URIRef("urn:domain:shape")
                    for triple in [(node,RDF.type,SH.NodeShape),(node,SH.targetNode,S),
                                   (node,SH.property,prop),(prop,SH.path,role)]:
                        isolated.add(triple)
                    for value in values:
                        isolated.add((prop,SH[kind],value))
                    designator = URIRef(registry[role]["designator"])
                    def data(n, typed):
                        active = Graph()
                        for i in range(n):
                            obj = URIRef(f"urn:domain:object:{i}")
                            record = URIRef(f"urn:domain:record:{i}")
                            for triple in [(record,RDF.type,E.QualifiedRelationRecord),
                                           (record,E.qualifiedRelationSubject,S),
                                           (record,E.qualifiedRelationObject,obj),
                                           (record,E.qualifiedRelationDesignator,designator),
                                           (designator,E.predicateIRI,Literal(str(role)))]:
                                active.add(triple)
                            if typed:
                                for cls in values:
                                    active.add((obj,RDF.type,cls))
                        return p.exact_role_view(active)
                    if kind == "class":
                        positive, negative = data(1,True), data(1,False)
                    else:
                        maximum = min(map(int,values))
                        positive, negative = data(maximum,False), data(maximum+1,False)
                    assert validate(positive,shacl_graph=isolated,advanced=True)[0], (entry["path"],role,kind)
                    assert not validate(negative,shacl_graph=isolated,advanced=True)[0], (entry["path"],role,kind)
                    exercised[kind] += 1
    # Some files contain only SPARQL or non-cardinality contracts.
    expected = {"class": 0, "maxCount": 0}
    for entry in entries:
        shapes = Graph().parse(p.ROOT / entry["path"])
        for role in map(URIRef, entry["retired_roles"]):
            for prop in shapes.subjects(SH.path, role):
                for kind in expected:
                    expected[kind] += bool(list(shapes.objects(prop, SH[kind])))
    assert exercised == expected
