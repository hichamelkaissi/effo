"""Accounting Phase 3: recognition lifecycle and presentation, source-led, adversarial."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph, Namespace, RDF, OWL, RDFS, SH, Literal, XSD, URIRef
from rdflib.plugins.sparql.parser import parseQuery
from scripts.check_accounting_profiles import check_phase3 as check
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
P=Namespace('urn:effo:accounting-phase3-synthetic/')
FIX='tests/fixtures/domains/accounting_phase3_positive.ttl'
NEW='ontology/domains/accounting/accounting-recognition-presentation.ttl'
SHAPES='constraints/domains/accounting/accounting-recognition-presentation.ttl'
def fixture():return Graph().parse(ROOT/FIX,format='turtle')
def shapes():return Graph().parse(ROOT/SHAPES,format='turtle')
def ontology():
 g=Graph()
 for p in [NEW,'ontology/domains/accounting/accounting-period-allocation-measurement.ttl',
           'ontology/domains/accounting/accounting-ledger-reporting.ttl',
           'ontology/core/measurement.ttl','ontology/foundations/context.ttl']:
  g.parse(ROOT/p,format='turtle')
 return g
def real_conforms(g):
 from pyshacl import validate
 sg=shapes()
 for p in ('constraints/domains/accounting/accounting-ledger-reporting.ttl',
           'constraints/core/measurement.ttl','constraints/quantities.ttl','constraints/temporal.ttl'):
  sg.parse(ROOT/p,format='turtle')
 result,_,report=validate(data_graph=g,shacl_graph=sg,ont_graph=ontology(),inference='rdfs',advanced=True)
 return bool(result),str(report)

def test_44_document_closure_and_historical_42_lock():
 assert check()==(44,14)
 from scripts.check_accounting_profiles import check_phase2 as old
 assert old()==(42,16)

def test_release_is_domain_independent_and_frozen():
 g=Graph().parse(ROOT/NEW,format='turtle')
 root=URIRef('https://w3id.org/effo/ontology/domains/accounting-recognition-presentation')
 assert set(map(str,g.objects(root,OWL.imports)))=={'https://w3id.org/effo/ontology/domains/accounting-period-allocation-measurement'}
 assert not list(g.triples((None,OWL.equivalentClass,None)))
 assert not list(g.triples((None,OWL.equivalentProperty,None)))
 assert not list(g.triples((None,OWL.sameAs,None)))

def test_derecognition_without_replacement_and_initial_without_predecessor():
 g=fixture()
 assert (P.derecognition,E.accountingRecognitionTransitionTransBefore,P.prior) in g
 assert not list(g.objects(P.derecognition,E.accountingRecognitionTransitionTransAfter))
 assert (P.initial,E.accountingRecognitionTransitionTransAfter,P.later) in g
 assert not list(g.objects(P.initial,E.accountingRecognitionTransitionTransBefore))
 assert (P.prior,RDF.type,E.AccountingRecognitionRecord) in g

def test_narrative_line_allowed_without_numeric_measurement():
 g=fixture()
 assert (P.statement,E.accountingFinancialStatementLine,P.child) in g
 assert not list(g.objects(P.child,E.accountingStatementLineMeasurement))

def test_no_hardcoded_reporting_kinds_or_account_categories():
 sh=shapes()
 assert not list(sh.triples((None,SH['in'],None)))
 assert not list(sh.triples((None,SH.hasValue,None)))
 assert (E.AccountingRecognitionTransition,RDFS.subClassOf,E.InformationContent) in Graph().parse(ROOT/NEW,format='turtle')

@pytest.mark.parametrize('shape,subject,predicate,expected',[
 ('AccountingRecognitionTransitionShape','transition','accountingRecognitionTransitionTransFramework',1),
 ('AccountingRecognitionTransitionShape','transition','accountingRecognitionTransitionTransBefore',1),
 ('AccountingStatementRelationShape','relationship','accountingStatementRelationRelParentLine',1),
 ('AccountingStatementRelationShape','relationship','accountingStatementRelationRelChildLine',1),
])
def test_sparql_query_rules_evaluate_not_just_parse(shape,subject,predicate,expected):
 sh=shapes();items=[str(sh.value(node,SH.select)) for node in sh.objects(E[shape],SH.sparql)]
 assert items
 for q in items:parseQuery(q)
 good=fixture()
 assert all(not list(good.query(q,initBindings={'this':P[subject]})) for q in items)
 wrong=fixture()
 if predicate=='accountingRecognitionTransitionTransFramework':wrong.set((P.transition,E.accountingRecognitionTransitionTransFramework,P.otherFramework))
 elif predicate=='accountingRecognitionTransitionTransBefore':wrong.set((P.transition,E.accountingRecognitionTransitionTransBefore,P.later))
 elif predicate=='accountingStatementRelationRelParentLine':wrong.set((P.relationship,E.accountingStatementRelationRelParentLine,P.unknownLine))
 else:wrong.set((P.relationship,E.accountingStatementRelationRelChildLine,P.parent))
 assert sum(bool(list(wrong.query(q,initBindings={'this':P[subject]}))) for q in items)>=expected

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pinned pySHACL required')
def test_combined_positive_real_engine():
 ok,report=real_conforms(fixture());assert ok,report

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pinned pySHACL required')
@pytest.mark.parametrize('who,path',[
 ('transition','accountingRecognitionTransitionTransFramework'),('transition','accountingRecognitionTransitionTransPeriod'),('transition','accountingRecognitionTransitionTransSource'),
 ('relationship','accountingStatementRelationRelStatement'),('relationship','accountingStatementRelationRelParentLine'),('relationship','accountingStatementRelationRelChildLine'),
 ('relationship','accountingStatementRelationRelSource')])
def test_missing_fields_rejected(who,path):
 g=fixture();g.remove((P[who],E[path],None));ok,report=real_conforms(g)
 assert not ok,(who,path,report)

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pinned pySHACL required')
def test_transition_must_have_before_or_after():
 g=fixture();g.remove((P.transition,E.accountingRecognitionTransitionTransBefore,None));g.remove((P.transition,E.accountingRecognitionTransitionTransAfter,None))
 ok,report=real_conforms(g);assert not ok,report

@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pinned pySHACL required')
def test_new_unfamiliar_relationship_permitted():
 g=fixture();g.set((P.relationship,E.accountingStatementRelationRelKind,Literal('new nonmonetary reporting grouping',datatype=XSD.string)))
 ok,report=real_conforms(g);assert ok,report
