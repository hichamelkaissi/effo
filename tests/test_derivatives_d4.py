"""D4: conservative open-world OWL/RDFS competencies and opt-in SHACL.

ABox data are fictional. The absence of an asserted activity does not prove
that performance never happened. Queries are graph retrieval, not entailment.
"""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:derivatives:d4:fixture:')
R = Namespace('urn:effo:derivatives:d4:review:')
SH = Namespace('http://www.w3.org/ns/shacl#')
ONTO = ROOT / 'ontology/domains/derivatives/swaps-multiperiod-performance.ttl'
SHAPES = ROOT / 'constraints/domains/derivatives/swaps-multiperiod-review.ttl'
DATA = ROOT / 'tests/fixtures/domains/derivatives/d4_swaps_and_unseen_performance.ttl'

@pytest.fixture(scope='module')
def schema():
    return Graph().parse(ONTO, format='turtle')

@pytest.fixture(scope='module')
def data():
    return Graph().parse(DATA, format='turtle')

def rdfs_type(schema, data, subject, target):
    """Only transitive RDFS subclass entailment, not complete OWL reasoning."""
    known = set(data.objects(subject, RDF.type))
    queue = list(known)
    while queue:
        for parent in schema.objects(queue.pop(), RDFS.subClassOf):
            if parent not in known:
                known.add(parent); queue.append(parent)
    return target in known

def exact_join(data, review):
    arrangements = set(data.objects(review, R.reviewArrangement))
    plans = set(data.objects(review, R.reviewPlan))
    components = set(data.objects(review, R.reviewComponent))
    return bool(arrangements and plans and components) and all(
        (a, E.arrangementPerformancePlan, p) in data and
        (p, E.performancePlanComponent, c) in data
        for a in arrangements for p in plans for c in components
    )

def test_new_vocabulary_counts(schema):
    assert len(set(schema.subjects(RDF.type, OWL.Class))) == 2
    assert len(set(schema.subjects(RDF.type, OWL.ObjectProperty))) == 4
    assert len(set(schema.subjects(RDF.type, OWL.DatatypeProperty))) == 0
    assert len(set(schema.subjects(RDF.type, OWL.NamedIndividual))) == 0

def test_no_global_closed_world_or_cardinality(schema):
    for prop in (OWL.equivalentClass, OWL.disjointWith, OWL.cardinality,
                 OWL.minCardinality, OWL.maxCardinality, OWL.oneOf):
        assert not list(schema.triples((None, prop, None)))

def test_optional_import_without_forcing_other_derivatives(schema):
    assert (None, OWL.imports, E['ontology/core/financial-instruments']) in schema
    assert not list(schema.triples((None, OWL.imports, E['ontology/domains/derivatives/options-contingent-rights'])))

@pytest.mark.parametrize('subject,kind', [
    (X.swapAgreement, E.EconomicAgreement),
    (X.fixedPlan, E.InformationContent),
    (X.floatingPlan, E.InformationContent),
    (X.wetlandPlan, E.InformationContent),
])
def test_real_rdfs_subclass_entailment(schema, data, subject, kind):
    assert rdfs_type(schema, data, subject, kind)

@pytest.mark.parametrize('review', [X.reviewFixed, X.reviewFloat, X.reviewWetland])
def test_exact_plan_component_integrity(data, review):
    assert exact_join(data, review)

def test_independent_financial_streams(data):
    assert set(data.objects(X.fixedPlan, E.performancePlanComponent)) == {X.fixed1, X.fixed2}
    assert set(data.objects(X.floatingPlan, E.performancePlanComponent)) == {X.float1, X.float2}
    assert set(data.objects(X.swapAgreement, E.arrangementPerformancePlan)) == {X.fixedPlan, X.floatingPlan}

def test_payment_direction_is_specific_to_each_flow(data):
    for f in (X.fixed1, X.fixed2):
        assert (f, E.cashFlowPayer, X.bankA) in data
        assert (f, E.cashFlowPayee, X.bankB) in data
    for f in (X.float1, X.float2):
        assert (f, E.cashFlowPayer, X.bankB) in data
        assert (f, E.cashFlowPayee, X.bankA) in data

def test_contingency_does_not_mean_condition_is_true(data):
    assert (X.float1, E.cashFlowCondition, X.rateObservationCondition) in data
    assert (X.rateObservationCondition, RDF.type, E.Proposition) in data
    assert (X.rateObservationCondition, RDF.type, E.Occurrence) not in data

def test_no_scheduled_payment_or_netting_inferred(data):
    assert not list(data.triples((None, E.cashFlowRelatedPayment, None)))
    assert not list(data.subjects(RDF.type, E.PaymentActivity))
    assert not list(data.subjects(RDF.type, E.SettlementActivity))
    assert not list(data.subjects(RDF.type, E.ValuationRecord))

def test_nonfinancial_transfer_without_financial_instrument(data):
    assert (X.wetlandAgreement, RDF.type, E.EconomicAgreement) in data
    assert (X.wetlandAgreement, RDF.type, E.SwapArrangement) not in data
    assert (X.wetlandPlan, RDF.type, E.MultiPeriodPerformancePlan) in data
    assert not list(data.triples((X.wetlandAgreement, E.instrumentAgreement, None)))

def test_adversarial_unrelated_component_detected(data):
    altered = Graph(); altered += data
    altered.remove((X.reviewFixed, R.reviewComponent, X.fixed1))
    altered.add((X.reviewFixed, R.reviewComponent, X.surveySpring))
    assert not exact_join(altered, X.reviewFixed)
    assert exact_join(altered, X.reviewFloat)

def test_adversarial_wrong_plan_detected(data):
    altered = Graph(); altered += data
    altered.remove((X.reviewWetland, R.reviewPlan, X.wetlandPlan))
    altered.add((X.reviewWetland, R.reviewPlan, X.fixedPlan))
    assert not exact_join(altered, X.reviewWetland)

def test_shacl_shape_is_opt_in():
    shapes = Graph().parse(SHAPES, format='turtle')
    assert (R.PerformancePlanReviewShape, RDF.type, SH.NodeShape) in shapes
    assert (R.PerformancePlanReviewShape, SH.targetClass, R.PerformancePlanReview) in shapes
    assert not list(shapes.triples((R.PerformancePlanReviewShape, SH.targetClass, E.SwapArrangement)))

def test_pyshacl_positive(schema, data):
    shacl = pytest.importorskip('pyshacl')
    ok, _, report = shacl.validate(data, shacl_graph=Graph().parse(SHAPES,format='turtle'),
                                   ont_graph=schema, inference='rdfs', advanced=True)
    assert ok, report

def test_pyshacl_negative(schema, data):
    shacl = pytest.importorskip('pyshacl')
    altered = Graph(); altered += data
    altered.remove((X.reviewFixed, R.reviewComponent, X.fixed1))
    altered.add((X.reviewFixed, R.reviewComponent, X.surveySpring))
    ok, _, _ = shacl.validate(altered, shacl_graph=Graph().parse(SHAPES,format='turtle'),
                               ont_graph=schema, inference='rdfs', advanced=True)
    assert not ok
