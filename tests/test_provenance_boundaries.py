import pytest
from pyshacl import validate
from rdflib import Graph, Namespace, RDF, RDFS, SH


E = Namespace("https://w3id.org/effo/")
EX = Namespace("urn:effo:provenance-boundary:fixture:")
REVIEW = Namespace("urn:effo:assertion-record-provenance-review:")


@pytest.fixture
def direct_provenance():
    """A record documents an assertion occurrence through a separate provenance record."""
    return Graph().parse(
        data="""
            @prefix e: <https://w3id.org/effo/> .
            @prefix ex: <urn:effo:provenance-boundary:fixture:> .
            ex:record a e:AssertionRecord ;
                e:assertsContent ex:content ;
                e:reviewStatus e:Approved ;
                e:sourceProfile e:Direct ;
                e:hasProvenance ex:provenance ;
                e:recordingTime ex:recordedPeriod .
            ex:content a e:Proposition .
            ex:recordedPeriod a e:TemporalContext .
            ex:provenance a e:ProvenanceRecord ; e:originalAct ex:act .
            ex:act a e:AssertionAct .
        """,
        format="turtle",
    )


@pytest.fixture
def provenance_profiles(repository_root):
    constraints = repository_root / "constraints"
    base = Graph().parse(constraints / "provenance.ttl", format="turtle")
    boundary = Graph().parse(
        constraints / "profiles/epistemology/assertion-record-provenance-review.ttl",
        format="turtle",
    )
    return base, base + boundary


def test_approved_direct_provenance_accepts_a_distinct_documentary_record_and_act(
    direct_provenance, provenance_profiles,
):
    base, composed = provenance_profiles
    for shapes in (base, composed):
        conforms, report, text = validate(
            direct_provenance, shacl_graph=shapes, inference="none", advanced=True,
        )
        assert conforms, text
        assert not set(report.subjects(RDF.type, SH.ValidationResult)), text


@pytest.mark.parametrize(
    "typed_through_subclasses", [False, True], ids=["direct-types", "subclasses"],
)
def test_opt_in_boundary_rejects_an_assertion_act_used_as_its_record(
    typed_through_subclasses, direct_provenance, provenance_profiles,
):
    base, composed = provenance_profiles
    direct_provenance.set((EX.provenance, E.originalAct, EX.record))
    if typed_through_subclasses:
        direct_provenance.remove((EX.record, RDF.type, E.AssertionRecord))
        direct_provenance.add((EX.record, RDF.type, EX.FiledRecord))
        direct_provenance.add((EX.record, RDF.type, EX.RecordedSpeechAct))
        direct_provenance.add((EX.FiledRecord, RDFS.subClassOf, E.AssertionRecord))
        direct_provenance.add((EX.RecordedSpeechAct, RDFS.subClassOf, E.AssertionAct))
    else:
        direct_provenance.add((EX.record, RDF.type, E.AssertionAct))

    # Establish the exact gap in the existing shapes without changing them.
    assert validate(direct_provenance, shacl_graph=base, inference="none", advanced=True)[0]
    conforms, report, text = validate(
        direct_provenance, shacl_graph=composed, inference="none", advanced=True,
    )
    assert not conforms, text
    assert {
        (
            report.value(node, SH.focusNode),
            report.value(node, SH.sourceShape),
            report.value(node, SH.sourceConstraintComponent),
        )
        for node in report.subjects(RDF.type, SH.ValidationResult)
    } == {
        (EX.record, REVIEW.AssertionRecordActBoundaryShape, SH.NotConstraintComponent),
    }, text
