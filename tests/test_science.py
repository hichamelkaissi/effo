from pathlib import Path
import sys
import pytest
from rdflib import Graph, Namespace, RDF, OWL
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_science import E, validate, ProvenanceError
F=Namespace(str(E)+'fixture/science/')
def graph(): return Graph().parse(ROOT/'tests/fixtures/science_positive.ttl')
def test_science():
    g=graph(); before=set(g); validate(g); assert set(g)==before
    assert set(g.subjects(E.specifiesModel,F.model))=={F.spec1,F.spec2}
    assert set(g.subjects(E.roleContent,F.p))=={F.role1,F.role2}
    assert (F.spec1,OWL.sameAs,F.spec2) not in g
@pytest.mark.parametrize('n,p',[(F.spec1,E.specifiesModel),(F.application,E.usesSpecification),(F.result,E.resultContent),(F.comparison,E.comparisonCondition),(F.comparison,E.comparisonAssertion),(F.contribution,E.contributionSource),(F.role1,E.roleContext)])
def test_missing(n,p):
    g=graph(); g.remove((n,p,None))
    with pytest.raises(ProvenanceError): validate(g)
@pytest.mark.parametrize('n,p,v',[(F.spec1,E.specifiesModel,F.spec1),(F.application,E.usesSpecification,F.model),(F.role1,E.roleContext,F.model),(F.comparison,E.comparisonTarget,F.spec1),(F.comparison,E.comparisonKind,F.unknown),(F.role1,E.scientificRole,F.unknown)])
def test_invalid(n,p,v):
    g=graph(); g.set((n,p,v))
    with pytest.raises(ProvenanceError): validate(g)
@pytest.mark.parametrize('negative',[False,True])
def test_shapes(negative):
    pyshacl=pytest.importorskip('pyshacl'); g=graph()
    if negative: g.remove((F.spec1,E.specifiesModel,None))
    ok,_,_=pyshacl.validate(g,shacl_graph=Graph().parse(ROOT/'constraints/science.ttl'))
    assert ok is not negative
