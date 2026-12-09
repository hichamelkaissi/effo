from scripts.release_inventory import foundation_paths
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF
from scripts.validate_causality import E, validate, graph_structure, intervened_edges
ROOT=Path(__file__).resolve().parents[1]; F=Namespace(str(E)+'fixture/causality/')
def fixture(): return Graph().parse(ROOT/'tests/fixtures/causality_positive.ttl')
def test_positive(): assert validate(fixture())==[]
def test_surgery():
    g=fixture(); before=set(g); assert intervened_edges(g,F.g,[F.a])=={(F.z,F.y),(F.x,F.y)}; assert set(g)==before
@pytest.mark.parametrize('n,p,v',[(F.g,E.graphProfile,E.unknown),(F.xy,E.edgeEffect,F.x),(F.xy,E.edgeCause,F.unknown),(F.act,E.queryMode,E.ObservationalQuery),(F.obs,E.queryMode,E.InterventionalQuery),(F.cf,E.queryOutcome,F.unknown),(F.a,E.assignmentVariable,F.unknown),(F.u,E.uncertaintyKind,E.ExtractionConfidence)])
def test_invalid(n,p,v):
    g=fixture(); g.set((n,p,v)); assert validate(g)
def cycle(g):
    g.add((F.g,E.graphEdge,F.yz)); g.add((F.yz,RDF.type,E.CausalEdge)); g.add((F.yz,E.edgeCause,F.y)); g.add((F.yz,E.edgeEffect,F.z))
def test_cycle():
    g=fixture(); cycle(g); assert validate(g)
def test_feedback():
    g=fixture(); cycle(g); g.set((F.g,E.graphProfile,E.FeedbackGraphProfile)); assert validate(g)==[]
    with pytest.raises(ValueError): intervened_edges(g,F.g,[F.a])
def test_no_world_causal_triples():
    g=fixture(); assert not list(g.triples((F.z,None,F.y))); assert not list(g.triples((F.x,None,F.y)))
@pytest.mark.parametrize('negative',[False,True])
def test_shacl(negative):
    pyshacl=pytest.importorskip('pyshacl'); g=fixture()
    for p in foundation_paths(ROOT): g.parse(p)
    if negative:g.remove((F.g,E.graphProfile,None))
    conforms,_,_=pyshacl.validate(g,shacl_graph=Graph().parse(ROOT/'constraints/causality.ttl'),inference='rdfs'); assert conforms is not negative
