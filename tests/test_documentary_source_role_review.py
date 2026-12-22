"""Guard the narrow assessmentSource role without altering its entailments."""
from pathlib import Path

from owlrl import DeductiveClosure, RDFS_Semantics
from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, RDFS, XSD
from rdflib.namespace import SH

E = Namespace("https://w3id.org/effo/")
EX = Namespace("https://example.org/documentary-source-review/")
ROOT = Path(__file__).resolve().parents[1]
ASSERTED_PROFILE = ROOT / "constraints/profiles/epistemology/documentary-source-role-review.ttl"
LEGACY_PROFILE = ROOT / "constraints/domains/microeconomics/microeconomics.ttl"


def source_fixture():
    graph = Graph()
    for triple in (
        (EX.assumption, RDF.type, E.AssumptionAssessment),
        (EX.assumption, E.assessmentSource, EX.document),
        (EX.assumption, E.assessedProposition, EX.proposition),
        (EX.assumption, E.modelAssumptionAssessment, EX.model),
        (EX.assumption, E.assumptionDisposition, Literal("undecided", datatype=XSD.string)),
        (EX.document, RDF.type, E.SourceVersion),
        (EX.proposition, RDF.type, E.Proposition),
        (EX.model, RDF.type, E.ModelSpecification),
        (EX.review, RDF.type, E.RegulatoryApplicabilityAssessment),
        (EX.review, E.hasDocumentarySource, EX.document),
    ):
        graph.add(triple)
    return graph


def source_signature():
    paths = (
        "ontology/extensions/epistemology/epistemic-evaluation.ttl",
        "ontology/extensions/epistemology/shared-reference-properties.ttl",
    )
    signature = Graph()
    for path in paths:
        ontology = Graph().parse(ROOT / path)
        for property_iri in (E.assessmentSource, E.hasDocumentarySource):
            for constraint in (RDFS.domain, RDFS.range):
                for triple in ontology.triples((property_iri, constraint, None)):
                    signature.add(triple)
    return signature


def test_require_attribution_role_before_materialising_the_narrow_domain():
    shapes = Graph().parse(ASSERTED_PROFILE)
    good = source_fixture()
    bad = good + Graph()
    bad.remove((EX.review, E.hasDocumentarySource, EX.document))
    bad.add((EX.review, E.assessmentSource, EX.document))

    assert validate(good, shacl_graph=shapes, inference="none")[0]
    conforms, report, _ = validate(bad, shacl_graph=shapes, inference="none")
    assert not conforms
    assert set(report.objects(None, SH.focusNode)) == {EX.review}

    signature = source_signature()
    good_closure, bad_closure = good + signature, bad + signature
    for closure in (good_closure, bad_closure):
        DeductiveClosure(RDFS_Semantics).expand(closure)
    assert (EX.review, RDF.type, E.AssumptionAssessment) not in good_closure
    assert (EX.review, RDF.type, E.AssumptionAssessment) in bad_closure
    assert validate(bad_closure, shacl_graph=shapes, inference="none")[0]


def test_allow_an_explicit_specialisation_and_legitimate_dual_role():
    graph = source_fixture()
    graph.remove((EX.assumption, RDF.type, E.AssumptionAssessment))
    graph.add((EX.assumption, RDF.type, EX.SpecialisedAssumptionAssessment))
    graph.add((EX.SpecialisedAssumptionAssessment, RDFS.subClassOf, E.AssumptionAssessment))
    graph.add((EX.assumption, RDF.type, E.RegulatoryApplicabilityAssessment))
    assert validate(graph, shacl_graph=Graph().parse(ASSERTED_PROFILE), inference="none")[0]


def test_existing_assumption_shape_still_requires_exactly_one_source():
    good = source_fixture()
    missing = good + Graph()
    missing.remove((EX.assumption, E.assessmentSource, EX.document))
    duplicated = good + Graph()
    duplicated.add((EX.assumption, E.assessmentSource, EX.otherDocument))
    duplicated.add((EX.otherDocument, RDF.type, E.SourceVersion))
    shape = Graph().parse(LEGACY_PROFILE)
    assert validate(good, shacl_graph=shape, inference="none")[0]
    for graph, component in (
        (missing, SH.MinCountConstraintComponent),
        (duplicated, SH.MaxCountConstraintComponent),
    ):
        conforms, report, _ = validate(graph, shacl_graph=shape, inference="none")
        assert not conforms
        assert any(
            (result, SH.focusNode, EX.assumption) in report
            and (result, SH.resultPath, E.assessmentSource) in report
            and (result, SH.sourceConstraintComponent, component) in report
            for result in report.subjects(RDF.type, SH.ValidationResult)
        )
