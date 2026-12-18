"""Accounting Phase 4: extensibility, historical provenance, optional profiles."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph,Namespace,SH,OWL,RDF,Literal,XSD,URIRef
from rdflib.plugins.sparql.parser import parseQuery
from scripts.check_accounting_profiles import check_phase4 as check
from scripts.check_accounting_profiles import check_phase3 as historical_check
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
X=Namespace('urn:effo:accounting-phase4-synthetic/')
FIX='tests/fixtures/domains/accounting_phase4_positive.ttl'
SHAPES='constraints/domains/accounting/accounting-presentation-disclosure.ttl'
OPTIONAL='constraints/benchmarks/accounting/ifrs18-mpm-disclosure-example.ttl'
def fixture():return Graph().parse(ROOT/FIX,format='turtle')
def shapes():return Graph().parse(ROOT/SHAPES,format='turtle')
def queries(path,shape):
 g=Graph().parse(ROOT/path,format='turtle')
 return [str(g.value(s,SH.select)) for s in g.objects(E[shape],SH.sparql)]
def all_ontology():
 g=Graph()
 for p in ('ontology/domains/accounting/accounting-presentation-disclosure.ttl',
           'ontology/domains/accounting/accounting-recognition-presentation.ttl',
           'ontology/domains/accounting/accounting-ledger-reporting.ttl',
           'ontology/domains/accounting/accounting-period-allocation-measurement.ttl',
           'ontology/core/measurement.ttl','ontology/foundations/context.ttl'):
  g.parse(ROOT/p,format='turtle')
 return g
def real_conforms(data,optional=False):
 from pyshacl import validate
 sg=shapes()
 if optional:sg.parse(ROOT/OPTIONAL,format='turtle')
 res,_,report=validate(data_graph=data,shacl_graph=sg,ont_graph=all_ontology(),inference='rdfs',advanced=True)
 return bool(res),str(report)
def test_new_profile_preserves_prior_versions():
 assert check()==(46,13)
 assert historical_check()==(44,14)
def test_independent_domain_and_opt_in_profile():
 g=Graph().parse(ROOT/'ontology/domains/accounting/accounting-presentation-disclosure.ttl',format='turtle')
 iri=URIRef('https://w3id.org/effo/ontology/domains/accounting-presentation-disclosure')
 assert set(map(str,g.objects(iri,OWL.imports)))=={'https://w3id.org/effo/ontology/domains/accounting-recognition-presentation'}
 assert not list(g.triples((None,OWL.equivalentClass,None)))
 assert not list(g.triples((None,OWL.sameAs,None)))
 assert not list(shapes().triples((None,SH['in'],None)))
def test_positive_and_unfamiliar_topic_preserved():
 g=fixture()
 assert (X.disclosure,E.accountingDisclosureRecordTopic,Literal('Unfamiliar disclosure subject',datatype=XSD.string)) in g
 assert (X.assessment,E.accountingPresentationAssessmentConvention,Literal('new reporting approach',datatype=XSD.string)) in g
@pytest.mark.parametrize('shape,subject,predicate',[
 ('AccountingDisclosureRecordShape','disclosure','accountingDisclosureRecordLine'),
 ('AccountingPresentationAssessmentShape','assessment','accountingPresentationAssessmentFramework')])
def test_sparql_rules_execute(shape,subject,predicate):
 qq=queries(SHAPES,shape)
 assert qq
 valid=fixture()
 for q in qq:
  parseQuery(q)
  assert not list(valid.query(q,initBindings={'this':X[subject]})),q
 invalid=fixture()
 if predicate=='accountingDisclosureRecordLine':invalid.set((X.disclosure,E.accountingDisclosureRecordLine,X.foreignLine))
 else:invalid.set((X.assessment,E.accountingPresentationAssessmentFramework,X.otherFramework))
 assert any(list(invalid.query(q,initBindings={'this':X[subject]})) for q in qq)
def test_optional_ifrs18_rule_is_not_default_and_executes():
 q=queries(OPTIONAL,'IFRS18MPMExampleShape')[0]
 parseQuery(q)
 g=fixture()
 g.set((X.disclosure,E.accountingDisclosureRecordTopic,Literal('management-defined performance measure',datatype=XSD.string)))
 assert not list(g.query(q,initBindings={'this':X.disclosure}))
 g.remove((X.disclosure,E.accountingDisclosureRecordLine,None))
 assert list(g.query(q,initBindings={'this':X.disclosure}))
 assert (E.IFRS18MPMExampleShape,RDF.type,SH.NodeShape) not in shapes()
@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL needed')
def test_positive_real_engine():
 ok,report=real_conforms(fixture());assert ok,report
@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL needed')
@pytest.mark.parametrize('who,path',[
 ('disclosure','accountingDisclosureRecordStatement'),('disclosure','accountingDisclosureRecordSource'),
 ('assessment','accountingPresentationAssessmentStatement'),('assessment','accountingPresentationAssessmentFramework'),
 ('assessment','accountingPresentationAssessmentSource')])
def test_missing_required_fields_rejected(who,path):
 g=fixture();g.remove((X[who],E[path],None));ok,report=real_conforms(g)
 assert not ok,(who,path,report)
@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='real pySHACL needed')
def test_optional_profile_rejects_only_when_selected():
 g=fixture();g.set((X.disclosure,E.accountingDisclosureRecordTopic,Literal('management-defined performance measure',datatype=XSD.string)))
 g.remove((X.disclosure,E.accountingDisclosureRecordLine,None))
 ok,report=real_conforms(g,False);assert ok,report
 ok,report=real_conforms(g,True);assert not ok,report
