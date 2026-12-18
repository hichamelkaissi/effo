"""Focused opt-in Phase 3 ontology and SHACL structural/regression tests."""
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, OWL, RDFS, SH, XSD

ROOT = Path(__file__).resolve().parents[3]
E = Namespace("https://w3id.org/effo/")
X = Namespace("urn:effo:financial-network:phase3:test:")
ONTO = ROOT / "ontology/domains/financial-networks/financial-network-topology.ttl"
SHAPES = ROOT / "constraints/domains/financial-networks/financial-network-topology.ttl"


def graph(path):
    return Graph().parse(path, format="turtle")


def example():
    g = Graph()
    for resource, cls in [
        (X.model, E.ModelSpecification), (X.source, E.SourceVersion),
        (X.a, E.EconomicAgent), (X.b, E.EconomicAgent),
        (X.snapshot, E.FinancialNetworkSnapshot),
        (X.liability, E.FinancialNetworkLiabilityEntry),
        (X.layer, E.FinancialNetworkLayer),
        (X.estimate, E.FinancialNetworkExposureEstimate),
        (X.metric, E.FinancialNetworkTopologyMeasure),
        (X.netting, E.FinancialNetworkNettingAssessment),
    ]:
        g.add((resource, RDF.type, cls))
    def put(s, p, o):
        g.add((s, p, o))
    def dec(v):
        return Literal(v, datatype=XSD.decimal)
    put(X.snapshot, E.financialNetworkSnapshotAsOf, Literal("2026-12-10", datatype=XSD.date))
    for member in (X.a, X.b):
        put(X.snapshot, E.financialNetworkSnapshotMember, member)
    put(X.snapshot, E.financialNetworkSnapshotEntry, X.liability)
    put(X.layer, E.financialNetworkLayerSnapshot, X.snapshot)
    put(X.layer, E.financialNetworkLayerSource, X.source)
    put(X.layer, E.financialNetworkLayerEntry, X.liability)
    put(X.layer, E.financialNetworkLayerChannel, Literal("interbank-credit"))
    put(X.layer, E.financialNetworkLayerAsOf, Literal("2026-12-10", datatype=XSD.date))
    for predicate, obj in [
        (E.financialNetworkExposureEstimateLayer, X.layer), (E.financialNetworkExposureEstimateDebtor, X.a),
        (E.financialNetworkExposureEstimateCreditor, X.b), (E.financialNetworkExposureEstimateSource, X.source),
        (E.financialNetworkExposureEstimateAmount, dec("50")), (E.financialNetworkExposureEstimateLowerBound, dec("40")),
        (E.financialNetworkExposureEstimateUpperBound, dec("60")),
        (E.financialNetworkExposureEstimateUnit, Literal("GBP-million")),
        (E.financialNetworkExposureEstimateMethod, Literal("illustrative synthetic reconstruction")),
        (E.financialNetworkExposureEstimateStatus, Literal("reconstructed")),
    ]:
        put(X.estimate, predicate, obj)
    for predicate, obj in [
        (E.financialNetworkTopologyMeasureLayer, X.layer), (E.financialNetworkTopologyMeasureModel, X.model),
        (E.financialNetworkTopologyMeasureMetric, Literal("directed-edge-count")),
        (E.financialNetworkTopologyMeasureValue, dec("1")),
        (E.financialNetworkTopologyMeasureConvention, Literal("directed, unweighted, two vertices")),
    ]:
        put(X.metric, predicate, obj)
    for predicate, obj in [
        (E.financialNetworkNettingAssessmentLayer, X.layer), (E.financialNetworkNettingAssessmentSource, X.source),
        (E.financialNetworkNettingAssessmentSetIdentifier, Literal("hypothetical-set")),
        (E.financialNetworkNettingAssessmentGrossAmount, dec("100")), (E.financialNetworkNettingAssessmentNetAmount, dec("50")),
        (E.financialNetworkNettingAssessmentUnit, Literal("GBP-million")),
        (E.financialNetworkNettingAssessmentAssumptions, Literal("hypothetical enforceable bilateral netting")),
    ]:
        put(X.netting, predicate, obj)
    return g


def validate(g):
    from pyshacl import validate as shacl_validate
    conforms, _, report = shacl_validate(
        data_graph=g, shacl_graph=graph(SHAPES), inference="none",
        advanced=True, allow_infos=False, allow_warnings=False)
    return bool(conforms), str(report)


def test_opt_in_extension_is_non_generative_and_source_qualified():
    ontology, shapes = graph(ONTO), graph(SHAPES)
    for term in ("FinancialNetworkLayer", "FinancialNetworkExposureEstimate",
                 "FinancialNetworkTopologyMeasure", "FinancialNetworkNettingAssessment"):
        assert (E[term], RDF.type, OWL.Class) in ontology
        assert (E[term], RDFS.subClassOf, E.InformationContent) in ontology
    assert len(list(shapes.subjects(RDF.type, SH.NodeShape))) == 4
    for predicate in (OWL.sameAs, OWL.equivalentClass, OWL.propertyChainAxiom,
                      SH.rule, SH.construct):
        assert not list(ontology.triples((None, predicate, None)))
        assert not list(shapes.triples((None, predicate, None)))


def test_synthetic_positive_case_passes_real_pyshacl():
    g = example()
    before = set(g)
    valid, report = validate(g)
    assert valid, report
    assert set(g) == before
    assert not list(g.subjects(RDF.type, E.PaymentActivity))


@pytest.mark.parametrize("mutation", [
    "different_date", "missing_member", "unlinked_entry",
    "negative_exposure", "out_of_bounds", "below_lower_bound", "reversed_bounds",
    "same_endpoints", "unapproved_status", "net_above_gross",
    "missing_convention",
])
def test_adversarial_record_is_rejected(mutation):
    g = example()
    if mutation == "different_date":
        g.set((X.layer, E.financialNetworkLayerAsOf, Literal("2026-12-09", datatype=XSD.date)))
    elif mutation == "missing_member":
        g.remove((X.snapshot, E.financialNetworkSnapshotMember, X.b))
    elif mutation == "unlinked_entry":
        g.remove((X.snapshot, E.financialNetworkSnapshotEntry, X.liability))
    elif mutation == "negative_exposure":
        g.set((X.estimate, E.financialNetworkExposureEstimateAmount, Literal("-1", datatype=XSD.decimal)))
    elif mutation == "out_of_bounds":
        g.set((X.estimate, E.financialNetworkExposureEstimateAmount, Literal("61", datatype=XSD.decimal)))
    elif mutation == "below_lower_bound":
        g.set((X.estimate, E.financialNetworkExposureEstimateAmount, Literal("39", datatype=XSD.decimal)))
    elif mutation == "reversed_bounds":
        g.set((X.estimate, E.financialNetworkExposureEstimateLowerBound, Literal("70", datatype=XSD.decimal)))
    elif mutation == "same_endpoints":
        g.set((X.estimate, E.financialNetworkExposureEstimateCreditor, X.a))
    elif mutation == "unapproved_status":
        g.set((X.estimate, E.financialNetworkExposureEstimateStatus, Literal("verified-truth")))
    elif mutation == "net_above_gross":
        g.set((X.netting, E.financialNetworkNettingAssessmentNetAmount, Literal("101", datatype=XSD.decimal)))
    elif mutation == "missing_convention":
        g.remove((X.metric, E.financialNetworkTopologyMeasureConvention, None))
    valid, report = validate(g)
    assert not valid, (mutation, report)


def test_bounds_sparql_query_rejects_both_sides_without_pyshacl_inference():
    """Test the SELECT itself, rather than merely the presence of a SHACL property."""
    shapes = graph(SHAPES)
    controls = [str(shapes.value(node, SH.select))
                for node in shapes.subjects(SH.message,
                    Literal("Exposure estimate bounds must contain the estimated value when provided."))]
    assert len(controls) == 1
    for amount, lower, upper, violates in [
        ("50", "40", "60", False),
        ("61", "40", "60", True),
        ("39", "40", "60", True),
        ("50", "70", "60", True),
        ("50", "50", "50", False),
        ("61", None, "60", True),
        ("61", "40", None, False),
        ("39", "40", None, True),
        ("39", None, "60", False),
        ("50", None, None, False),
    ]:
        data = example()
        data.set((X.estimate, E.financialNetworkExposureEstimateAmount, Literal(amount, datatype=XSD.decimal)))
        if lower is None:
            data.remove((X.estimate, E.financialNetworkExposureEstimateLowerBound, None))
        else:
            data.set((X.estimate, E.financialNetworkExposureEstimateLowerBound, Literal(lower, datatype=XSD.decimal)))
        if upper is None:
            data.remove((X.estimate, E.financialNetworkExposureEstimateUpperBound, None))
        else:
            data.set((X.estimate, E.financialNetworkExposureEstimateUpperBound, Literal(upper, datatype=XSD.decimal)))
        got = bool(list(data.query(controls[0], initBindings={"this": X.estimate})))
        assert got == violates, (amount, lower, upper, got)
