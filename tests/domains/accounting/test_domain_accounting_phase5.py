"""Phase 5: generic reconciliation plus explicitly selected integrity benchmarks."""
import importlib.util
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, Literal, SH, OWL, XSD, URIRef
from rdflib.plugins.sparql.parser import parseQuery
from scripts.check_accounting_profiles import check_phase5 as check
from scripts.check_accounting_profiles import check_phase4 as historical_check

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:accounting-phase5-synthetic/')
FIX = 'tests/fixtures/domains/accounting_phase5_positive.ttl'
BASE = 'constraints/domains/accounting/accounting-integrity-reconciliation.ttl'
OPTIONAL = 'constraints/benchmarks/accounting/double-entry-and-reconciliation-example.ttl'

def fixture():
    return Graph().parse(ROOT / FIX, format='turtle')

def shapes(path):
    return Graph().parse(ROOT / path, format='turtle')

def queries(path, name):
    g = shapes(path)
    return [str(g.value(c, SH.select)) for c in g.objects(E[name], SH.sparql)]

def violations(data, path, name, subject):
    return [list(data.query(q, initBindings={'this': subject})) for q in queries(path, name)]

def real_validate(data, opt_in=False):
    from pyshacl import validate
    sg = shapes(BASE)
    if opt_in:
        sg.parse(ROOT / OPTIONAL, format='turtle')
    ontology = Graph()
    for file in ('ontology/domains/accounting/accounting-integrity-reconciliation.ttl',
                 'ontology/domains/accounting/accounting-ledger-reporting.ttl',
                 'ontology/domains/accounting/accounting-presentation-disclosure.ttl',
                 'ontology/core/measurement.ttl', 'ontology/foundations/context.ttl'):
        ontology.parse(ROOT / file, format='turtle')
    conforms, _, report = validate(data_graph=data, shacl_graph=sg,
                                    ont_graph=ontology, inference='rdfs', advanced=True)
    return bool(conforms), str(report)

def test_versioned_import_closure_keeps_historical_profile():
    assert check() == (48, 8)
    assert historical_check() == (46, 13)

def test_new_domain_is_not_a_fixed_chart_of_accounts_or_a_compliance_profile():
    g = Graph().parse(ROOT / 'ontology/domains/accounting/accounting-integrity-reconciliation.ttl')
    assert not list(g.triples((None, OWL.equivalentClass, None)))
    assert not list(g.triples((None, OWL.sameAs, None)))
    assert not list(shapes(BASE).triples((None, SH['in'], None)))
    assert (X.cashAccount, E.accountingLedgerAccountIdentifier, Literal('unfamiliar_cash', datatype=XSD.string)) in fixture()

def test_queries_parse_and_accept_synthetic_positive():
    g = fixture()
    for path, name, subject in [(BASE, 'AccountingReconciliationAssessmentShape', X.assessment),
                                (OPTIONAL, 'ConventionalDoubleEntryExampleShape', X.entry),
                                (OPTIONAL, 'NumericAccountingReconciliationExampleShape', X.assessment)]:
        q = queries(path, name)
        assert q
        for query in q:
            assert 'VALUES' not in query.upper()
            parseQuery(query)
        assert not any(violations(g, path, name, subject))

def test_different_reporting_framework_rejected_by_general_profile():
    g = fixture()
    g.set((X.assessment, E.accountingReconciliationAssessmentFramework, X.differentFramework))
    assert any(violations(g, BASE, 'AccountingReconciliationAssessmentShape', X.assessment))

def test_wrong_accounting_period_rejected_by_general_profile():
    g = fixture()
    g.set((X.assessment, E.accountingReconciliationAssessmentPeriod, X.anotherPeriod))
    assert any(violations(g, BASE, 'AccountingReconciliationAssessmentShape', X.assessment))

@pytest.mark.parametrize('change,expected_index', [
    ('unequal', 3), ('mixed-currency', 2), ('wrong-direction', 1), ('one-posting', 0), ('negative-amount', 1),
])
def test_optional_double_entry_detects_specific_failure(change, expected_index):
    g = fixture()
    if change == 'unequal':
        g.set((X.cAmount, E.quantityNumber, Literal('120.00', datatype=XSD.decimal)))
    elif change == 'mixed-currency':
        g.set((X.cAmount, E.quantityUnit, E.USD))
    elif change == 'wrong-direction':
        g.set((X.postCredit, E.accountingPostingDirection, Literal('other', datatype=XSD.string)))
    elif change == 'one-posting':
        g.remove((X.entry, E.accountingJournalEntryPosting, X.postCredit))
    elif change == 'negative-amount':
        g.set((X.cAmount, E.quantityNumber, Literal('-125.00', datatype=XSD.decimal)))
    failures = violations(g, OPTIONAL, 'ConventionalDoubleEntryExampleShape', X.entry)
    assert len(failures) == 4
    assert failures[expected_index], change
    # No conventional double-entry equality has leaked into general validation.
    assert not any(violations(g, BASE, 'AccountingReconciliationAssessmentShape', X.assessment))

def test_reconciliation_difference_and_currency_mismatch_only_in_optional_profile():
    for change in ('amount', 'currency'):
        g = fixture()
        if change == 'amount':
            g.set((X.cAmount, E.quantityNumber, Literal('120.00', datatype=XSD.decimal)))
        else:
            g.set((X.cAmount, E.quantityUnit, E.USD))
        assert any(violations(g, OPTIONAL, 'NumericAccountingReconciliationExampleShape', X.assessment)), change
        assert not any(violations(g, BASE, 'AccountingReconciliationAssessmentShape', X.assessment)), change

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None, reason='real pySHACL required')
def test_real_pyshacl_positive_both_profiles():
    for opt in (False, True):
        ok, report = real_validate(fixture(), opt)
        assert ok, report

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None, reason='real pySHACL required')
def test_real_pyshacl_general_profile_rejects_missing_provenance():
    g = fixture()
    g.remove((X.assessment, E.accountingReconciliationAssessmentSource, None))
    ok, report = real_validate(g, False)
    assert not ok, report

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None, reason='real pySHACL required')
def test_real_pyshacl_optional_balancing_rejects_unbalanced_posting():
    g = fixture()
    g.set((X.cAmount, E.quantityNumber, Literal('120.00', datatype=XSD.decimal)))
    ok, report = real_validate(g, False)
    assert ok, report
    ok, report = real_validate(g, True)
    assert not ok, report
