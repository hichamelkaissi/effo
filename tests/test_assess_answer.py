"""End-to-end release controls over deliberately synthetic reviewed data."""
from copy import deepcopy

import pytest
from rdflib import BNode, Graph, Literal, Namespace, RDF

from scripts.assess_answer import assess_answer, snapshot_id
from scripts.faithfulness import E, F

X = Namespace("urn:effo:test:integrated:")
QUESTION = "What can be said about lending in the modelled period?"
CONDITION = "If liquidity remains fixed,"
CLAIM = "according to the report, lending fell."
VALID = CONDITION + " " + CLAIM
UNKNOWN = "Loan losses caused the decline."


def assessment(graph, record, cls, target, conclusion):
    for p, o in [(RDF.type, cls), (E.assessmentTarget, target), (E.epistemicContext, X.context),
                 (E.assessmentConclusion, conclusion), (E.assessmentMethod, X.method),
                 (E.assessmentKind, E.EpistemicEvaluation), (E.assessor, X.reviewer), (E.hasEvidence, X.evidence)]:
        graph.add((record, p, o))


@pytest.fixture
def data():
    graph = Graph()
    for triple in [
        (X.question, RDF.type, E.QuestionRecord), (X.question, E.questionText, Literal(QUESTION)),
        (X.question, E.representationProposition, X.condition), (X.condition, RDF.type, E.Proposition),
        (X.context, RDF.type, E.EpistemicEvaluationContext), (X.method, RDF.type, E.AssessmentMethod),
        (X.evidence, RDF.type, E.EvidenceItem), (X.assertion, RDF.type, E.AssertionRecord),
        (X.assertion, E.assertsContent, X.claim), (X.assertion, E.reviewStatus, E.Approved),
        (X.assertion, E.hasProvenance, X.provenance), (X.provenance, RDF.type, E.ProvenanceRecord),
        (X.provenance, E.sourceVersion, X.source), (X.source, RDF.type, E.SourceVersion),
        (X.encoding, E.assessmentReference, X.source),
    ]:
        graph.add(triple)
    assessment(graph, X.framing, E.QuestionAssessment, X.question, E.Supports)
    assessment(graph, X.encoding, E.FaithfulnessAssessment, X.assertion, F.faithful)
    return graph


class Reviewer:
    """Test-only reviewer with explicit, independently specified readings."""
    def __init__(self):
        self.calls = []

    def review(self, graph, binding, question_text, answer):
        self.calls.append((binding, answer))
        assert snapshot_id(graph) == binding["snapshot"]
        condition = "question-condition:" + str(X.condition)
        return {
            "binding": binding, "coverage": "complete", "links": [],
            "question": {"record": str(X.framing), "original": question_text, "coverage": "reviewed",
                         "answerability": "answerable", "commitments": [
                             {"role": "assumption", "origin": "explicit", "proposition": str(X.condition)},
                         ]},
            "readings": [{"use": "attribution", "record": str(X.assertion), "scope": str(X.source),
                          "proposition": str(X.claim), "clause": "lending fell.",
                          "qualifiers": [[condition, CONDITION], ["scope", "according to the report,"]],
                          "qualification_meanings": {condition: str(X.condition), "scope": str(X.source)}}],
        }


def pipeline(graph, answer, reviewer=None, **options):
    return assess_answer(graph, X.question, X.context, QUESTION, answer, reviewer=reviewer or Reviewer(), **options)


def test_release_requires_exact_warranted_conditional_wording(data):
    assert pipeline(data, VALID)["decision"] == "release"
    assert pipeline(data, CLAIM.capitalize())["decision"] == "hold"
    assert pipeline(data, UNKNOWN)["decision"] == "hold"
    data.set((X.assertion, E.reviewStatus, E.Candidate))
    assert pipeline(data, VALID)["spans"][0]["gate"]["decision"] == "held-for-review"
    data.set((X.assertion, E.reviewStatus, E.Rejected))
    assert pipeline(data, VALID)["spans"][0]["gate"]["decision"] == "blocked-rejected"
    data.remove((X.assertion, E.reviewStatus, None))
    assert pipeline(data, VALID)["spans"][0]["gate"]["decision"] == "unresolved"


def test_missing_fidelity_does_not_grant_autonomous_release(data):
    data.remove((X.encoding, None, None))
    report = pipeline(data, VALID)
    assert report["decision"] == "hold"
    assert report["spans"][0]["gate"]["encoding_faithfulness"]["status"] == "unassessed"


def test_revision_runs_fresh_review_and_excludes_dependent_inferences(data):
    reviewer = Reviewer()
    text = VALID + " " + UNKNOWN + " Therefore, " + VALID
    output = pipeline(data, text, reviewer, revise=True)
    assert output["decision"] == "hold"
    assert [span["status"] for span in output["spans"]] == ["supported", "unassessed", "hold"]
    assert output["revision"]["answer"] == VALID
    assert output["revision"]["assessment"]["decision"] == "release"
    assert [answer for _, answer in reviewer.calls] == [text, VALID]
    assert reviewer.calls[0][0]["answer_sha256"] != reviewer.calls[1][0]["answer_sha256"]


def test_reviews_are_bound_to_exact_text_and_snapshot(data):
    class StaleReviewer(Reviewer):
        def review(self, graph, binding, question_text, answer):
            if not hasattr(self, "old"):
                self.old = super().review(graph, binding, question_text, answer)
            return deepcopy(self.old)

    reviewer = StaleReviewer()
    assert pipeline(data, VALID, reviewer)["decision"] == "release"
    assert pipeline(data, VALID + " ", reviewer)["decision"] == "hold"
    data.add((X.assertion, X.note, Literal("a changed snapshot")))
    assert pipeline(data, VALID, reviewer)["decision"] == "hold"


def test_blank_node_ids_do_not_change_snapshot_id():
    a, b = Graph(), Graph()
    a.add((X.assertion, X.detail, BNode("example-a")))
    b.add((X.assertion, X.detail, BNode("example-b")))
    assert snapshot_id(a) == snapshot_id(b)
