"""Source-led accounting phase 2: preserves historical ontology and tests novel accounting conventions."""
import importlib.util
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, XSD, URIRef
from scripts.check_accounting_profiles import check_phase2 as check
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
A=Namespace('urn:effo:accounting-phase2-synthetic/')
F='tests/fixtures/domains/accounting_phase2_positive.ttl'
NEW='ontology/domains/accounting/accounting-period-allocation-measurement.ttl'
SH='constraints/domains/accounting/accounting-period-allocation-measurement.ttl'

def graph():return Graph().parse(ROOT/F,format='turtle')

def shapes():return Graph().parse(ROOT/SH,format='turtle')

def ontology():
 g=Graph().parse(ROOT/NEW,format='turtle')
 for p in ('ontology/domains/accounting/accounting-ledger-reporting.ttl','ontology/core/measurement.ttl',
           'ontology/foundations/context.ttl','ontology/core/agents.ttl'):
  g.parse(ROOT/p,format='turtle')
 return g

def real_conforms(g):
 from pyshacl import validate
 sg=shapes()
 for p in ('constraints/domains/accounting/accounting-ledger-reporting.ttl',
           'constraints/core/measurement.ttl','constraints/quantities.ttl','constraints/temporal.ttl'):
  sg.parse(ROOT/p,format='turtle')
 ok,_,report=validate(data_graph=g,shacl_graph=sg,ont_graph=ontology(),inference='rdfs',advanced=True)
 return bool(ok),str(report)

def test_exact_42_document_release_lock():assert check()==(42,16)

def test_open_ended_accounting_without_new_framework_classes():
 g=graph()
 assert (A.allocation,E.accountingPeriodAllocationCashPeriod,A.cashPeriod) in g
 assert (A.assessment,E.accountingMeasurementAssessmentUncertainty,Literal('Measurement uncertainty remains unresolved.',datatype=XSD.string)) in g
 assert (A.recognition,E.recognitionFramework,A.framework) in g
 assert (A.measurement,E.measurementBasis,A.basis) in g
 assert (A.subject,RDF.type,E.Entity) in g


def test_reuses_core_terms_without_misclassifying_economic_events():
 g=Graph().parse(ROOT/NEW,format='turtle')
 assert (E.AccountingPeriodAllocation,RDFS.subClassOf,E.InformationContent) in g
 assert (E.AccountingMeasurementAssessment,RDFS.subClassOf,E.InformationContent) in g
 assert not list(g.triples((None,OWL.equivalentClass,None)))
 assert not list(g.triples((None,OWL.sameAs,None)))
 assert not list(g.triples((None,OWL.equivalentProperty,None)))
 assert (A.allocation,RDF.type,E.Occurrence) not in graph()

def test_aggregation_is_not_cross_domain_semantic_dependency():
 g=Graph().parse(ROOT/NEW,format='turtle')
 assert set(map(str,g.objects(URIRef('https://w3id.org/effo/ontology/domains/accounting-period-allocation-measurement'),OWL.imports)))=={
  'https://w3id.org/effo/ontology/domains/accounting-ledger-reporting'}

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL required')
def test_combined_real_pyshacl_positive():
 ok,report=real_conforms(graph());assert ok,report

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL required')
@pytest.mark.parametrize('node,path',[
 ('allocation','accountingPeriodAllocationFramework'),('allocation','accountingPeriodAllocationSource'),
 ('allocation','accountingPeriodAllocationRecognisedPeriod'),('assessment','accountingMeasurementAssessmentFramework'),
 ('assessment','accountingMeasurementAssessmentSource'),('assessment','accountingMeasurementAssessmentPeriod'),
 ('assessment','accountingMeasurementAssessmentMeasurement')])
def test_missing_required_fields(node,path):
 g=graph();g.remove((A[node],E[path],None))
 ok,report=real_conforms(g);assert not ok,(node,path,report)

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL required')
@pytest.mark.parametrize('node,predicate',[
 ('allocation','accountingPeriodAllocationFramework'),('assessment','accountingMeasurementAssessmentFramework')])
def test_cross_framework_link_rejected(node,predicate):
 g=graph();g.set((A[node],E[predicate],A.secondFramework))
 ok,report=real_conforms(g);assert not ok,(node,report)

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL required')
def test_no_cash_period_and_no_recognition_link_are_permitted():
 g=graph();g.remove((A.allocation,E.accountingPeriodAllocationCashPeriod,None));g.remove((A.allocation,E.accountingPeriodAllocationRecognition,None))
 g.remove((A.assessment,E.accountingMeasurementAssessmentRecognition,None))
 ok,report=real_conforms(g);assert ok,report

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL required')
def test_new_framework_and_measurement_basis_are_permitted():
 g=graph();g.add((A.futureBasis,RDF.type,E.MeasurementBasis))
 g.set((A.measurement,E.measurementBasis,A.futureBasis))
 g.add((A.futureFramework,RDF.type,E.AccountingFramework))
 g.set((A.allocation,E.accountingPeriodAllocationFramework,A.futureFramework))
 g.set((A.assessment,E.accountingMeasurementAssessmentFramework,A.futureFramework))
 g.set((A.recognition,E.recognitionFramework,A.futureFramework))
 ok,report=real_conforms(g);assert ok,report


def test_historical_40_document_profile_remains_unchanged():
 from scripts.check_accounting_ledger_profile import check as old_check
 assert old_check()==(40,24)

def test_historical_phase2_lock_and_current_release_evidence_are_separate():
 import json
 from scripts.check_accounting_profiles import check_phase2 as historical_check
 from scripts.check_accounting_profiles import check_phase9 as current_check
 assert historical_check()==(42,16)
 count,*_=current_check()
 contract=json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text())
 assert f'S1: complete {count}-module specialised import closure' in contract['expected_pass_entries']
 assert sum(x.startswith('S1: complete') for x in contract['expected_pass_entries'])==1


def test_sparql_framework_guards_execute_on_typed_positive_and_negative_cases():
 """Real RDFLib execution is mandatory even without pySHACL; avoid silent SPARQL failures."""
 from rdflib import SH
 sg=shapes()
 for shape_name, node_name, predicate in [
   ('AccountingPeriodAllocationShape','allocation','accountingPeriodAllocationFramework'),
   ('AccountingMeasurementAssessmentShape','assessment','accountingMeasurementAssessmentFramework'),
 ]:
  queries=[str(sg.value(b,SH.select)) for b in sg.objects(E[shape_name],SH.sparql)]
  assert len(queries)==1
  query=queries[0]
  good=graph()
  assert list(good.query(query,initBindings={'this':A[node_name]}))==[]
  wrong=graph()
  wrong.set((A[node_name],E[predicate],A.secondFramework))
  assert len(list(wrong.query(query,initBindings={'this':A[node_name]})))==1
