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

@pytest.fixture(scope="module")
def entries():
    return [e for e in p.inventory() if e["retired_roles"]]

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
    assert len(entries) == 140
    assert len({role for _,role in covered}) == 1246
