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


def test_incomplete_review_is_not_reported_as_absent(data):
    data.remove((X.encoding, E.assessmentReference, None))
    report = pipeline(data, VALID)
    assert report["decision"] == "hold"
    assert report["spans"][0]["gate"]["encoding_faithfulness"]["status"] == "unresolved"


def test_declared_source_cannot_be_overridden_by_matching_provenance(data):
    data.add((X.differentSource, RDF.type, E.SourceVersion))
    data.add((X.assertion, E.representationSource, X.differentSource))
    report = pipeline(data, VALID)
    assert report["decision"] == "hold"
    assert "conflicts with the recorded attribution" in report["spans"][0]["gate"]["reason"]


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


def test_unicode_literal_separators_are_retained_in_snapshot_identity():
    first, second = Graph(), Graph()
    first.add((X.assertion, X.note, Literal("initial\u2028later")))
    second.add((X.assertion, X.note, Literal("initial\u0085later")))
    assert snapshot_id(first) != snapshot_id(second)


def test_reviewer_cannot_omit_a_represented_condition(data):
    class IncompleteReviewer(Reviewer):
        def review(self, *args):
            reviewed = super().review(*args)
            reviewed["question"]["commitments"] = []
            return reviewed

    result = pipeline(data, CLAIM.capitalize(), reviewer=IncompleteReviewer())
    assert result["decision"] == "hold"
    assert result["question"]["findings"][0]["kind"] == "incomplete-interpretation"


def test_competing_question_review_blocks_autonomous_release(data):
    assessment(data, X.opposingFraming, E.QuestionAssessment, X.question, E.Challenges)
    result = pipeline(data, VALID)
    assert result["decision"] == "hold"
    assert result["question"]["findings"][0]["grounds"] == [str(X.opposingFraming)]


def test_missing_link_does_not_turn_an_attribution_into_a_model_premise(data):
    for triple in [
        (X.application, RDF.type, E.ConditionalRuleApplicationAssessment),
        (X.application, E.ruleApplicationAssessmentModel, X.model),
        (X.application, E.ruleApplicationAssessmentRule, X.rule),
        (X.application, E.ruleApplicationCandidateConclusion, X.result),
        (X.application, E.ruleApplicationAssessmentContext, X.context),
        (X.application, E.ruleApplicationPremiseAssessment, X.adoption),
        (X.application, E.premiseApplicabilityStatus, Literal("assumptions-satisfied")),
        (X.rule, RDF.type, E.ScopedInferenceRule), (X.rule, E.ruleSpecification, X.model),
        (X.rule, E.ruleContext, X.context), (X.rule, E.ruleConclusion, X.result),
        (X.rule, E.rulePremise, X.claim), (X.adoption, RDF.type, E.AssumptionAssessment),
        (X.adoption, E.assessedProposition, X.claim), (X.adoption, E.modelAssumptionAssessment, X.model),
        (X.adoption, E.hasScopeContext, X.context), (X.adoption, E.assumptionDisposition, Literal("adopted")),
    ]:
        data.add(triple)
    for index, target in enumerate((X.application, X.model, X.rule, X.adoption, X.claim)):
        record = X[f"model-encoding-{index}"]
        assessment(data, record, E.FaithfulnessAssessment, target, F.faithful)
        data.add((record, E.assessmentReference, X.context))
    model_answer = "If liquidity remains fixed, in the stress model, assuming that lending fell, credit supply declines."

    class ModelReviewer(Reviewer):
        def review(self, *args):
            catalogue = super().review(*args)
            condition = "question-condition:" + str(X.condition)
            premise = "premise:" + str(X.claim)
            catalogue["readings"].append({
                "use": "model", "scope": str(X.context), "record": str(X.application),
                "proposition": str(X.result), "clause": "credit supply declines.",
                "qualifiers": [[condition, CONDITION], ["scope", "in the stress model,"],
                               [premise, "assuming that lending fell,"]],
                "qualification_meanings": {condition: str(X.condition), "scope": str(X.context),
                                           premise: str(X.claim)},
            })
            return catalogue

    assert pipeline(data, model_answer, reviewer=ModelReviewer())["decision"] == "release"
    result = pipeline(data, VALID + " " + model_answer, reviewer=ModelReviewer())
    assert result["decision"] == "hold"
    assert result["spans"][1]["from_spans"] == [0]
    assert any("link catalogue" in message for message in result["spans"][1]["findings"])
