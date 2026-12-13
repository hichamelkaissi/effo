"""IEF3 authored engineering tests; not an independent scientific benchmark."""
from pathlib import Path
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF, RDFS, OWL, XSD
from scripts.ief3_competency import ROOT,S,D,E,H,CONVENTION,closure,reconcile,assess

schema=Graph().parse(ROOT/S,format='turtle')
data=Graph().parse(ROOT/D,format='turtle')

def test_unique_ontology_and_import():
    ids=list(schema.subjects(RDF.type,OWL.Ontology))
    assert len(ids)==1
    assert set(schema.objects(ids[0],OWL.imports))=={E['ontology/domains/international-economics-finance/international-relations-foundations']}

def test_declarations_explained():
    for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
        items=list(schema.subjects(RDF.type,kind))
        assert items
        for term in items:
            assert list(schema.objects(term,RDFS.label))
            assert list(schema.objects(term,RDFS.comment))

def test_new_class_subsumption():
    expanded=closure(schema,data)
    assert (H.statement,RDF.type,E.ExternalAccountingDescription) in expanded
    assert (H.opening,RDF.type,E.ExternalPositionDescription) in expanded
    assert (H.val,RDF.type,E.ExternalPositionChangeDescription) in expanded

def test_ief1_property_reuse():
    expanded=closure(schema,data)
    assert (H.opening,E.iefPositionReferenceTime,H.t0) in expanded

def test_no_universal_equivalence_or_identity():
    assert not any(any(schema.triples((None,p,None))) for p in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.hasKey))

def test_no_real_world_individuals_in_schema():
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))

def test_snapshot_not_transaction():
    g=closure(schema,data)
    assert (H.opening,RDF.type,E.AccountingTransaction) not in g

def test_val_change_not_transaction():
    g=closure(schema,data)
    assert (H.val,RDF.type,E.AccountingTransaction) not in g

def test_component_does_not_create_export():
    g=closure(schema,data)
    assert (H.component,RDF.type,E.InternationalTradeFlowDescription) not in g

def test_no_world_fact_from_reconciliation():
    g=closure(schema,data)
    assert (H.reconciliation,RDF.type,E.ScientificResult) not in g

def test_numeric_equal_case():
    r=reconcile(data,H.reconciliation)
    assert r['status']=='balanced' and r['residual']=='0'

def test_numeric_mismatch_case():
    r=reconcile(data,H.discrepancy)
    assert r['status']=='discrepancy' and r['residual']=='15'

def test_missing_not_zero():
    assert reconcile(data,H.incomplete)['status']=='not_evaluable'

def test_unknown_convention_fails_closed():
    g=Graph();g+=data
    g.set((H.reconciliation,E.ief3EquationConvention,Literal('unknown')))
    assert reconcile(g,H.reconciliation)['status']=='not_evaluable'

def test_mixed_conventions_fail_closed():
    g=Graph();g+=data
    g.add((H.reconciliation,E.ief3EquationConvention,Literal('alternative')))
    assert reconcile(g,H.reconciliation)['status']=='not_evaluable'

def test_context_required():
    g=Graph();g+=data
    g.remove((H.reconciliation,E.ief3ReconciliationContext,None))
    assert reconcile(g,H.reconciliation)['status']=='not_evaluable'

def test_non_decimal_amount_fails_closed():
    g=Graph();g+=data
    g.set((H.reconciliation,E.ief3ValuationAmount,Literal('15')))
    assert reconcile(g,H.reconciliation)['status']=='not_evaluable'

def test_double_valuations_fail_closed():
    g=Graph();g+=data
    g.add((H.reconciliation,E.ief3ValuationAmount,Literal('20',datatype=XSD.decimal)))
    assert reconcile(g,H.reconciliation)['status']=='not_evaluable'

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

def test_conditional_relation_not_world_classification():
    g=closure(schema,data)
    assert (H.statement,RDF.type,E.EconomicActivity) not in g

def test_representation_is_not_national_account_without_mapping():
    g=closure(schema,data)
    assert (H.statement,RDF.type,E.NationalAccount) not in g
