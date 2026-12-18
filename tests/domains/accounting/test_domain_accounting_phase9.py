"""Phase 9: cross-phase accounting semantics, traceable acceptance and non-endorsement."""
from pathlib import Path
from rdflib import Graph, Namespace, OWL, RDF, SH, URIRef, Literal
import json, importlib.util
import pytest
from scripts.check_accounting_profiles import check_phase9 as check
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
X=Namespace('urn:effo:accounting-phase9-synthetic/')
DOMAIN_FILES=[
 'ontology/domains/accounting/accounting-ledger-reporting.ttl',
 'ontology/domains/accounting/accounting-period-allocation-measurement.ttl',
 'ontology/domains/accounting/accounting-recognition-presentation.ttl',
 'ontology/domains/accounting/accounting-presentation-disclosure.ttl',
 'ontology/domains/accounting/accounting-integrity-reconciliation.ttl',
 'ontology/domains/accounting/accounting-identities-cashflows.ttl',
 'ontology/domains/accounting/accounting-advanced-assessments.ttl',
 'ontology/domains/accounting/accounting-digital-interoperability.ttl',
]
def parse(path):return Graph().parse(ROOT/path,format='turtle')
def query_violations(graph,shape_path,shape,subject):
 sg=parse(shape_path)
 queries=[str(sg.value(z,SH.select)) for z in sg.objects(E[shape],SH.sparql)]
 return any(bool(list(graph.query(q,initBindings={'this':subject}))) for q in queries)

def test_phase9_closure_and_historical_immutability():
 assert check()==(55,0,22)

def test_competency_matrix_references_real_tests():
 matrix=json.loads((ROOT/'docs/validation/accounting-competency-matrix.json').read_text())
 assert len(matrix['competencies'])==22
 assert check()[2]==22

def test_no_implicit_truth_projection_across_accounting_modules():
 for path in DOMAIN_FILES:
  g=parse(path)
  assert not list(g.triples((None,OWL.sameAs,None))),path
  assert not list(g.triples((None,OWL.equivalentClass,None))),path
  assert not list(g.triples((None,OWL.equivalentProperty,None))),path
  assert not list(g.triples((None,OWL.propertyChainAxiom,None))),path

def test_cross_phase_records_can_coexist_without_identity_collapse():
 all_data=Graph()
 for path in ('tests/fixtures/domains/accounting_phase6_positive.ttl',
              'tests/fixtures/domains/accounting_phase7_positive.ttl',
              'tests/fixtures/domains/accounting_phase8_positive.ttl',
              'tests/fixtures/domains/accounting_phase9_disputed_reports.ttl'):
  all_data+=parse(path)
 assert len(all_data)>100
 assert (X.statementA,RDF.type,E.AccountingFinancialStatement) in all_data
 assert (X.statementB,RDF.type,E.AccountingFinancialStatement) in all_data
 assert not list(all_data.triples((X.statementA,OWL.sameAs,X.statementB)))
 assert not list(all_data.triples((X.statementB,OWL.sameAs,X.statementA)))

def test_disputed_source_reports_remain_distinct():
 data=parse('tests/fixtures/domains/accounting_phase9_disputed_reports.ttl')
 assert data.value(X.reportedA,E.accountingReconciliationAssessmentReported)==X.amountA
 assert data.value(X.reportedB,E.accountingReconciliationAssessmentReported)==X.amountB
 assert data.value(X.amountA,E.quantityNumber)!=data.value(X.amountB,E.quantityNumber)
 for assessment in (X.reportedA,X.reportedB):
  assert not query_violations(data,'constraints/domains/accounting/accounting-integrity-reconciliation.ttl',
                              'AccountingReconciliationAssessmentShape',assessment)
 assert not list(data.triples((None,OWL.sameAs,None)))

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL required')
def test_real_shacl_competing_reports_are_structurally_acceptable():
 from pyshacl import validate
 data=parse('tests/fixtures/domains/accounting_phase9_disputed_reports.ttl')
 shapes=parse('constraints/domains/accounting/accounting-integrity-reconciliation.ttl')
 shapes+=parse('constraints/domains/accounting/accounting-ledger-reporting.ttl')
 ont=parse('ontology/domains/accounting/accounting-integrity-reconciliation.ttl')
 ont+=parse('ontology/domains/accounting/accounting-ledger-reporting.ttl')
 ok,_,report=validate(data_graph=data,shacl_graph=shapes,ont_graph=ont,inference='rdfs',advanced=True)
 assert ok,str(report)
