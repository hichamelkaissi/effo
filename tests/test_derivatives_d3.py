"""D3 options: deliberately bounded RDF/RDFS inference and opt-in SHACL review.

Synthetic examples are not assertions about actual markets or scientific facts.
Under open-world semantics, absent exercise / payment triples prove neither
non-exercise nor non-payment. SPARQL joins are NOT OWL entailments.
"""
from pathlib import Path

import pytest
from rdflib import Graph, Namespace
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:derivatives:d3:fixture:')
R = Namespace('urn:effo:derivatives:d3:review:')
ONTO = ROOT / 'ontology/domains/derivatives/options-contingent-rights.ttl'
SHAPE = ROOT / 'constraints/domains/derivatives/options-exercise-review.ttl'
DATA = ROOT / 'tests/fixtures/domains/derivatives/d3_options_and_unseen_rights.ttl'

@pytest.fixture(scope='module')
def schema():
    return Graph().parse(ONTO, format='turtle')

@pytest.fixture(scope='module')
def data():
    return Graph().parse(DATA, format='turtle')


def bounded_rdfs_type(schema, data, individual, category):
    """Compute only RDF type plus transitive RDFS subclass consequences."""
    seen = set(data.objects(individual, RDF.type))
    pending = list(seen)
    while pending:
        for parent in schema.objects(pending.pop(), RDFS.subClassOf):
            if parent not in seen:
                seen.add(parent)
                pending.append(parent)
    return category in seen


def exact_review(data, review):
    """Exact asserted join; no inferred fact or claim of validation completeness."""
    arrangements = list(data.objects(review, R.reviewArrangement))
    rights = list(data.objects(review, R.reviewRight))
    duties = list(data.objects(review, R.reviewObligation))
    return bool(arrangements and rights and duties and all(
        (a, E.agreementClaim, r) in data and
        (a, E.agreementObligation, o) in data and
        (r, E.correspondingObligation, o) in data
        for a in arrangements for r in rights for o in duties
    ))


def test_sparse_optional_extension(schema):
    assert len(set(schema.subjects(RDF.type, OWL.Class))) == 2
    assert len(set(schema.subjects(RDF.type, OWL.ObjectProperty))) == 3
    assert not list(schema.triples((None, OWL.equivalentClass, None)))
    assert not list(schema.triples((None, OWL.disjointWith, None)))
    assert not list(schema.triples((None, OWL.cardinality, None)))


def test_existing_foundations_reused(schema):
    assert (E.ElectiveContractualRight, RDFS.subClassOf, E.DirectedClaim) in schema
    assert (E.OptionArrangement, RDFS.subClassOf, E.EconomicAgreement) in schema
    assert (None, OWL.imports, E['ontology/core/financial-instruments']) in schema


@pytest.mark.parametrize('right', [X.callRight, X.barrierRight, X.wetlandElection])
def test_right_infers_directed_claim(schema, data, right):
    assert bounded_rdfs_type(schema, data, right, E.DirectedClaim)


@pytest.mark.parametrize('agreement', [X.callAgreement, X.barrierAgreement, X.wetlandAgreement])
def test_arrangement_infers_economic_agreement(schema, data, agreement):
    assert bounded_rdfs_type(schema, data, agreement, E.EconomicAgreement)


def test_instrument_right_agreement_distinct(data):
    assert len({X.callInstrument, X.callAgreement, X.callRight, X.callTerms, X.writerDuty}) == 5
    assert (X.callInstrument, E.instrumentAgreement, X.callAgreement) in data
    assert (X.callRight, E.correspondingObligation, X.writerDuty) in data


def test_payoff_favourability_not_exercise_eligibility(data):
    assert (X.callPayoff, E.payoffCondition, X.positiveIntrinsicCondition) in data
    assert (X.callRight, E.exerciseEligibilityCondition, X.positiveIntrinsicCondition) not in data
    assert not list(data.objects(X.callRight, E.exerciseEligibilityCondition))


def test_eligibility_proposition_not_observed_truth(data):
    assert (X.barrierRight, E.exerciseEligibilityCondition, X.barrierReached) in data
    assert (X.barrierReached, RDF.type, E.Proposition) in data
    assert (X.barrierReached, RDF.type, E.Occurrence) not in data


def test_right_not_exercise_or_settlement(data):
    for right in (X.callRight, X.barrierRight, X.wetlandElection):
        assert (right, RDF.type, E.PaymentActivity) not in data
        assert (right, RDF.type, E.SettlementActivity) not in data
    assert not list(data.subjects(RDF.type, E.PaymentActivity))
    assert not list(data.objects(X.callFlow, E.cashFlowRelatedPayment))


def test_financial_not_imposed_on_unseen_case(data):
    assert (X.wetlandAgreement, RDF.type, E.OptionArrangement) in data
    assert (X.wetlandAgreement, RDF.type, E.DerivativeInstrument) not in data
    assert (X.wetlandElection, E.exerciseEligibilityCondition, X.riverLevelTrigger) in data


@pytest.mark.parametrize('review', [X.reviewCall, X.reviewBarrier, X.reviewWetland])
def test_positive_exact_join(data, review):
    assert exact_review(data, review)


def test_adversarial_wrong_obligation_breaks_join(data):
    changed = Graph(); changed += data
    changed.remove((X.reviewCall, R.reviewObligation, X.writerDuty))
    changed.add((X.reviewCall, R.reviewObligation, X.wetlandRestorationDuty))
    assert not exact_review(changed, X.reviewCall)
    assert exact_review(changed, X.reviewWetland)


def test_adversarial_wrong_claim_breaks_join(data):
    changed = Graph(); changed += data
    changed.remove((X.callAgreement, E.agreementClaim, X.callRight))
    assert not exact_review(changed, X.reviewCall)


def test_shacl_parse_and_opt_in_target():
    shapes = Graph().parse(SHAPE, format='turtle')
    assert (R.OptionRightReviewShape, RDF.type, Namespace('http://www.w3.org/ns/shacl#').NodeShape) in shapes
    assert (R.OptionRightReviewShape, Namespace('http://www.w3.org/ns/shacl#').targetClass, R.OptionRightReview) in shapes


def test_optional_shacl_positive(schema, data):
    pyshacl = pytest.importorskip('pyshacl')
    shapes = Graph().parse(SHAPE, format='turtle')
    conforms, _, report = pyshacl.validate(data, shacl_graph=shapes, ont_graph=schema,
                                             inference='rdfs', advanced=True)
    assert conforms, report


def test_optional_shacl_negative(schema, data):
    pyshacl = pytest.importorskip('pyshacl')
    altered = Graph(); altered += data
    altered.remove((X.reviewCall, R.reviewObligation, X.writerDuty))
    altered.add((X.reviewCall, R.reviewObligation, X.wetlandRestorationDuty))
    shapes = Graph().parse(SHAPE, format='turtle')
    conforms, _, _ = pyshacl.validate(altered, shacl_graph=shapes, ont_graph=schema,
                                        inference='rdfs', advanced=True)
    assert not conforms
