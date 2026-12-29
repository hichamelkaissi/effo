"""Compare two paid-claims development assumptions for the same insurance cohort."""
from decimal import Decimal
from pathlib import Path
import sys

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import OWL, RDF, XSD

schema = Graph().parse(Path(sys.argv[1]) / "effo-complete.ttl", format="turtle")
e = Namespace("https://w3id.org/effo/")
x = Namespace("urn:effo-paper:reserve:")
g = Graph().parse(data="""
@prefix e: <https://w3id.org/effo/> .
@prefix x: <urn:effo-paper:reserve:> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
x:cohort a e:ClaimCohortAccount ; rdfs:label "One accident-year cohort" .
x:basis a e:ClaimsDevelopmentBasisSpecification ;
    rdfs:label "End of year two; gross, undiscounted claims; GBP thousands" .
x:GBPthousand a e:QuantityUnit .
x:paid a e:ClaimDevelopmentObservationAccount ; e:referencesAccount x:cohort, x:basis, x:paidValue .
x:paidValue a e:MonetaryValueRecord ; e:monetaryValue x:paidAmount .
x:paidAmount a e:QuantityValue ; e:quantityUnit x:GBPthousand ; e:quantityNumber 600.0 .
x:base a e:ClaimsReservingModelAccount, e:ModelSpecification ; e:referencesAccount x:baseFactor .
x:alternative a e:ClaimsReservingModelAccount, e:ModelSpecification ; e:referencesAccount x:alternativeFactor .
x:baseFactor a e:ModelParameterSpecification ; rdf:value 1.25 .
x:alternativeFactor a e:ModelParameterSpecification ; rdf:value 1.40 .
""", format="turtle")

def one(subject, property_name):
    return g.value(subject, property_name, any=False)

paid = one(one(x.paidValue, e.monetaryValue), e.quantityNumber).toPython()
for model in (x.base, x.alternative):
    factor = one(one(model, e.referencesAccount), RDF.value).toPython()
    ultimate = paid * factor
    for role, kind, amount in (("ultimate", e.UltimateClaimsEstimate, ultimate),
                               ("unpaid", e.UnpaidClaimEstimate, ultimate - paid)):
        prefix = str(model).split(":")[-1] + "-" + role
        record, value, quantity = x[prefix], x[prefix+"-value"], x[prefix+"-amount"]
        g.add((record, RDF.type, kind))
        g.add((record, e.referencesModelSpecification, model))
        for account in (x.paid, x.basis, value):
            g.add((record, e.referencesAccount, account))
        g.add((value, RDF.type, e.MonetaryValueRecord))
        g.add((value, e.monetaryValue, quantity))
        g.add((quantity, RDF.type, e.QuantityValue))
        g.add((quantity, e.quantityUnit, x.GBPthousand))
        g.add((quantity, e.quantityNumber, Literal(amount, datatype=XSD.decimal)))

for term in set(g.objects(None, RDF.type)):
    assert (term, RDF.type, OWL.Class) in schema, term
for pred in set(g.predicates()):
    if str(pred).startswith(str(e)):
        assert (pred, RDF.type, OWL.ObjectProperty) in schema or (pred, RDF.type, OWL.DatatypeProperty) in schema
for kind in (e.ClaimDevelopmentObservationAccount, e.UnpaidClaimEstimate):
    assert (kind, OWL.disjointWith, e.PaymentActivity) in schema
# Retrieve estimates sharing the specified observation, basis and currency.
actual = {}
for kind in (e.UltimateClaimsEstimate, e.UnpaidClaimEstimate):
    for record in g.subjects(RDF.type, kind):
        accounts = set(g.objects(record, e.referencesAccount))
        if {x.paid, x.basis} <= accounts:
            for account in accounts:
                for quantity in g.objects(account, e.monetaryValue):
                    if (quantity, e.quantityUnit, x.GBPthousand) in g:
                        model = one(record, e.referencesModelSpecification)
                        assert (model, kind) not in actual
                        actual[model, kind] = one(quantity, e.quantityNumber).toPython()
assert actual == {
    (x.base, e.UltimateClaimsEstimate): Decimal("750"), (x.base, e.UnpaidClaimEstimate): Decimal("150"),
    (x.alternative, e.UltimateClaimsEstimate): Decimal("840"), (x.alternative, e.UnpaidClaimEstimate): Decimal("240"),
}
assert not list(g.subjects(RDF.type, e.PaymentActivity))
print("Gross ultimate/unpaid claims, GBP thousands: 750/150 and 840/240; cumulative paid input 600 in both.")
