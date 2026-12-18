"""IEF3 authored engineering tests; not an independent scientific benchmark."""
from pathlib import Path
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF, RDFS, OWL, XSD
from scripts.ief3_competency import ROOT,S,D,E,H,CONVENTION,closure,reconcile,assess


schema=Graph().parse(ROOT/S,format='turtle')
data=Graph().parse(ROOT/D,format='turtle')

import pytest


@pytest.fixture(scope='module')
def expanded():
    """Stable baseline closure; mutation tests continue to copy raw data."""
    return closure(schema, data)

def test_declarations_explained():
    for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
        items=list(schema.subjects(RDF.type,kind))
        assert items
        for term in items:
            assert list(schema.objects(term,RDFS.label))
            assert list(schema.objects(term,RDFS.comment))

def test_new_class_subsumption(expanded):
    assert (H.statement,RDF.type,E.ExternalAccountingDescription) in expanded
    assert (H.opening,RDF.type,E.ExternalPositionDescription) in expanded
    assert (H.val,RDF.type,E.ExternalPositionChangeDescription) in expanded

def test_ief1_property_reuse(expanded):
    assert (H.opening,E.externalPositionReferenceTime,H.t0) in expanded

def test_no_real_world_individuals_in_schema():
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))

def test_snapshot_not_transaction(expanded):
    assert (H.opening,RDF.type,E.AccountingTransaction) not in expanded

def test_val_change_not_transaction(expanded):
    assert (H.val,RDF.type,E.AccountingTransaction) not in expanded

def test_component_does_not_create_export(expanded):
    assert (H.component,RDF.type,E.InternationalTradeFlowDescription) not in expanded

def test_no_world_fact_from_reconciliation(expanded):
    assert (H.reconciliation,RDF.type,E.ScientificResult) not in expanded

def test_numeric_equal_case():
    r=reconcile(data,H.reconciliation)
    assert r['status']=='balanced' and r['residual']=='0'

def test_numeric_mismatch_case():
    r=reconcile(data,H.discrepancy)
    assert r['status']=='discrepancy' and r['residual']=='15'

def test_missing_not_zero():
    assert reconcile(data,H.incomplete)['status']=='not_evaluable'

@pytest.mark.parametrize(
    "case,operation,predicate,value",
    [
        ("unknown_convention_fails_closed", "set", E.externalStockFlowReconciliationDescriptionEquationConvention, Literal("unknown")),
        ("mixed_conventions_fail_closed", "add", E.externalStockFlowReconciliationDescriptionEquationConvention, Literal("alternative")),
        ("context_required", "remove", E.externalStockFlowReconciliationDescriptionContext, None),
        ("non_decimal_amount_fails_closed", "set", E.externalStockFlowReconciliationDescriptionValuationAmount, Literal("15")),
        ("double_valuations_fail_closed", "add", E.externalStockFlowReconciliationDescriptionValuationAmount, Literal("20", datatype=XSD.decimal)),
    ],
    ids=["unknown-convention", "mixed-conventions", "missing-context", "nondecimal-amount", "duplicate-valuations"],
)
def test_invalid_reconciliation_abstains(case, operation, predicate, value):
    """Distinct malformed-input contracts sharing one isolated mutation harness."""
    g = Graph()
    g += data
    if operation == "remove":
        g.remove((H.reconciliation, predicate, None))
    else:
        getattr(g, operation)((H.reconciliation, predicate, value))
    assert reconcile(g, H.reconciliation)["status"] == "not_evaluable", case


def test_assessor_has_own_scoped_outputs():
    r=assess()
    assert r['status']=='passed' and r['positive_checks']==9 and r['forbidden_checks']==7
    assert r['scientific_external_validation']=='not_assessed'

def test_input_graph_not_mutated():
    old=set(data)
    closure(schema,data)
    reconcile(data,H.reconciliation)
    assert set(data)==old

def test_constraints_parse():
    g=Graph().parse(ROOT/'constraints/domains/international-economics-finance/external-accounts-review.ttl',format='turtle')
    SH='http://www.w3.org/ns/shacl#'
    assert len(list(g.subjects(RDF.type,URIRef(SH+'NodeShape'))))==2

def test_conditional_relation_not_world_classification(expanded):
    assert (H.statement,RDF.type,E.EconomicActivity) not in expanded

def test_representation_is_not_national_account_without_mapping(expanded):
    assert (H.statement,RDF.type,E.NationalAccount) not in expanded
