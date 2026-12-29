"""Controlled perturbations of the existing source-linked risk case."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, Literal, URIRef
from scripts.epistemic_gate import decide
from scripts.question_xray import audit, E
from scripts.faithfulness import F

X = Namespace("urn:effo-paper:risk:")
N = Namespace("urn:effo:paper:risk-extension:")
CASE = Path(__file__).resolve().parents[1] / "replication/standalone-paper/risk_case.ttl"
SOURCE = URIRef("https://doi.org/10.1016/j.jfineco.2026.104311")

@pytest.mark.parametrize("verdict,expected", [("faithful","allow-as-association"),("unfaithful","unresolved")])
def test_supplier_evidence_fidelity(verdict, expected):
    g = Graph().parse(CASE)
    assert (X.jEvidence,E.evidenceSource,SOURCE) in g
    for p,o in [(RDF.type,E.FaithfulnessAssessment),(E.assessmentTarget,X.jEvidence),
                (E.assessmentReference,SOURCE),(E.epistemicContext,X.jStudyContext),
                (E.assessmentConclusion,F[verdict]),(E.assessmentMethod,N.method),
                (E.hasEvidence,N.evidence)]:
        g.add((N.review,p,o))
    for triple in [(N.method, RDF.type, E.AssessmentMethod), (N.evidence, RDF.type, E.EvidenceItem),
                   (N.review, E.assessor, N.method), (N.review, E.assessmentKind, E.EpistemicEvaluation)]:
        g.add(triple)
    if verdict == "unfaithful":
        g.add((N.review,E.assessmentFailureMode,F.distortion))
    result = decide(g,"association",X.receivablesCashChange,X.jStudyContext,X.jAssociation,explain=True)
    assert result["decision"] == expected
    assert result["evidence_faithfulness"][str(X.jEvidence)]["status"] == verdict
    assert decide(g,"model",X.leastRepaymentRange,X.gModelContext,X.gApplication)["decision"] == "unresolved"
    for premise in (X.gA1, X.gA2):
        g.add((premise, E.hasScopeContext, X.gModelContext))
    assert decide(g,"model",X.leastRepaymentRange,X.gModelContext,X.gApplication)["decision"] == "allow-conditionally"
    assert decide(g,"transfer",X.bankEmpiricalDeferral,X.bankTargetContext,X.crossTransfer)["decision"] == "unresolved"

@pytest.mark.parametrize("role,expected", [("presupposition","hold"),("hypothetical","conditional")])
def test_bank_transfer_question(role, expected):
    g = Graph().parse(CASE)
    q = "What explains the strategic deferral of affordable interbank payments confirmed by supplier estimates?"
    for t in [(N.q,RDF.type,E.QuestionRecord),(N.q,E.questionText,Literal(q)),
              (N.q,E.representationProposition,X.bankEmpiricalDeferral),
              (X.bankEmpiricalDeferral,RDF.type,E.Proposition),
              (N.context,RDF.type,E.EpistemicEvaluationContext),
              (N.review,RDF.type,E.QuestionAssessment),(N.review,E.assessmentTarget,N.q),
              (N.review,E.epistemicContext,N.context),(N.review,E.assessmentMethod,N.method),
              (N.method,RDF.type,E.AssessmentMethod),(N.review,E.hasEvidence,N.evidence),
              (N.evidence,RDF.type,E.EvidenceItem)]:
        g.add(t)
    for triple in [(N.review, E.assessor, N.method), (N.review, E.assessmentKind, E.EpistemicEvaluation),
                   (N.review, E.assessmentConclusion, E.Supports)]:
        g.add(triple)
    review = dict(record=str(N.review),original=q,coverage="reviewed",commitments=[
        dict(role=role,origin="inferred",proposition=str(X.bankEmpiricalDeferral),
             gate=dict(use="transfer",scope=str(X.bankTargetContext),record=str(X.crossTransfer)))])
    result = audit(g,N.q,N.context,q,review,decide)
    assert result["disposition"] == expected
    assert result["original"] == q
    if role == "presupposition":
        assert result["findings"][0]["gate"]["decision"] == "unresolved"
