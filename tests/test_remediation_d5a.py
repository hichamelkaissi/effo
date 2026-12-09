"""Adversarial explicit-record tests; no logical entailment claims."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, Literal, XSD
from scripts.validate_provenance import E, validate as provenance, ProvenanceError
from scripts.validate_causality import validate as causality
from scripts.validate_expressions import parse
from scripts.validate_temporal import TemporalError
ROOT=Path(__file__).resolve().parents[1]
F=Namespace(str(E)+'fixture/provenance/')
C=Namespace(str(E)+'fixture/')
K=Namespace(str(E)+'fixture/causality/')
D=Namespace(str(E)+'fixture/d5a/')

def records():
    g=Graph()
    for name in ('context_positive','temporal_positive','provenance_positive'):
        g+=parse(ROOT/f'tests/fixtures/{name}.ttl')
    return g

def causal(): return parse(ROOT/'tests/fixtures/causality_positive.ttl')

def test_incomplete_candidate_not_promoted():
    g=records(); g.add((D.candidate,RDF.type,E.AssertionRecord)); g.add((D.candidate,E.reviewStatus,E.Candidate))
    before=set(g); provenance(g); assert set(g)==before
    assert not list(g.objects(D.candidate,E.hasProvenance))
    g.set((D.candidate,E.reviewStatus,E.Approved))
    with pytest.raises(ProvenanceError): provenance(g)

@pytest.mark.parametrize('predicate,value',[(E.stance,D.invalid),(E.assertsContent,D.missing),(E.recordingTime,D.missing),(E.reviewStatus,D.invalid)])
def test_candidate_supplied_invalid_field(predicate,value):
    g=records(); g.set((F.a4,predicate,value))
    with pytest.raises((ProvenanceError,TemporalError)): provenance(g)

@pytest.mark.parametrize('predicate,value',[(E.stance,E.Reported),(E.assertsContent,C.prop),(E.reviewStatus,E.Candidate)])
def test_untyped_assertion_discovered(predicate,value):
    g=records(); g.add((D.untyped,predicate,value))
    with pytest.raises(ProvenanceError,match='expected explicit'): provenance(g)

def test_candidate_multiple_stances():
    g=records(); g.add((F.a4,E.stance,E.Denied))
    with pytest.raises(ProvenanceError,match='cardinality'): provenance(g)

@pytest.mark.parametrize('predicate,value',[(E.sourceLocator,Literal('p. 1')),(E.originalAct,F.act),(E.assessmentKind,E.EpistemicEvaluation),(E.assessmentConclusion,E.Supports),(E.scientificRole,E.AssumptionRole),(E.contributorRole,E.Author),(E.methodVersion,Literal('1')),(E.evidenceSource,F.s1),(E.sourceIdentifier,Literal('id'))])
def test_untyped_linked_record_discovered(predicate,value):
    g=records(); g.add((D.untyped,predicate,value))
    with pytest.raises(ProvenanceError,match='expected explicit'): provenance(g)

@pytest.mark.parametrize('kind,predicate',[(E.ContributorAssignment,E.contributor),(E.AssertionAct,E.assertingAgent),(E.EvidenceItem,E.evidenceSource),(E.AssessmentMethod,E.methodVersion),(E.DerivationActivity,E.inputAssertion),(E.ExtractionActivity,E.activityMethod),(E.AssessmentScale,E.scaleUnit)])
def test_disconnected_malformed_provenance_record(kind,predicate):
    g=records(); g.add((D.bad,RDF.type,kind))
    with pytest.raises(ProvenanceError): provenance(g)
    assert not list(g.objects(D.bad,predicate))

@pytest.mark.parametrize('kind,fields',[(E.CausalEdge,((E.edgeCause,K.x),(E.edgeEffect,K.y))), (E.InterventionAssignment,((E.assignmentVariable,K.x),(E.assignmentNumber,Literal('1.0',datatype=XSD.decimal))))])
@pytest.mark.parametrize('typed',[False,True])
def test_orphan_causal_record(kind,fields,typed):
    g=causal()
    if typed: g.add((D.orphan,RDF.type,kind))
    for p,o in fields: g.add((D.orphan,p,o))
    before=set(g); assert any(str(D.orphan) in err for err in causality(g)); assert set(g)==before

def test_shared_causal_assignment_permitted():
    g=causal(); assert len(set(g.subjects(E.queryIntervention,K.a)))==2; assert causality(g)==[]

@pytest.mark.parametrize('case',['positive','bad_stance','untyped','bad_target'])
def test_shacl_assertion_fields(case):
    pyshacl=pytest.importorskip('pyshacl'); g=records()
    if case=='bad_stance': g.set((F.a4,E.stance,D.invalid))
    if case=='untyped': g.add((D.untyped,E.stance,E.Reported))
    if case=='bad_target': g.set((F.a4,E.assertsContent,D.missing))
    conforms,_,_=pyshacl.validate(g,shacl_graph=parse(ROOT/'constraints/provenance.ttl'))
    assert conforms is (case=='positive')

@pytest.mark.parametrize('case',['positive','edge','assignment'])
def test_shacl_causal_anchors(case):
    pyshacl=pytest.importorskip('pyshacl'); g=causal()
    if case=='edge': g.remove((K.g,E.graphEdge,K.xy))
    if case=='assignment': g.remove((K.cf,E.queryObservation,K.b))
    conforms,_,_=pyshacl.validate(g,shacl_graph=parse(ROOT/'constraints/causality.ttl'))
    assert conforms is (case=='positive')
