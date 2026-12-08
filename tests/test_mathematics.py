from pathlib import Path
import pytest
from rdflib import Graph, Namespace, Literal, RDF, XSD
from scripts.validate_mathematics import E, validate, expression_key
ROOT=Path(__file__).resolve().parents[1]
F=Namespace('https://w3id.org/effo/fixture/math/')
def fixture():return Graph().parse(ROOT/'tests/fixtures/mathematics_positive.ttl')
def test_valid():assert validate(fixture())==[]
def test_alpha_renaming():
    g=fixture(); k=expression_key(g,F.r); g.set((F.x,E.symbolGlyph,Literal('y'))); assert expression_key(g,F.r)==k
    for s,p,o in list(g):
        if F.x in (s,o):g.remove((s,p,o));g.add((F.y if s==F.x else s,p,F.y if o==F.x else o))
    assert expression_key(g,F.r)==k
@pytest.mark.parametrize('s,p,o',[(F.x,E.symbolScope,F.ctx),(F.x,E.mathSort,E.BooleanSort),(F.q,E.mathBody,F.q),(F.q,E.mathOperator,E.Add),(F.eq,E.mathOperator,E.NotMath),(F.v,E.mathSymbol,F.unknown),(F.eq,E.mathArguments,RDF.nil),(F.r,E.mathExpressionRole,E.unknown),(F.fn,E.mathDomain,F.ctx),(F.note,E.notationFor,F.q)])
def test_invalid(s,p,o):
    g=fixture();g.set((s,p,o));assert validate(g)
def test_escaped_symbol():
    g=fixture();g.set((F.r,E.mathRoot,F.eq));assert validate(g)
def test_extra_field():
    g=fixture();g.add((F.v,E.mathNumber,Literal('1',datatype=XSD.decimal)));assert validate(g)
def test_list_cycle():
    g=fixture();head=g.value(F.eq,E.mathArguments);g.set((head,RDF.rest,head));assert validate(g)
def test_free_identity():
    g=fixture();g.set((F.r,E.mathRoot,F.eq));g.set((F.x,E.symbolScope,F.ctx));g.add((F.r,E.mathFreeSymbol,F.x));a=expression_key(g,F.r)
    for s,p,o in list(g.triples((F.x,None,None))):g.add((F.y,p,o))
    g.remove((F.r,E.mathFreeSymbol,F.x));g.add((F.r,E.mathFreeSymbol,F.y));g.set((F.v,E.mathSymbol,F.y));assert expression_key(g,F.r)!=a
@pytest.mark.parametrize('negative',[False,True])
def test_shacl(negative):
    engine=pytest.importorskip('pyshacl');g=fixture()
    if negative:g.remove((F.r,E.mathRoot,None))
    assert engine.validate(g,shacl_graph=Graph().parse(ROOT/'constraints/mathematics.ttl'))[0] is not negative
