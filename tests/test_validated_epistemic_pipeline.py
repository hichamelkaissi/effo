import pytest
from rdflib import Graph, RDF, URIRef
from scripts.epistemic_gate import E, decide
from scripts.validated_epistemic_pipeline import release_decision

@pytest.mark.parametrize("status,expected", [(E.Candidate,"unresolved"),(E.Approved,"allow-as-attributed"),(None,"allow-as-attributed")])
def test_attribution_review_status(status, expected):
    g = Graph()
    record, prop, source, prov = map(URIRef, ["urn:r","urn:p","urn:s","urn:v"])
    for triple in [(record,RDF.type,E.AssertionRecord),(record,E.assertsContent,prop),
                   (record,E.hasProvenance,prov),(prov,RDF.type,E.ProvenanceRecord),
                   (source,RDF.type,E.SourceVersion),(prov,E.sourceVersion,source)]:
        g.add(triple)
    if status is not None:
        g.add((record,E.reviewStatus,status))
    result = decide(g,"attribution",prop,source,record)
    assert result["decision"] == expected
    if status is None:
        assert "explicit review status is absent" in result["reason"]

@pytest.mark.parametrize("failure", [None,"graph","question","encoding","answer","reporting"])
def test_autonomous_release_boundary(failure):
    records = dict(graph={"conforms":True}, question={"disposition":"well-posed"},
                   encoding={"status":"faithful"}, answer={"decision":"release"},
                   reporting={"status":"faithful"})
    if failure:
        records[failure] = {}
    result = release_decision(records["graph"],records["question"],records["encoding"],
                              records["answer"],records["reporting"])
    assert result["decision"] == ("hold" if failure else "release")
    assert result["failed_checks"] == ([failure] if failure else [])


@pytest.mark.parametrize("defect", ["invalid_graph", "wrong_binding", "wording", "links"])
def test_bound_pipeline_rejects_unreviewed_inputs(monkeypatch, defect):
    from scripts import validated_epistemic_pipeline as pipeline
    monkeypatch.setattr(pipeline, "validate_snapshot",
                        lambda graph: {"conforms": defect != "invalid_graph"})
    def reviewer(binding, original, answer):
        assert defect != "invalid_graph"
        return {"binding": {} if defect == "wrong_binding" else binding,
                "wording_reviewed": defect != "wording",
                "links_reviewed": defect != "links"}
    result = pipeline.assess_answer(Graph(), URIRef("urn:q"), URIRef("urn:c"),
                                    "Question?", "Answer.", review_provider=reviewer)
    assert result["decision"] == "hold"
    assert "answer" not in result


@pytest.mark.parametrize("state", ["faithful", "unfaithful", "conflicting", "unresolved", "unassessed"])
def test_faithfulness_states_preserved(state):
    from scripts.validated_epistemic_pipeline import aggregate_faithfulness
    result = aggregate_faithfulness([{"status": "faithful"}, {"status": state}])
    assert result["status"] == state
    assert state in result["states"]


def test_selective_revision_removes_transitive_dependants():
    from scripts.validated_epistemic_pipeline import selective_candidate
    audit = {"findings": [], "spans": [
        {"index": 0, "status": "supported", "text": "Independent."},
        {"index": 1, "status": "hold", "text": "Unsupported."},
        {"index": 2, "status": "supported", "text": "Dependent.", "from_spans": [1]},
        {"index": 3, "status": "supported", "text": "Indirect.", "from_spans": [2]},
    ]}
    assert selective_candidate(audit) == {"text": "Independent.", "retained": [0],
                                          "requires_fresh_review": True}
