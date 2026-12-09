from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF
from scripts.validate_causality import E, validate, graph_structure, intervened_edges
ROOT=Path(__file__).resolve().parents[1]
F=Namespace(str(E)+'fixture/causality/')
def fixture(): return Graph().parse(ROOT/'tests/fixtures/causality_positive.ttl')

@pytest.mark.parametrize('n,t',[(F.g,E.CausalGraph),(F.obs,E.CausalQuery),(F.u,E.UncertaintyDescription)])
def test_untyped_record_cannot_bypass_validation(n,t):
    g=fixture(); g.remove((n,RDF.type,t)); assert any(str(n) in error for error in validate(g))

def test_model_local_edges_and_intervention():
    g=fixture(); other=F.other
    g.add((other,RDF.type,E.CausalGraph)); g.add((other,E.graphProfile,E.AcyclicGraphProfile))
    for v in (F.x,F.y,F.z): g.add((other,E.graphVariable,v))
    g.add((other,E.graphEdge,F.zx))
    assert validate(g)==[]
    assert graph_structure(g,other)[1]=={(F.z,F.x)}
    before=set(g)
    assert intervened_edges(g,other,[F.a])==set()
    assert graph_structure(g,F.g)[1]=={(F.z,F.x),(F.z,F.y),(F.x,F.y)}
    assert set(g)==before

def test_observation_does_not_become_intervention():
    g=fixture(); g.add((F.obs,E.queryIntervention,F.a)); assert validate(g)

def test_conflicting_intervention_assignments():
    g=fixture(); g.add((F.act,E.queryIntervention,F.b)); assert validate(g)
