from pathlib import Path
import sys
import pytest
from rdflib import Namespace, Literal, XSD, Graph
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_provenance import E, validate, ProvenanceError
from validate_expressions import parse
F=Namespace(str(E)+'fixture/provenance/')
C=Namespace(str(E)+'fixture/')
def graph():
    g=Graph()
    for name in ('context_positive','temporal_positive','provenance_positive'):
        g+=parse(ROOT/f'tests/fixtures/{name}.ttl')
    return g

def test_independent_records():
    g=graph(); old=set(g)
    assert validate(g)=={F.eval1,F.eval2,F.eval3}
    assert set(g)==old
    assert set(g.subjects(E.assessmentTarget,F.a1))=={F.eval1,F.eval2}
    assert set(g.subjects(E.roleContent,C.prop))=={F.role1,F.role2}
    assert set(g.objects(F.s1,E.hasContributor))=={F.credit1,F.credit2}
    assert (C.BankA,C.hasRating,C.AAA) not in g

@pytest.mark.parametrize('node,pred',[(F.p1,E.sourceLocator),(F.p1,E.sourceVersion),(F.a1,E.sourceProfile),(F.a1,E.recordingTime),(F.derive,E.inputAssertion),(F.method,E.methodVersion),(F.eval1,E.assessor),(F.eval1,E.hasEvidence),(F.eval3,E.assessmentScale),(F.scale,E.scaleUnit)])
def test_missing(node,pred):
    g=graph(); g.remove((node,pred,None))
    with pytest.raises(ProvenanceError): validate(g)

@pytest.mark.parametrize('node,pred,value',[(F.eval3,E.assessmentValue,Literal('1.1',datatype=XSD.decimal)),(F.eval3,E.assessmentTarget,F.s1),(F.p1,E.sourceLocator,Literal(' ')),(F.derive,E.inputAssertion,F.a3)])
def test_invalid(node,pred,value):
    g=graph(); g.set((node,pred,value))
    with pytest.raises(ProvenanceError): validate(g)

def test_candidate_missing_anchor_allowed():
    g=graph(); g.set((F.a1,E.reviewStatus,E.Candidate)); g.remove((F.p1,E.sourceLocator,None)); validate(g)

@pytest.mark.parametrize('negative',[False,True])
def test_shacl_provenance(negative):
    pyshacl=pytest.importorskip('pyshacl'); g=graph()
    if negative: g.remove((F.p1,E.sourceLocator,None))
    conforms,_,_=pyshacl.validate(g,shacl_graph=parse(ROOT/'constraints/provenance.ttl'))
    assert conforms is (not negative)

def test_original_attribution_independent_of_extraction():
    g=graph(); validate(g)
    assert set(g.objects(F.act,E.assertingAgent))=={F.author1}
    assert set(g.objects(F.p1,E.originalAct))==set(g.objects(F.p4,E.originalAct))=={F.act}
    assert set(g.objects(F.p1,E.extractionActivity))!={F.extract2}
    assert (F.a5,E.sourceProfile,E.Direct) in g
    g.remove((F.act,E.assertingAgent,None))
    with pytest.raises(ProvenanceError): validate(g)

def test_same_projection_distinct_assessments():
    g=graph(); clone=F.evalCopy
    for p,o in list(g.predicate_objects(F.eval1)): g.add((clone,p,o))
    assert validate(g)=={F.eval1,F.eval2,F.eval3,clone}

def test_untyped_linked_provenance_rejected():
    g=graph(); from rdflib import RDF
    g.remove((F.p1,RDF.type,E.ProvenanceRecord))
    with pytest.raises(ProvenanceError): validate(g)
