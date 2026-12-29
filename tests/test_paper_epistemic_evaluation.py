"""Matched reviewed-graph contrasts for CQ6 and CQ7."""
import pytest
from rdflib import Graph, Namespace, RDF, Literal
from scripts.faithfulness import assess, reporting, F
from scripts.question_xray import audit, E

N = Namespace("urn:paper-evaluation:")

@pytest.mark.parametrize("verdict,mode,expected", [
    (F.faithful,None,"faithful"),
    (F.unfaithful,F.distortion,"unfaithful"),
    (F.unfaithful,F.addition,"unfaithful"),
    (F.unfaithful,F.omission,"unfaithful"),
])
def test_encoding_contrast(verdict,mode,expected):
    g=Graph()
    for p,o in [(RDF.type,E.FaithfulnessAssessment),(E.assessmentTarget,N.rendering),
                (E.assessmentReference,N.source),(E.epistemicContext,N.context),
                (E.assessmentConclusion,verdict),(E.assessmentMethod,N.method),
                (E.hasEvidence,N.evidence)]:
        g.add((N.review,p,o))
    for triple in [(N.method, RDF.type, E.AssessmentMethod), (N.evidence, RDF.type, E.EvidenceItem),
                   (N.review, E.assessor, N.method), (N.review, E.assessmentKind, E.EpistemicEvaluation)]:
        g.add(triple)
    if mode is not None:
        g.add((N.review,E.assessmentFailureMode,mode))
    assert assess(g,N.rendering,N.source,N.context)["status"] == expected
    assert assess(g,N.rendering,N.other,N.context)["status"] == "unassessed"

@pytest.mark.parametrize("omitted,absent,matched,expected", [
    ([],[],True,"faithful"),
    (["population"],[],True,"unfaithful"),
    ([],["population"],True,"unassessed"),
    ([],[],False,"unassessed"),
])
def test_reporting_contrast(omitted,absent,matched,expected):
    assert reporting(omitted,absent,matched)["status"] == expected

@pytest.mark.parametrize("role,decision,use,expected", [
    ("presupposition","allow-as-observed","observation","well-posed"),
    ("presupposition","unresolved","observation","hold"),
    ("presupposition","blocked-for-application","model","hold"),
    ("presupposition","allow-as-attributed","attribution","hold"),
    ("hypothetical","unresolved","observation","conditional"),
    ("assumption","unresolved","observation","conditional"),
])
def test_question_contrast(role,decision,use,expected):
    q="What explains the increase in systemic risk?"
    g=Graph()
    for s,p,o in [(N.q,RDF.type,E.QuestionRecord),(N.q,E.questionText,Literal(q)),
                  (N.q,E.representationProposition,N.prop),(N.prop,RDF.type,E.Proposition),
                  (N.context,RDF.type,E.EpistemicEvaluationContext),
                  (N.review,RDF.type,E.QuestionAssessment),(N.review,E.assessmentTarget,N.q),
                  (N.review,E.epistemicContext,N.context),(N.review,E.assessmentMethod,N.method),
                  (N.method,RDF.type,E.AssessmentMethod),(N.review,E.hasEvidence,N.evidence),
                  (N.evidence,RDF.type,E.EvidenceItem)]:
        g.add((s,p,o))
    for triple in [(N.review, E.assessor, N.method), (N.review, E.assessmentKind, E.EpistemicEvaluation),
                   (N.review, E.assessmentConclusion, E.Supports)]:
        g.add(triple)
    review=dict(record=str(N.review),original=q,coverage="reviewed",commitments=[
        dict(role=role,origin="inferred",proposition=str(N.prop),
             gate=dict(use=use,scope=str(N.context),record=str(N.ground)))])
    # Isolate question policy from the gate; not an end-to-end evidence test.
    result=audit(g,N.q,N.context,q,review,lambda *a,**kw: {"decision":decision})
    assert result["disposition"] == expected
    assert result["original"] == q
