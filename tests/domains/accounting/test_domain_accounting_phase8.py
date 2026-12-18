"""Phase 8: attributed taxonomy interoperability, no trust-by-tag inference."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph, Namespace, URIRef, Literal, SH, RDF, OWL, XSD
from rdflib.plugins.sparql.parser import parseQuery
from scripts.check_accounting_profiles import check_phase8 as check
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
X=Namespace('urn:effo:accounting-phase8-synthetic/')
FIX='tests/fixtures/domains/accounting_phase8_positive.ttl'
BASE='constraints/domains/accounting/accounting-digital-interoperability.ttl'
OPTIONAL='constraints/benchmarks/accounting/digital-taxonomy-tagging-example.ttl'
def graph(path):return Graph().parse(ROOT/path,format='turtle')
def queries(path,shape):
 g=graph(path)
 return [str(g.value(c,SH.select)) for c in g.objects(E[shape],SH.sparql)]
def fails(data,path,shape,subject):
 return any(bool(list(data.query(q,initBindings={'this':subject}))) for q in queries(path,shape))
def real_validation(data,opt=False):
 from pyshacl import validate
 sg=graph(BASE)
 if opt:sg.parse(ROOT/OPTIONAL,format='turtle')
 return validate(data_graph=data,shacl_graph=sg,ont_graph=graph('ontology/domains/accounting/accounting-digital-interoperability.ttl'),inference='rdfs',advanced=True)
def test_release_closure():assert check()==(54,35)
def test_taxonomy_mapping_cannot_entail_truth_or_equivalence():
 g=graph('ontology/domains/accounting/accounting-digital-interoperability.ttl')
 assert not list(g.triples((None,OWL.sameAs,None)))
 assert not list(g.triples((None,OWL.equivalentClass,None)))
 assert not list(g.triples((None,OWL.equivalentProperty,None)))
 assert all(str(s).startswith('https://w3id.org/effo/') for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for s in g.subjects(RDF.type,typ))
def test_queries_parse_and_positive_data():
 data=graph(FIX)
 for path,shape,subject in [(BASE,'AccountingTaxonomyMappingShape',X.mapping),(BASE,'AccountingTaggedFactShape',X.fact),(OPTIONAL,'MonetaryTaggedFactExampleShape',X.fact)]:
  assert queries(path,shape)
  for q in queries(path,shape):parseQuery(q)
  assert not fails(data,path,shape,subject)
def test_wrong_statement_line_rejected():
 data=graph(FIX);data.remove((X.statement,E.accountingFinancialStatementLine,X.line))
 assert fails(data,BASE,'AccountingTaxonomyMappingShape',X.mapping)
def test_wrong_framework_rejected():
 data=graph(FIX);data.set((X.mapping,E.accountingTaxonomyMappingFramework,X.otherFramework))
 assert fails(data,BASE,'AccountingTaxonomyMappingShape',X.mapping)
def test_wrong_mapping_period_rejected():
 data=graph(FIX);data.set((X.mapping,E.accountingTaxonomyMappingPeriod,X.otherPeriod))
 assert fails(data,BASE,'AccountingTaggedFactShape',X.fact)
def test_missing_monetary_unit_only_optional():
 data=graph(FIX);data.remove((X.amount,E.quantityUnit,E.GBP))
 assert fails(data,OPTIONAL,'MonetaryTaggedFactExampleShape',X.fact)
 assert not fails(data,BASE,'AccountingTaggedFactShape',X.fact)
def test_unknown_taxonomy_identifier_allowed_in_generic_model():
 data=graph(FIX);data.set((X.release,E.accountingTaxonomyReleaseIdentifier,Literal('unknown-new-taxonomy',datatype=XSD.string)))
 assert not fails(data,BASE,'AccountingTaxonomyMappingShape',X.mapping)
@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL required')
def test_real_pyshacl_positive_and_negative():
 data=graph(FIX)
 assert real_validation(data,True)[0]
 data.remove((X.mapping,E.accountingTaxonomyMappingSource,X.reportSource))
 assert not real_validation(data,False)[0]
