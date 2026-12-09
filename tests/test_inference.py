from scripts.release_inventory import foundation_paths
from pathlib import Path
from fractions import Fraction
import pytest
from rdflib import Graph, Namespace, Literal, XSD
from scripts.validate_inference import E, validate, expectation, variance, event_probability
ROOT=Path(__file__).resolve().parents[1]; F=Namespace(str(E)+'fixture/inference/')
def fixture(): return Graph().parse(ROOT/'tests/fixtures/inference_positive.ttl')
def test_positive(): assert validate(fixture())==[]
def test_expectation(): assert expectation(fixture(),F.r)==Fraction(3,2)
def test_variance(): assert variance(fixture(),F.r)==Fraction(3,4)
def test_event(): assert event_probability(fixture(),F.s,[F.a,F.a])==Fraction(1,4)
def test_unknown_event():
    with pytest.raises(ValueError): event_probability(fixture(),F.s,[F.unknown])
@pytest.mark.parametrize('node,prop,value',[(F.pa,E.massNumber,Literal('0.5',datatype=XSD.decimal)),(F.pa,E.massNumber,Literal('-0.1',datatype=XSD.decimal)),(F.pb,E.massOutcome,F.a),(F.vb,E.assignedOutcome,F.a),(F.opt,E.optimisationDirection,E.unknown),(F.opt,E.decisionSymbol,F.unknown),(F.proc,E.inferenceMethod,E.unknown),(F.estimate,E.estimateProcedure,F.unknown),(F.opt,E.objectiveExpression,F.unknown)])
def test_invalid(node,prop,value):
    g=fixture(); g.set((node,prop,value)); assert validate(g)
@pytest.mark.parametrize('node,prop',[(F.s,E.atomicMass),(F.r,E.outcomeAssignment),(F.opt,E.decisionSymbol),(F.proc,E.inferenceDataset)])
def test_missing(node,prop):
    g=fixture(); g.remove((node,prop,None)); assert validate(g)
@pytest.mark.parametrize('negative',[False,True])
def test_shacl(negative):
    pyshacl=pytest.importorskip('pyshacl'); g=fixture()
    for p in foundation_paths(ROOT): g.parse(p)
    if negative:g.remove((F.pa,E.massNumber,None))
    conforms,_,_=pyshacl.validate(g,shacl_graph=Graph().parse(ROOT/'constraints/inference.ttl'),inference='rdfs'); assert conforms is not negative
