"""Executable focus-node, exact-role and combined assessment controls."""
import pytest
from pyshacl import validate
from rdflib import BNode, Dataset, Graph, Literal, Namespace, RDF, SH, URIRef
from rdflib.namespace import DCTERMS, XSD

from scripts.effo_migrate import EFFO as E, FIELDS, mappings, migrate, quads, retired_predicates
from scripts.faithfulness import F
from scripts.shacl_profiles import EXACT, NATIVE, ROOT, inventory, merged_shapes, validate_profile

X = Namespace("urn:effo:test:active-shacl:")


@pytest.fixture(scope="module")
def combined_shapes():
    return merged_shapes([ROOT / "constraints" / name for name in (
        "provenance.ttl", "epistemology/faithfulness.ttl", "epistemology/question-xray.ttl",
    )])


@pytest.mark.parametrize("verdict,conforms", [(F.faithful, True), (E.Supports, False)])
def test_foundation_and_specialist_shapes(combined_shapes, verdict, conforms):
    data = Dataset()
    graph = data.default_context
    graph.add((X.question, RDF.type, E.QuestionRecord))
    graph.add((X.question, E.questionText, Literal("What is observed?")))
    graph.add((X.context, RDF.type, E.EpistemicEvaluationContext))
    graph.add((X.method, RDF.type, E.AssessmentMethod))
    graph.add((X.evidence, RDF.type, E.EvidenceItem))
    for record, cls, target, conclusion in (
        (X.questionReview, E.QuestionAssessment, X.question, E.Supports),
        (X.encodingReview, E.FaithfulnessAssessment, X.question, verdict),
    ):
        for predicate, obj in (
            (RDF.type, cls), (E.assessmentTarget, target), (E.epistemicContext, X.context),
            (E.assessmentMethod, X.method), (E.hasEvidence, X.evidence), (E.assessor, X.assessor),
            (E.assessmentKind, E.EpistemicEvaluation), (E.assessmentConclusion, conclusion),
        ):
            graph.add((record, predicate, obj))
    graph.add((X.encodingReview, E.assessmentReference, X.source))
    success, report, detail = validate_profile(data, combined_shapes, NATIVE)
    assert success is conforms, detail
    if not success:
        assert set(report.objects(None, SH.focusNode)) == {X.encodingReview}
    graph.remove((X.questionReview, E.assessmentKind, None))
    success, report, detail = validate_profile(data, combined_shapes, NATIVE)
    assert not success, detail
    assert X.questionReview in set(report.objects(None, SH.focusNode))


def test_deletion_and_broad_substitution_fail_exact_role_cardinality():
    old_role = next(predicate for predicate in sorted(retired_predicates())
                    if mappings()[predicate]["status"] == "broader")
    data = Dataset()
    graph = data.default_context
    graph.add((X.subject, old_role, X.object))
    shape = Graph()
    prop = BNode()
    for triple in [(X.shape, RDF.type, SH.NodeShape), (X.shape, SH.targetNode, X.subject),
                   (X.shape, SH.property, prop), (prop, SH.path, old_role),
                   (prop, SH.minCount, Literal(1))]:
        shape.add(triple)
    migrate(data)
    assert validate_profile(data, shape, EXACT)[0]
    with pytest.raises(ValueError, match="Native shapes use retired roles"):
        validate_profile(data, shape, NATIVE)
    graph.add((X.subject, URIRef(mappings()[old_role]["replacement"]), X.object))
    for node in list(graph.subjects(FIELDS[0], X.subject)):
        graph.remove((node, None, None))
    success, report, detail = validate_profile(data, shape, EXACT)
    assert not success, detail
    conflicts = set(report.subjects(SH.focusNode, X.subject))
    assert len(conflicts) == 1
    conflict = conflicts.pop()
    assert (conflict, SH.sourceConstraintComponent, SH.MinCountConstraintComponent) in report
    assert (conflict, SH.resultPath, old_role) in report
    assert (X.subject, old_role, X.object) not in graph


def test_real_regulatory_target_applies_only_in_the_selected_graph():
    shapes = merged_shapes([ROOT / ("constraints/domains/financial-mathematics/"
                                   "fm9-numerical-calibration-simulation.shacl.ttl")])
    data = Dataset()
    reviewed = data.graph(X.reviewed)
    appendix = data.graph(X.appendix)
    role = E.financialMathematicalRegulatoryAssessmentContext
    for focus in (X.covered, X.omitted, X.third):
        reviewed.add((focus, DCTERMS.requires, E.FM9RegulatoryScopePrompt))
    reviewed.add((X.covered, role, X.jurisdictionAtDate))
    reviewed.add((X.unrelated, DCTERMS.requires, X.otherProfile))
    appendix.add((X.omitted, role, X.jurisdictionAtDate))
    migrate(data)
    before = set(quads(data))
    success, report, detail = validate_profile(data, shapes, EXACT, graph_id=X.reviewed)
    assert not success, detail
    assert {(report.value(node, SH.focusNode), report.value(node, SH.resultPath),
             report.value(node, SH.sourceConstraintComponent), report.value(node, SH.resultSeverity))
            for node in report.subjects(RDF.type, SH.ValidationResult)} == {
                (focus, role, SH.MinCountConstraintComponent, SH.Warning) for focus in (X.omitted, X.third)
            }, detail
    assert set(quads(data)) == before
    with pytest.raises(ValueError, match="Named graph does not exist"):
        validate_profile(data, shapes, EXACT, graph_id=X.typo)
    assert X.typo not in {graph.identifier for graph in data.graphs()}


def test_unresolved_custom_target_stops_validation():
    data = Dataset()
    shape = Graph()
    shape.add((X.shape, RDF.type, SH.NodeShape))
    shape.add((X.shape, SH.target, X.missingTarget))
    shape.add((X.shape, SH.nodeKind, SH.IRI))
    with pytest.raises(ValueError, match="SPARQL target definition"):
        validate_profile(data, shape, NATIVE)


def test_exact_role_rejects_wrong_identity_and_absent_endpoint():
    first, second = sorted(retired_predicates())[:2]
    data = Dataset()
    graph = data.graph(X.reviewed)
    graph.add((X.subject, first, X.object))
    migrate(data)
    record, = graph.subjects(FIELDS[0], X.subject)
    designator, = graph.objects(record, FIELDS[2])
    identity = Literal(str(first), datatype=XSD.anyURI)
    graph.set((designator, E.predicateIRI, Literal(str(second), datatype=XSD.anyURI)))
    before = set(quads(data))
    with pytest.raises(ValueError, match="conflicting retired predicate"):
        validate_profile(data, Graph(), EXACT, graph_id=X.reviewed)
    assert set(quads(data)) == before
    graph.set((designator, E.predicateIRI, identity))
    graph.remove((record, FIELDS[1], None))
    with pytest.raises(ValueError, match="qualifiedRelationObject"):
        validate_profile(data, Graph(), EXACT, graph_id=X.reviewed)


@pytest.fixture(scope="module")
def all_shapes():
    return merged_shapes(list((ROOT / "constraints").rglob("*.ttl")))


def test_all_custom_target_definitions_and_references_execute(all_shapes):
    """Instrument each reference to distinguish targeting from constraint semantics."""
    counts = inventory()
    assert not counts["undefined_custom_targets"]
    references = counts["custom_target_references"]
    assert len(references) == 97 and len(counts["custom_target_definitions"]) == 30
    for target_id in counts["custom_target_definitions"]:
        target = URIRef(target_id)
        profiles = {URIRef(target_id.replace("urn:effo:shacl:focus:", str(E)))}
        label = target_id.rsplit(":", 1)[-1]
        if label == "StrategicReviewShape":
            profiles = {URIRef("urn:effo:financial-networks:phase5:StrategicReviewShape")}
        elif label == "ENReviewShape":
            profiles = {URIRef("urn:effo:financial-network:phase4:ENReviewShape")}
        elif label == "FM1GeneralisationConditionsReview":
            profiles.update(E[name] for name in (
                "FM10TransferBridgePrompt", "FM4GeneralisationReview", "FM5TransferReview",
                "FM6TransferBridgePrompt", "FM7TransferBridgePrompt",
                "FM8GeneralisationBridgePrompt", "FM9GeneralisationBridgePrompt",
            ))
        data = Graph()
        selected = {X[f"selected-{index}"] for index in range(len(profiles))}
        for index, profile in enumerate(sorted(profiles)):
            data.add((X[f"selected-{index}"], DCTERMS.requires, profile))
        data.add((X.second, DCTERMS.requires, min(profiles)))
        data.add((X.valid, DCTERMS.requires, min(profiles)))
        data.add((X.valid, X.required, Literal(True)))
        data.add((X.unrelated, DCTERMS.requires, X.elsewhere))
        instrumented = Graph()
        instrumented += all_shapes.triples((target, None, None))
        probes = set()
        for index, (_, _, _) in enumerate(ref for ref in references if ref[2] == target_id):
            probe = X[f"probe-{index}"]
            probes.add(probe)
            for triple in [(probe, RDF.type, SH.PropertyShape), (probe, SH.target, target),
                           (probe, SH.path, X.required), (probe, SH.minCount, Literal(1, datatype=XSD.integer))]:
                instrumented.add(triple)
        conforms, report, detail = validate(data, shacl_graph=instrumented, advanced=True)
        assert not conforms, target_id
        for probe in probes:
            actual = {report.value(result, SH.focusNode) for result in report.subjects(SH.sourceShape, probe)}
            assert actual == selected | {X.second}, (target_id, detail)
