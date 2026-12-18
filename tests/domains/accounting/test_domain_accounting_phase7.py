"""Phase 7: attributed advanced accounting, opt-in arithmetic, epistemic safety."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph, Namespace, Literal, XSD, SH, OWL, RDF
from rdflib.plugins.sparql.parser import parseQuery
from scripts.check_accounting_profiles import check_phase7 as check
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
X=Namespace('urn:effo:accounting-phase7-synthetic/')
FIX='tests/fixtures/domains/accounting_phase7_positive.ttl'
BASE='constraints/domains/accounting/accounting-advanced-assessments.ttl'
OPTIONAL='constraints/benchmarks/accounting/advanced-accounting-arithmetic-examples.ttl'
CASES=[
 ('SimpleConsolidationArithmeticExampleShape',X.consolidation),
 ('SimpleLeaseNonnegativeExampleShape',X.lease),
 ('SimpleProvisionNonnegativeExampleShape',X.provision),
 ('SimpleTaxTemporaryDifferenceExampleShape',X.tax),
 ('SimpleImpairmentRecoverableExampleShape',X.impairment),
]
def graph(path):return Graph().parse(ROOT/path,format='turtle')
def queries(path,shape):
 g=graph(path)
 return [str(g.value(c,SH.select)) for c in g.objects(E[shape],SH.sparql)]
def fails(data,path,shape,subject):
 return any(list(data.query(q,initBindings={'this':subject})) for q in queries(path,shape))
def real_validate(data,optional=False):
 from pyshacl import validate
 sg=graph(BASE)
 if optional:sg.parse(ROOT/OPTIONAL,format='turtle')
 ont=graph('ontology/domains/accounting/accounting-advanced-assessments.ttl')
 return validate(data_graph=data,shacl_graph=sg,ont_graph=ont,inference='rdfs',advanced=True)

def test_release_closure_is_unchanged_plus_two():
 assert check()==(52,41)

def test_no_closed_taxonomy_or_automatic_truth_projections():
 ont=graph('ontology/domains/accounting/accounting-advanced-assessments.ttl')
 assert not list(ont.triples((None,OWL.sameAs,None)))
 assert not list(ont.triples((None,OWL.equivalentClass,None)))
 assert not list(graph(BASE).triples((None,SH['in'],None)))

def test_all_optional_queries_parse_and_accept_positive():
 data=graph(FIX)
 for shape,subject in CASES:
  q=queries(OPTIONAL,shape)
  assert q and all(parseQuery(s) is not None for s in q)
  assert not fails(data,OPTIONAL,shape,subject),shape
 for shape,subject in [('AccountingConsolidationAssessmentShape',X.consolidation),('AccountingLeaseAssessmentShape',X.lease),('AccountingProvisionAssessmentShape',X.provision),('AccountingTaxAssessmentShape',X.tax),('AccountingImpairmentAssessmentShape',X.impairment)]:
  assert not fails(data,BASE,shape,subject)

@pytest.mark.parametrize('quantity,value,shape,subject',[
 ('consolidatedAmount','141.00','SimpleConsolidationArithmeticExampleShape',X.consolidation),
 ('lease_liabilityAmount','-1.00','SimpleLeaseNonnegativeExampleShape',X.lease),
 ('provisionAmount','-1.00','SimpleProvisionNonnegativeExampleShape',X.provision),
 ('tax_differenceAmount','19.00','SimpleTaxTemporaryDifferenceExampleShape',X.tax),
 ('imp_recoverAmount','76.00','SimpleImpairmentRecoverableExampleShape',X.impairment),
 ('imp_lossAmount','21.00','SimpleImpairmentRecoverableExampleShape',X.impairment),
])
def test_opt_in_rejects_invalid_but_generic_does_not(quantity,value,shape,subject):
 data=graph(FIX)
 data.set((X[quantity],E.quantityNumber,Literal(value,datatype=XSD.decimal)))
 assert fails(data,OPTIONAL,shape,subject)
 assert real_validate(data,False)[0] if importlib.util.find_spec('pyshacl') else True

def test_generic_rejects_incompatible_statement_context():
 data=graph(FIX)
 data.set((X.lease,E.advancedAccountingPeriod,X.wrongPeriod))
 assert fails(data,BASE,'AccountingLeaseAssessmentShape',X.lease)

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='Real pySHACL required')
def test_real_pyshacl_positive_and_negative():
 d=graph(FIX)
 assert real_validate(d,True)[0]
 d.set((X.imp_lossAmount,E.quantityNumber,Literal('30.00',datatype=XSD.decimal)))
 assert real_validate(d,False)[0]
 assert not real_validate(d,True)[0]
