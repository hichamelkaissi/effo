from scripts.release_inventory import foundation_paths
from pathlib import Path
from fractions import Fraction
import pytest
from rdflib import Graph, Namespace, Literal, XSD
from scripts.validate_quantities import E, validate, convert, add
ROOT=Path(__file__).resolve().parents[1]
F=Namespace(str(E)+'fixture/')
def fixture(): return Graph().parse(ROOT/'tests/fixtures/quantities_positive.ttl')
def test_positive(): assert validate(fixture())==[]
@pytest.mark.parametrize('node,unit,expected',[(F.prob,E.PureRatio,Fraction(1,40)),(F.spread,E.Percent,Fraction(1,4)),(F.duration,E.Second,75),(F.gbp,E.GBP,Fraction(401,4))])
def test_conversion(node,unit,expected): assert convert(fixture(),node,unit)==expected
@pytest.mark.parametrize('a,b,unit',[(F.gbp,F.usd,E.GBP),(F.gbp,F.prob,E.GBP),(F.prob,F.spread,E.Percent),(F.prob,F.prob,E.Percent)])
def test_incompatible(a,b,unit):
    with pytest.raises(ValueError): add(fixture(),a,b,unit)
def test_add(): assert add(fixture(),F.gbp,F.gbp,E.GBP)==Fraction(401,2)
def test_fx():
    with pytest.raises(ValueError): convert(fixture(),F.gbp,E.USD)
@pytest.mark.parametrize('node,value',[(F.prob,'101'),(F.duration,'-1'),(F.prob,'NaN')])
def test_invalid_values(node,value):
    g=fixture(); g.set((node,E.quantityNumber,Literal(value,datatype=XSD.decimal,normalize=False))); assert validate(g)
def test_missing():
    g=fixture(); g.remove((F.gbp,E.quantityUnit,None)); assert validate(g)
def test_wrong_unit():
    g=fixture(); g.set((F.prob,E.quantityUnit,E.GBP)); assert validate(g)
@pytest.mark.parametrize('negative',[False,True])
def test_shacl(negative):
    pyshacl=pytest.importorskip('pyshacl'); g=fixture()
    for path in foundation_paths(ROOT): g.parse(path)
    if negative: g.remove((F.gbp,E.quantityNumber,None))
    conforms,_,_=pyshacl.validate(g,shacl_graph=Graph().parse(ROOT/'constraints/quantities.ttl'),inference='rdfs'); assert conforms is not negative
