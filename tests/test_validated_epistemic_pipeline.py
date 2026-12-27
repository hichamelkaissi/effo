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
