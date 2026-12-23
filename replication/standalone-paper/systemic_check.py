"""Reproduce the manuscript's two systemic-risk examples using the pinned EFFO checkout."""
import sys
from fractions import Fraction as F
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
from scripts.epistemic_gate import decide

e = Namespace("https://w3id.org/effo/")
x = Namespace("urn:effo-paper:systemic:")
schema = Graph().parse(root / "effo-complete.ttl", format="turtle")
for kind in (e.SharedExposureAccount, e.AssetSaleAccount, e.AssetSalePriceFeedbackHypothesis,
             e.FinancialNetworkENNodePayment, e.FinancialNetworkENCandidate):
    assert (kind, RDF.type, OWL.Class) in schema
assert (e.FinancialNetworkENCandidate, OWL.disjointWith, e.PaymentActivity) in schema
assert (e.AssetSalePriceFeedbackHypothesis, RDFS.subClassOf,
        e.SystemicStressTransmissionHypothesis) in schema


def clearing(a, b):
    graph = Graph()
    graph.add((x.vector, RDF.type, e.FinancialNetworkENCandidate))
    graph.add((x.vector, e.financialNetworkENCandidateModel, x.model))
    graph.add((x.model, RDF.type, e.FinancialNetworkENModel))
    graph.add((x.model, e.financialNetworkENModelSnapshot, x.snapshot))
    graph.add((x.snapshot, RDF.type, e.FinancialNetworkSnapshot))
    incoming = 0
    payments = []
    for position, cash in [(x.positionA, a), (x.positionB, b)]:
        graph.add((position, RDF.type, e.FinancialNetworkENNodePayment))
        graph.add((position, e.financialNetworkENNodePaymentPositionCandidate, x.vector))
        fields = [(e.financialNetworkENNodePaymentPositionOutsideCash, cash),
                  (e.financialNetworkENNodePaymentPositionIncomingComputed, incoming),
                  (e.financialNetworkENNodePaymentPositionOutgoingTotal, 80)]
        for prop, value in fields:
            graph.add((position, prop, Literal(value)))
        resources = int(graph.value(position, fields[0][0])) + int(graph.value(position, fields[1][0]))
        payment = min(int(graph.value(position, fields[2][0])), resources)
        graph.add((position, e.financialNetworkENNodePaymentPositionProposedPayment, Literal(payment)))
        payments.append(payment)
        incoming = payment
    return tuple(payments)


def mark_to_market(repricing, impact):
    sale, holding, opening_price = 4, 20, 100
    price_without_sale = opening_price - repricing
    price = price_without_sale - impact * sale
    return price, holding * (opening_price-price), holding * (price_without_sale-price)


assert [clearing(a, b) for a, b in [(80, 10), (60, 10), (60, 20)]] == [(80, 80), (60, 70), (60, 80)]
assert mark_to_market(5, 0) == (95, 100, 0)
assert mark_to_market(3, F(1, 2)) == (95, 100, 40)
review = Graph()
review.add((x.content, RDF.type, e.AssetSalePriceFeedbackHypothesis))
review.add((x.nomination, RDF.type, e.ScientificRoleAssignment))
review.add((x.nomination, e.scientificRole, e.HypothesisRole))
review.add((x.nomination, e.roleContent, x.content))
review.add((x.nomination, e.roleContext, x.market))
decision = lambda use: decide(review, use, x.content, x.market, x.nomination)["decision"]
assert decision("hypothesis") == "allow-as-hypothesis"
assert decision("empirical-cause") == "unresolved"
print("Clearing (A to B, B to C): (80,80), (60,70), (60,80)")
print("Shared asset (terminal price, B loss, sale-attributable B loss): (95,100,0), (95,100,40)")
print("Gate:", decision("hypothesis"), decision("empirical-cause"))
