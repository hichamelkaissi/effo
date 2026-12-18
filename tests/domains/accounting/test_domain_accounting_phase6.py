"""Phase 6 source-independent focused checks; CI must also run pySHACL and HermiT."""
from pathlib import Path
import importlib.util
from rdflib import Graph, Namespace, SH, Literal, OWL, RDF, URIRef, XSD
from rdflib.plugins.sparql.parser import parseQuery
import pytest
from scripts.check_accounting_profiles import check_phase6 as check

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:accounting-phase6-synthetic/')
FIX = 'tests/fixtures/domains/accounting_phase6_positive.ttl'
BASE = 'constraints/domains/accounting/accounting-identities-cashflows.ttl'
OPTIONAL = 'constraints/benchmarks/accounting/statement-identities-cashflow-example.ttl'

def graph(relative):
    return Graph().parse(ROOT / relative, format='turtle')

def queries(path, shape):
    g = graph(path)
    return [str(g.value(s, SH.select)) for s in g.objects(E[shape], SH.sparql)]

def failures(data, path, shape, subject):
    return [list(data.query(query, initBindings={'this': subject})) for query in queries(path, shape)]

def real_validate(data, optional=False):
    from pyshacl import validate
    sg = graph(BASE)
    if optional: sg.parse(ROOT / OPTIONAL, format='turtle')
    ont = graph('ontology/domains/accounting/accounting-identities-cashflows.ttl')
    return validate(data_graph=data, shacl_graph=sg, ont_graph=ont, inference='rdfs', advanced=True)

def test_import_closure_and_unique_terms():
    assert check() == (50, 22)

def test_ontology_terms_documented_and_no_arithmetic_axioms():
    ont = graph('ontology/domains/accounting/accounting-identities-cashflows.ttl')
    assert not list(ont.triples((None, OWL.equivalentClass, None)))
    assert not list(ont.triples((None, OWL.sameAs, None)))
    assert not list(graph(BASE).triples((None, SH['in'], None)))

def test_opt_in_queries_parse_and_synthetic_positive():
    data = graph(FIX)
    for file, shape, subject in [(BASE,'AccountingStatementIdentityAssessmentShape',X.identity),
                                 (BASE,'AccountingStockFlowBridgeShape',X.bridge),
                                 (OPTIONAL,'ExactMonetaryIdentityExampleShape',X.identity),
                                 (OPTIONAL,'ExactCashFlowBridgeExampleShape',X.bridge)]:
        q = queries(file, shape)
        assert q
        for s in q: parseQuery(s)
        assert not any(failures(data,file,shape,subject)), (shape, failures(data,file,shape,subject))

@pytest.mark.parametrize('change,shape,subject', [
    ('wrong-identity','ExactMonetaryIdentityExampleShape',X.identity),
    ('wrong-bridge','ExactCashFlowBridgeExampleShape',X.bridge),
    ('wrong-currency','ExactCashFlowBridgeExampleShape',X.bridge),
])
def test_optional_profiles_reject_bad_numbers_without_affecting_generic(change,shape,subject):
    data=graph(FIX)
    if change=='wrong-identity': data.set((X.equity,E.quantityNumber,Literal('51.00',datatype=XSD.decimal)))
    if change=='wrong-bridge': data.set((X.closing,E.quantityNumber,Literal('86.00',datatype=XSD.decimal)))
    if change=='wrong-currency': data.set((X.closing,E.quantityUnit,E.USD))
    assert any(failures(data,OPTIONAL,shape,subject))
    generic='AccountingStatementIdentityAssessmentShape' if subject==X.identity else 'AccountingStockFlowBridgeShape'
    assert not any(failures(data,BASE,generic,subject))

def test_general_profile_rejects_wrong_context():
    data=graph(FIX)
    data.set((X.identity,E.accountingStatementIdentityAssessmentPeriod,X.anotherPeriod))
    assert any(failures(data,BASE,'AccountingStatementIdentityAssessmentShape',X.identity))

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pySHACL required')
def test_pyshacl_positive_and_negative():
    data=graph(FIX)
    assert real_validate(data,True)[0]
    data.set((X.closing,E.quantityNumber,Literal('86.00',datatype=XSD.decimal)))
    assert real_validate(data,False)[0]
    assert not real_validate(data,True)[0]
