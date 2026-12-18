"""Accounting interoperability and regression without a fixed chart of accounts."""
from pathlib import Path
import importlib.util, json
import pytest
from rdflib import Graph, Namespace, RDF, OWL, RDFS, Literal, XSD
from scripts.check_accounting_ledger_profile import check

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
A=Namespace('urn:effo:accounting-synthetic/')
FIX=ROOT/'tests/fixtures/domains/accounting_ledger_positive.ttl'
SHAPE=ROOT/'constraints/domains/accounting/accounting-ledger-reporting.ttl'
ONTO=ROOT/'ontology/domains/accounting/accounting-ledger-reporting.ttl'

def graph():return Graph().parse(FIX,format='turtle')

def validate(g):
    from pyshacl import validate as shacl_validate
    vocabulary=Graph().parse(ONTO,format='turtle')
    from rdflib import URIRef
    # Required types and property semantics are present in the EFFO core.
    for p in ('ontology/core/measurement.ttl','ontology/core/financial-instruments.ttl',
              'ontology/foundations/context.ttl','ontology/core/agents.ttl'):
        vocabulary.parse(ROOT/p,format='turtle')
    ok,_,report=shacl_validate(data_graph=g,shacl_graph=Graph().parse(SHAPE,format='turtle'),
        ont_graph=vocabulary,inference='rdfs',advanced=True)
    return bool(ok),str(report)

def test_exact_39_module_lock_and_vocabulary():
    assert check()==(40,24)
    g=Graph().parse(ONTO,format='turtle')
    assert not list(g.subjects(OWL.equivalentClass,None))
    assert not list(g.subjects(OWL.equivalentProperty,None))
    assert not list(g.subjects(OWL.sameAs,None))
    assert (E.AccountingJournalEntry,RDFS.subClassOf,E.InformationContent) in g
    assert (E.AccountingFinancialStatement,RDFS.subClassOf,E.InformationContent) in g

def test_open_ended_account_names_and_framework_scoping():
    g=graph()
    assert (A.incomeAccount,E.accountingLedgerAccountIdentifier,Literal('new-research-income-category',datatype=XSD.string)) in g
    assert (A.entry,E.accountingJournalEntryFramework,A.framework) in g
    assert (A.entry,E.accountingJournalEntryUnderlyingOccurrence,None) not in g
    assert (A.statement,E.accountingFinancialStatementPeriod,A.period) in g
    assert (A.statement,E.accountingFinancialStatementSource,A.source) in g
    # The ledger records information; it does not assert a particular firm's transactions occurred.
    assert (A.entry,RDF.type,E.Occurrence) not in g

def test_positive_fixture_is_turtle():
    assert len(graph())>=25

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL needed')
def test_real_shacl_positive():
    ok,report=validate(graph());assert ok,report

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL needed')
@pytest.mark.parametrize('node,pred',[
    ('entry','accountingJournalEntryFramework'),('entry','accountingJournalEntrySource'),('entry','accountingJournalEntryPosting'),
    ('postingA','accountingPostingAccount'),('postingA','accountingPostingAmount'),
    ('statement','accountingFinancialStatementFramework'),('statement','accountingFinancialStatementPeriod'),
    ('statement','accountingFinancialStatementSource'),('statement','accountingFinancialStatementLine'),
    ('line','accountingStatementLineCaption')])
def test_required_record_fields(node,pred):
    g=graph();g.remove((A[node],E[pred],None));ok,report=validate(g)
    assert not ok,(node,pred,report)

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL needed')
def test_arbitrary_additional_account_is_permitted():
    g=graph();g.add((A.unfamiliar,RDF.type,E.AccountingLedgerAccount));
    g.add((A.unfamiliar,E.accountingLedgerAccountIdentifier,Literal('innovative-reporting-classification',datatype=XSD.string)))
    ok,report=validate(g);assert ok,report

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL needed')
def test_invalid_posting_direction_literal_datatype():
    g=graph();g.set((A.postingA,E.accountingPostingDirection,Literal(123)))
    ok,report=validate(g);assert not ok,report


def test_accounting_is_independent_of_growth_ontology():
    from rdflib import URIRef
    accounting=Graph().parse(ONTO,format='turtle')
    oid=URIRef('https://w3id.org/effo/ontology/domains/accounting-ledger-reporting')
    assert set(map(str,accounting.objects(oid,OWL.imports)))=={'https://w3id.org/effo/ontology/core/economic-financial-core'}
    aggregate=Graph().parse(ROOT/'ontology/profiles/effo-current-domain-closure.ttl',format='turtle')
    root=URIRef('https://w3id.org/effo/ontology/profiles/effo-current-domain-closure')
    assert set(map(str,aggregate.objects(root,OWL.imports)))=={
        'https://w3id.org/effo/ontology/domains/diamond-overlapping-generations-growth',
        'https://w3id.org/effo/ontology/domains/accounting-ledger-reporting',
    }
    assert not any(any(aggregate.subjects(RDF.type,t)) for t in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty))


def test_accounting_fixture_reuses_complete_core_measurement_types():
    g=graph()
    assert (A.quantity,E.quantityKind,E.MonetaryAmount) in g
    assert (A.quantity,E.quantityUnit,E.GBP) in g
    assert (A.amount,E.measurementAmount,A.quantity) in g
    for p in (E.measurementSubject,E.measurementContext,E.measurementBasis,E.measurementTime):
        assert g.value(A.amount,p) is not None
    assert (A.period,E.qualificationState,E.Unknown) in g


@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL needed')
def test_accounting_fixture_conforms_with_foundation_measurement_shapes():
    """Never accept an incomplete monetary/temporal fixture just because the accounting-only shapes pass."""
    from pyshacl import validate as shacl_validate
    shapes=Graph().parse(SHAPE,format='turtle')
    for p in ('constraints/core/measurement.ttl','constraints/quantities.ttl','constraints/temporal.ttl'):
        shapes.parse(ROOT/p,format='turtle')
    vocab=Graph()
    for p in ('ontology/domains/accounting/accounting-ledger-reporting.ttl',
              'ontology/core/measurement.ttl','ontology/core/financial-instruments.ttl',
              'ontology/foundations/context.ttl','ontology/core/agents.ttl'):
        vocab.parse(ROOT/p,format='turtle')
    ok,_,report=shacl_validate(data_graph=graph(),shacl_graph=shapes,ont_graph=vocab,
        inference='rdfs',advanced=True)
    assert bool(ok),str(report)


@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL needed')
def test_qualitative_statement_line_needs_no_monetary_measurement():
    """Narrative disclosure items are allowed; quantified figures use the existing monetary-measurement terms."""
    g=graph()
    g.remove((A.line,E.accountingStatementLineMeasurement,None))
    ok,report=validate(g)
    assert ok,report
