"""Matched evidence encoding contrasts through the production gate."""
import pytest
from rdflib import Graph, Namespace, RDF
from scripts.epistemic_gate import decide
from scripts.faithfulness import E, F

N = Namespace("urn:effo:paper:evidence:")

@pytest.mark.parametrize("verdict,context,expected", [
    ("faithful", N.context, "allow-as-observed"),
    ("unfaithful", N.context, "unresolved"),
    ("unfaithful", N.other, "allow-as-observed"),
])
def test_observation_evidence_fidelity(verdict, context, expected):
    g = Graph()
    for t in [
        (N.record,RDF.type,E.ScientificRoleAssignment),
        (N.record,E.scientificRole,E.ObservationRole),
        (N.record,E.roleContext,N.context),
        (N.record,E.roleContent,N.prop),
        (N.record,E.hasEvidence,N.item),
        (N.item,RDF.type,E.EvidenceItem),
        (N.item,E.evidenceSource,N.source),
        (N.source,RDF.type,E.SourceVersion),
        (N.review,RDF.type,E.FaithfulnessAssessment),
        (N.review,E.assessmentTarget,N.item),
        (N.review,E.assessmentReference,N.source),
        (N.review,E.epistemicContext,context),
        (N.review,E.assessmentConclusion,F[verdict]),
        (N.review,E.assessmentMethod,N.method),
        (N.review,E.hasEvidence,N.reviewEvidence),
        (N.reviewEvidence,RDF.type,E.EvidenceItem),
        (N.method,RDF.type,E.AssessmentMethod),
        (N.review,E.assessor,N.method),
        (N.review,E.assessmentKind,E.EpistemicEvaluation),
    ]:
        g.add(t)
    if verdict == "unfaithful":
        g.add((N.review,E.assessmentFailureMode,F.distortion))
    result = decide(g,"observation",N.prop,N.context,N.record,explain=True)
    assert result["decision"] == expected
    assert result["evidence_faithfulness"][str(N.item)]["status"] == (verdict if context == N.context else "unassessed")
    g.remove((N.review,None,None))
    assert decide(g,"observation",N.prop,N.context,N.record)["decision"] == "allow-as-observed"
