"""Controlled pipeline contrasts using real production entry points."""
import pytest
from rdflib import Graph, Namespace, RDF, Literal
from scripts.epistemic_gate import decide
from scripts.answer_xray import audit as answer_audit
from scripts.question_xray import audit as question_audit, E
from scripts.faithfulness import F

N = Namespace("urn:effo:paper:pipeline:")

@pytest.mark.parametrize("encoding,qualified,expected", [
    ("faithful", True, "release"),
    ("faithful", False, "hold"),
    ("unfaithful", True, "hold"),
    ("unassessed", True, "release"),
])
def test_payroll_attribution_pipeline(encoding, qualified, expected):
    g = Graph()
    q = "What explains unequal pay for equivalent work?"
    triples = [
        (N.q,RDF.type,E.QuestionRecord),(N.q,E.questionText,Literal(q)),
        (N.q,E.representationProposition,N.equivalent),(N.equivalent,RDF.type,E.Proposition),
        (N.context,RDF.type,E.EpistemicEvaluationContext),
        (N.qreview,RDF.type,E.QuestionAssessment),(N.qreview,E.assessmentTarget,N.q),
        (N.qreview,E.epistemicContext,N.context),(N.qreview,E.assessmentMethod,N.method),
        (N.method,RDF.type,E.AssessmentMethod),(N.qreview,E.hasEvidence,N.evidence),
        (N.evidence,RDF.type,E.EvidenceItem),
        (N.assertion,RDF.type,E.AssertionRecord),(N.assertion,E.assertsContent,N.pay),
        (N.pay,RDF.type,E.Proposition),(N.assertion,E.hasProvenance,N.provenance),
        (N.provenance,RDF.type,E.ProvenanceRecord),(N.provenance,E.sourceVersion,N.source),
        (N.source,RDF.type,E.SourceVersion),
    ]
    triples.extend([
        (N.qreview, E.assessor, N.method), (N.qreview, E.assessmentKind, E.EpistemicEvaluation),
        (N.qreview, E.assessmentConclusion, E.Supports), (N.assertion, E.reviewStatus, E.Approved),
    ])
    for triple in triples:
        g.add(triple)
    review = dict(record=str(N.qreview),original=q,coverage="reviewed",commitments=[
        dict(role="presupposition",origin="inferred",proposition=str(N.equivalent),
             gate=dict(use="attribution",scope=str(N.source),record=str(N.assertion)))])
    question = question_audit(g,N.q,N.context,q,review,decide)
    assert question["disposition"] == "hold"
    assert question["findings"][0]["gate"]["decision"] == "unresolved"
    if encoding != "unassessed":
        for p,o in [(RDF.type,E.FaithfulnessAssessment),(E.assessmentTarget,N.assertion),
                    (E.assessmentReference,N.source),(E.epistemicContext,N.source),
                    (E.assessmentConclusion,F[encoding]),(E.assessmentMethod,N.method),
                    (E.hasEvidence,N.evidence),(E.assessor,N.method),(E.assessmentKind,E.EpistemicEvaluation)]:
            g.add((N.freview,p,o))
        if encoding == "unfaithful":
            g.add((N.freview,E.assessmentFailureMode,F.distortion))
    reading = dict(clause="mean salary was 10% lower.",use="attribution",
                   proposition=str(N.pay),scope=str(N.source),record=str(N.assertion),
                   qualifiers=[["scope","According to the study within recorded job titles"]])
    wording = ("According to the study within recorded job titles mean salary was 10% lower."
               if qualified else "Mean salary was 10% lower.")
    report = answer_audit(g,wording,[reading],links=[])
    assert report["decision"] == expected
    span = report["spans"][0]
    assert span["gate"]["encoding_faithfulness"]["status"] == encoding
    assert span["reporting_faithfulness"]["status"] == ("faithful" if qualified else "unfaithful")
    # Projection ablation: remove only the encoding review. The source attribution
    # becomes available again; the unsupported question remains held.
    g.remove((N.freview,None,None))
    assert decide(g,"attribution",N.pay,N.source,N.assertion)["decision"] == "allow-as-attributed"
