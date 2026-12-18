"""IEF4 conservative competency suite: synthetic fixtures, not market evidence."""
from pathlib import Path
from decimal import Decimal
from rdflib import Graph, Literal
from rdflib.namespace import RDF, RDFS, OWL
from scripts.ief4_competency import E,H,ROOT,TBOX,FIXTURE,SHAPES,assess,quotation,conditional_assessment,ordered_path,lightweight_closure

S=Graph().parse(ROOT/TBOX,format='turtle')
D=Graph().parse(ROOT/FIXTURE,format='turtle')

import pytest


@pytest.fixture(scope='module')
def expanded():
    """Read-only inferred baseline for the three classification contracts."""
    return lightweight_closure(S, D)


def copy_graph():
    g=Graph();g+=D;return g

def test_version_iri():
    ont=next(S.subjects(RDF.type,OWL.Ontology));assert len(list(S.objects(ont,OWL.versionIRI)))==1

def test_no_global_equivalences_or_chains():
    for p in (OWL.equivalentClass,OWL.equivalentProperty,OWL.sameAs,OWL.propertyChainAxiom,OWL.inverseOf):
        assert not list(S.triples((None,p,None)))

def test_rdfs_positive_and_negative_contract():
    assert assess()['status']=='passed'

def test_forward_is_not_transaction(expanded):
    assert (H.forward,RDF.type,E.ExchangeQuotationDescription) in expanded
    assert (H.forward,RDF.type,E.TransactionPriceRecord) not in expanded

def test_expected_is_not_forward(expanded):
    assert (H.expectation,RDF.type,E.ExchangeQuotationDescription) in expanded
    assert (H.expectation,RDF.type,E.ForwardExchangeQuotationDescription) not in expanded

def test_nonfinancial_ratio_is_not_trade_event(expanded):
    assert (H.nonFinancialQuote,RDF.type,E.InternationalTradeFlowDescription) not in expanded

def test_covered_parity_is_conditional():
    r=conditional_assessment(D,H.covered)
    assert r['status']=='evaluated_conditional' and r['zero_residual']
    assert r['market_fact'] is False

def test_uncovered_not_automatically_true():
    r=conditional_assessment(D,H.uncovered)
    assert r['zero_residual'] is False
    assert r['scientific_truth']=='not_assessed'

@pytest.mark.parametrize(
    "operation, subject, predicate, value, assessment",
    [
        ("remove", H.covered, E.internationalMechanismDescriptionModelCondition, None, H.covered),
        ("set", H.forward, E.exchangeQuotationDescriptionBaseUnit, H.B, H.covered),
        ("set", H.forward, E.exchangeQuotationDescriptionQuoteContext, H.otherContext, H.covered),
        ("set", H.forward, E.exchangeQuotationDescriptionQuoteTime, H.otherTime, H.covered),
        ("set", H.forward, E.exchangeQuotationDescriptionNumericRate, Literal(Decimal(0)), H.covered),
        ("add", H.forward, E.exchangeQuotationDescriptionNumericRate, Literal(Decimal("3")), H.covered),
        ("remove", H.covered, E.internationalMechanismDescriptionComparableRatio, None, H.covered),
        ("set", H.priceParity, E.internationalMechanismDescriptionModelCondition, Literal("different-baskets"), H.priceParity),
    ],
    ids=[
        "missing-model-condition", "reversed-quote-direction",
        "mismatched-quote-context", "mismatched-quote-time",
        "nonpositive-rate", "duplicate-rate",
        "missing-comparable-ratio", "incomparable-ppp-baskets",
    ],
)
def test_ief4_invalid_conditions_abstain(operation, subject, predicate, value, assessment):
    """Each negative case uses a fresh baseline; no mutation leaks across cases."""
    g = copy_graph()
    triple = (subject, predicate, value)
    if operation == "remove":
        g.remove((subject, predicate, None))
    elif operation == "set":
        g.set(triple)
    else:
        g.add(triple)
    assert conditional_assessment(g, assessment)["status"] == "not_evaluable"


def test_ordered_closed_path_is_hypothetical():
    r=ordered_path(D,[H.leg1,H.leg2,H.leg3],context=H.context,time=H.time)
    assert r['path_factor']=='1.02' and r['closed_cycle']
    assert not r['executable_arbitrage'] and not r['market_fact']

def test_broken_direction_path_abstains():
    assert ordered_path(D,[H.leg2,H.leg1,H.leg3],context=H.context,time=H.time)['status']=='not_evaluable'

def test_unordered_rdf_path_alone_abstains():
    assert conditional_assessment(D,H.path)['status']=='not_evaluable'

def test_temporary_tenor_mismatch_abstains():
    g=copy_graph();g.set((H.forward,E.exchangeQuotationDescriptionSettlementHorizon,Literal('two-period')))
    assert quotation(g,H.forward)['horizon']=='two-period'
    assert conditional_assessment(g,H.covered)['status']=='not_evaluable'

def test_graph_is_unchanged():
    g=copy_graph();b=set(g)
    conditional_assessment(g,H.covered);ordered_path(g,[H.leg1,H.leg2,H.leg3],context=H.context,time=H.time)
    assert set(g)==b

def test_shapes_parse():
    g=Graph().parse(ROOT/SHAPES,format='turtle')
    from rdflib import Namespace
    SH=Namespace('http://www.w3.org/ns/shacl#')
    assert len(set(g.subjects(RDF.type,SH.NodeShape)))==2
    assert set(g.objects(None,SH.severity))=={SH.Warning}
