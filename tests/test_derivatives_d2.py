"""D2 bounded semantics: structural inference, cautious evidence boundaries, optional SHACL.

These are synthetic examples. Absence of triples is not proof of factual negation.
"""
from pathlib import Path

import pytest
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:derivatives:d2:fixture:')
R = Namespace('urn:effo:derivatives:d2:review:')
ONTO = ROOT / 'ontology/domains/derivatives/forward-futures-commitments.ttl'
SHAPE = ROOT / 'constraints/domains/derivatives/forward-futures-review.ttl'
DATA = ROOT / 'tests/fixtures/domains/derivatives/d2_commitments.ttl'

@pytest.fixture(scope='module')
def schema():
    return Graph().parse(ONTO, format='turtle')

@pytest.fixture(scope='module')
def data():
    return Graph().parse(DATA, format='turtle')


def test_open_world_minimal_extension(schema):
    assert len(list(schema.subjects(RDF.type, OWL.Class))) == 3
    assert len(list(schema.subjects(RDF.type, OWL.ObjectProperty))) == 4
    assert not list(schema.triples((E.ForwardArrangement, OWL.disjointWith, None)))
    assert not list(schema.triples((E.FuturesArrangement, OWL.disjointWith, None)))
    assert not list(schema.triples((None, OWL.equivalentClass, None)))

@pytest.mark.parametrize('specific', ['ForwardArrangement', 'FuturesArrangement'])
def test_structural_subclass_chain(schema, specific):
    assert (E[specific], RDFS.subClassOf, E.DeferredExchangeCommitment) in schema
    assert (E.DeferredExchangeCommitment, RDFS.subClassOf, E.EconomicAgreement) in schema

@pytest.mark.parametrize('a,cl', [(X.forwardAgreement,E.ForwardArrangement),
                                   (X.futuresAgreement,E.FuturesArrangement),
                                   (X.coastalAccessAgreement,E.DeferredExchangeCommitment)])
def test_instances_are_explicit(data,a,cl):
    assert (a,RDF.type,cl) in data

def test_subproperty_entailment_of_agreement_obligation(schema,data):
    assert (E.commitmentPerformanceObligation,RDFS.subPropertyOf,E.agreementObligation) in schema
    for agreement,duty in [(X.forwardAgreement,X.payCurrency),(X.futuresAgreement,X.futuresDuty),
                           (X.coastalAccessAgreement,X.restoreWetland)]:
        assert (agreement,E.commitmentPerformanceObligation,duty) in data
        # Single-step RDFS consequence is independently reconstructed, not asserted.
        assert (agreement,E.agreementObligation,duty) not in data

def test_instrument_agreement_and_terms_distinct(data):
    assert (X.forward,E.instrumentAgreement,X.forwardAgreement) in data
    assert (X.forward,E.instrumentTerms,X.forwardTerms) in data
    assert len({X.forward,X.forwardAgreement,X.forwardTerms}) == 3

def test_schedule_not_performance(data):
    assert (X.forwardScheduledFlow,RDF.type,E.ScheduledCashFlow) in data
    assert not list(data.objects(X.forwardScheduledFlow,E.cashFlowRelatedPayment))
    assert (X.forwardScheduledFlow,RDF.type,E.PaymentActivity) not in data

def test_design_not_executed_margin_payment(data):
    assert (X.futuresAgreement,E.commitmentSettlementSpecification,X.clearingDesign) in data
    assert (X.clearingDesign,E.clearingInstruction,X.marginInstruction) in data
    assert not list(data.objects(X.clearingDesign,E.clearingPayment))
    assert (X.marginInstruction,RDF.type,E.PaymentActivity) not in data

def test_versatile_outside_finance(data):
    assert (X.coastalAccessAgreement,E.commitmentReference,X.waterLevel) in data
    assert (X.coastalAccessAgreement,RDF.type,E.DerivativeInstrument) not in data

def test_obligation_corruption_breaks_exact_join(data):
    damaged=Graph(); damaged+=data
    damaged.remove((X.forwardAgreement,E.commitmentPerformanceObligation,X.payCurrency))
    assert (X.forwardAgreement,E.commitmentPerformanceObligation,X.payCurrency) not in damaged
    assert (X.futuresAgreement,E.commitmentPerformanceObligation,X.futuresDuty) in damaged

def test_optional_review_shapes_accept_instances(data):
    pyshacl=pytest.importorskip('pyshacl')
    shapes=Graph().parse(SHAPE,format='turtle')
    # SHACL class checks require explicit type/subclass closure; dataset supplies it.
    extended=Graph(); extended+=data
    extended.add((E.ForwardArrangement,RDFS.subClassOf,E.DeferredExchangeCommitment))
    extended.add((E.FuturesArrangement,RDFS.subClassOf,E.DeferredExchangeCommitment))
    extended.add((E.DeferredExchangeCommitment,RDFS.subClassOf,E.EconomicAgreement))
    conform,_,report=pyshacl.validate(extended,shacl_graph=shapes,ont_graph=Graph().parse(ONTO),inference='rdfs',advanced=True)
    assert conform,report

def test_optional_review_shapes_catch_mismatched_obligation(data):
    pyshacl=pytest.importorskip('pyshacl')
    altered=Graph(); altered+=data
    altered.remove((X.forwardReview,R.reviewObligation,X.payCurrency))
    altered.add((X.forwardReview,R.reviewObligation,X.unrelatedDuty))
    altered.add((X.unrelatedDuty,RDF.type,E.EconomicObligation))
    shapes=Graph().parse(SHAPE,format='turtle')
    conform,_,_=pyshacl.validate(altered,shacl_graph=shapes,ont_graph=Graph().parse(ONTO),inference='rdfs',advanced=True)
    assert not conform

@pytest.mark.parametrize('individual,expected', [
    (X.forwardAgreement,E.EconomicAgreement),
    (X.futuresAgreement,E.EconomicAgreement),
    (X.coastalAccessAgreement,E.EconomicAgreement),
])
def test_bounded_subclass_reasoning(schema,data,individual,expected):
    # Compute transitive RDFS subclass closure independently of asserted ABox types.
    classes=set(data.objects(individual,RDF.type))
    frontier=list(classes)
    while frontier:
        current=frontier.pop()
        for parent in schema.objects(current,RDFS.subClassOf):
            if parent not in classes:
                classes.add(parent);frontier.append(parent)
    assert expected in classes


def test_forward_futures_not_automatically_identical(schema):
    assert (E.ForwardArrangement,OWL.equivalentClass,E.FuturesArrangement) not in schema
    assert (E.FuturesArrangement,OWL.equivalentClass,E.ForwardArrangement) not in schema


def test_preserve_uncertainty_about_actual_execution(data):
    for s in [X.forwardAgreement,X.futuresAgreement,X.coastalAccessAgreement]:
        assert (s,RDF.type,E.PaymentActivity) not in data
        assert not list(data.objects(s,E.clearingPayment))
