"""Controlled perturbations of the published markup replication, not new empirical estimates."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, URIRef, Literal
from scripts.epistemic_gate import decide
from scripts.question_xray import audit, E
from scripts.faithfulness import F
from scripts.answer_xray import audit as answer_audit

X = Namespace("urn:effo-paper:markups:")
N = Namespace("urn:effo:paper:markup-extension:")
SOURCE = URIRef("https://doi.org/10.1093/qje/qjz041")
CASE = Path(__file__).resolve().parents[1] / "replication/standalone-paper/case.ttl"

@pytest.mark.parametrize("verdict,expected", [("faithful","release"),("unfaithful","hold")])
def test_published_markup_encoding(verdict, expected):
    g = Graph().parse(CASE)
    for p,o in [(RDF.type,E.FaithfulnessAssessment),(E.assessmentTarget,X.levelA),
                (E.assessmentReference,SOURCE),(E.epistemicContext,SOURCE),
                (E.assessmentConclusion,F[verdict]),(E.assessmentMethod,N.method),
                (E.hasEvidence,N.evidence)]:
        g.add((N.review,p,o))
    for triple in [(N.method, RDF.type, E.AssessmentMethod), (N.evidence, RDF.type, E.EvidenceItem),
                   (N.review, E.assessor, N.method), (N.review, E.assessmentKind, E.EpistemicEvaluation)]:
        g.add(triple)
    g.add((X.levelA, E.reviewStatus, E.Approved))
    if verdict == "unfaithful":
        g.add((N.review,E.assessmentFailureMode,F.distortion))
    reading = dict(use="attribution",record=str(X.levelA),scope=str(SOURCE),
                   proposition=str(X.usLevel),qualifiers=[["scope","De Loecker and colleagues report"]],
                   clause="an average American markup of 1.61 in 2016.")
    report = answer_audit(g,"De Loecker and colleagues report an average American markup of 1.61 in 2016.",[reading],[])
    assert report["decision"] == expected
    assert report["spans"][0]["reporting_faithfulness"]["status"] == "faithful"
    g.remove((N.review,None,None))
    assert decide(g,"attribution",X.usLevel,SOURCE,X.levelA)["decision"] == "allow-as-attributed"

@pytest.mark.parametrize("role,expected", [("presupposition","hold"),("hypothetical","conditional")])
def test_published_markup_question(role,expected):
    g = Graph().parse(CASE)
    q = "What explains the conflicting estimates of the same markup level?"
    for t in [(N.q,RDF.type,E.QuestionRecord),(N.q,E.questionText,Literal(q)),
              (N.q,E.representationProposition,X.levelsConflict),(X.levelsConflict,RDF.type,E.Proposition),
              (N.context,RDF.type,E.EpistemicEvaluationContext),(N.review,RDF.type,E.QuestionAssessment),
              (N.review,E.assessmentTarget,N.q),(N.review,E.epistemicContext,N.context),
              (N.review,E.assessmentMethod,N.method),(N.method,RDF.type,E.AssessmentMethod),
              (N.review,E.hasEvidence,N.evidence),(N.evidence,RDF.type,E.EvidenceItem)]:
        g.add(t)
    for triple in [(N.review, E.assessor, N.method), (N.review, E.assessmentKind, E.EpistemicEvaluation),
                   (N.review, E.assessmentConclusion, E.Supports)]:
        g.add(triple)
    g.add((X.review, RDF.type, E.EpistemicEvaluationContext))
    g.set((N.review, E.epistemicContext, X.review))
    review = dict(record=str(N.review),original=q,coverage="reviewed",commitments=[
        dict(role=role,origin="inferred",proposition=str(X.levelsConflict),
             gate=dict(use="contradiction",scope=str(X.review),record=str(X.levelComparison)))])
    result = audit(g,N.q,X.review,q,review,decide)
    assert result["disposition"] == expected
    assert result["original"] == q
    if role == "presupposition":
        gate = result["findings"][0]["gate"]
        assert gate["decision"] == "unresolved"
        assert gate["meaning_reviews"][0]["outcome"] == "different"
