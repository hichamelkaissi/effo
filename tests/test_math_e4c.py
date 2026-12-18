from pathlib import Path
from fractions import Fraction
import pytest
from rdflib import Graph, Namespace, RDF, Literal, XSD
from scripts.validate_mathematics import E, validate as math_validate, decimal_value, expression_key
from scripts.validate_inference import validate as inference_validate, expectation, variance
from scripts.validate_quantities import add, convert

ROOT = Path(__file__).resolve().parents[1]
M = Namespace(str(E)+'fixture/math/')
I = Namespace(str(E)+'fixture/inference/')
Q = Namespace(str(E)+'fixture/')

def fixture(name):
    return Graph().parse(ROOT/'tests/fixtures'/f'{name}_positive.ttl')

@pytest.mark.parametrize('node,cls', [(M.r,E.MathematicalExpressionRecord),(M.fn,E.MathematicalFunction),(M.note,E.MathematicalNotation)])
def test_math_record_missing_type(node,cls):
    g=fixture('mathematics'); g.remove((node,RDF.type,cls))
    before=set(g); assert math_validate(g); assert set(g)==before

@pytest.mark.parametrize('field,value', [(E.mathematicalExpressionRecordContext,M.ctx),(E.mathematicalExpressionRecordRole,E.IdentityRole),(E.mathematicalExpressionRecordFreeSymbol,M.x),(E.mathematicalFunctionDomain,M.reals),(E.notationText,Literal('x'))])
def test_disconnected_math_field(field,value):
    g=fixture('mathematics'); g.add((M.orphan,field,value)); assert math_validate(g)

@pytest.mark.parametrize('node,cls', [(I.opt,E.OptimisationProblem),(I.s,E.FiniteProbabilitySpace),(I.r,E.FiniteRandomVariable),(I.proc,E.StatisticalInference),(I.estimate,E.StatisticalEstimate)])
def test_inference_missing_type(node,cls):
    g=fixture('inference'); g.remove((node,RDF.type,cls)); assert inference_validate(g)

@pytest.mark.parametrize('text',['1e-1','NaN','INF','1_0',' 0.1','1,2'])
def test_decimal_lexical_rejection(text):
    with pytest.raises(ValueError): decimal_value(Literal(text,datatype=XSD.decimal,normalize=False))

@pytest.mark.parametrize('text,expected',[('0.000000000000000000000000000001',Fraction(1,10**30)),('-0.25',Fraction(-1,4)),('+1.20',Fraction(6,5))])
def test_exact_decimal(text,expected):
    assert Fraction(decimal_value(Literal(text,datatype=XSD.decimal,normalize=False)))==expected

def test_inference_decimal_lexical_rejection():
    g=fixture('inference'); g.set((I.pa,E.massNumber,Literal('2.5e-1',datatype=XSD.decimal,normalize=False)))
    assert inference_validate(g)
    with pytest.raises(ValueError): expectation(g,I.r)

def test_expression_decimal_lexical_rejection():
    g=fixture('mathematics'); g.add((M.num,RDF.type,E.MathematicalExpression)); g.add((M.num,E.mathematicalExpressionConstructor,E.NumberNode)); g.add((M.num,E.mathematicalExpressionNumber,Literal('1e2',datatype=XSD.decimal,normalize=False))); g.set((M.r,E.mathematicalExpressionRecordRoot,M.num)); g.set((M.r,E.mathematicalExpressionRecordRole,E.GeneralExpressionRole))
    with pytest.raises(ValueError,match='decimal'): expression_key(g,M.r)

def test_exact_finite_moments():
    g=fixture('inference'); before=set(g)
    assert expectation(g,I.r)==Fraction(3,2) and variance(g,I.r)==Fraction(3,4)
    assert set(g)==before

def test_quantity_boundaries():
    g=fixture('quantities'); assert convert(g,Q.spread,E.Percent)==Fraction(1,4)
    with pytest.raises(ValueError): add(g,Q.gbp,Q.usd,E.GBP)
    with pytest.raises(ValueError): add(g,Q.prob,Q.spread,E.Percent)
