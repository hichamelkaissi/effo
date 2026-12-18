"""Independent checks for SHACL RDF-term status semantics and the OWL evidence gate.

pySHACL checks run in Actions; this small SPARQL test catches the specific
plain-literal versus xsd:string mismatch even in offline environments.
"""
import json
from rdflib import Graph, SH, RDF, XSD, Literal
from rdflib.collection import Collection
from scripts.check_accounting_profiles import check_phase9 as check
from scripts.check_diamond_olg_profile import check as historical_diamond_check
from tests.test_epistemic_model_adoption_contract import positive_transfer, E
from tests.test_epistemic_guardian import fixture as guardian_fixture, X
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def _load(path):
 return Graph().parse(ROOT/path,format='turtle')

def _find_rule(shapes, fragment):
 for shape in shapes.subjects(RDF.type,SH.NodeShape):
  for spec in shapes.objects(shape,SH.sparql):
   msg=str(shapes.value(spec,SH.message))
   if fragment in msg:
    return str(shapes.value(spec,SH.select))
 raise AssertionError('Missing rule: '+fragment)

def test_guardian_enum_literals_match_rdf_xsd_string_terms():
 sh=_load('constraints/extensions/epistemology/epistemic-guardian.ttl')
 g=guardian_fixture()
 for path in [E.guardianAuthStatus,E.guardianWarrantDisposition,E.guardianDispositionStatus]:
  values=set(g.objects(None,path))
  assert values
  lists=[set(Collection(sh,li)) for ps in sh.subjects(SH.path,path) for li in sh.objects(ps,SH['in'])]
  assert lists, path
  assert all(v.datatype==XSD.string for items in lists for v in items)
  assert all(v in items for v in values for items in lists)

def test_current_supported_warrant_rule_matches_typed_status():
 sh=_load('constraints/extensions/epistemology/epistemic-guardian.ttl')
 query=_find_rule(sh,'Supporting inferential warrants require an identifiable')
 g=guardian_fixture()
 g.set((X.resilienceWarrant,E.guardianWarrantDisposition,Literal('supported',datatype=XSD.string)))
 g.remove((X.resilienceWarrant,E.guardianWarrantEvidence,None))
 assert list(g.query(query,initBindings={'this':X.resilienceWarrant}))

def test_current_transfer_rule_matches_typed_status_and_rejects_withdrawn_warrant():
 for kind,shape_file,fragment in [
  ('solow','constraints/domains/macroeconomics/solow-swan-growth.ttl','currently supporting warrant'),
  ('ramsey','constraints/domains/macroeconomics/ramsey-cass-koopmans-growth.ttl','currently supporting, same-context warrant'),
 ]:
  sh=_load(shape_file)
  query=_find_rule(sh,fragment)
  g,ns,stem,transfer,w,claim,ctx,ev=positive_transfer(kind)
  assert list(g.query(query,initBindings={'this':transfer}))==[]
  g.set((w,E.guardianWarrantDisposition,Literal('withdrawn',datatype=XSD.string)))
  assert list(g.query(query,initBindings={'this':transfer})),kind

def test_owl_evidence_contract_matches_current_locked_closure():
 assert historical_diamond_check()[0] == 38
 count,*_=check()
 contract=json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text())
 expected=contract['expected_pass_entries']
 assert f'S1: complete {count}-module specialised import closure' in expected
 assert sum(x.startswith('S1: ') for x in expected)==1


def test_growth_and_guardian_sparql_constraints_parse_and_follow_shacl_rules():
    """All executable SHACL SELECT queries must parse and avoid the prohibited VALUES clause."""
    import re
    from rdflib.plugins.sparql.parser import parseQuery
    for relative in [
        'constraints/domains/macroeconomics/diamond-overlapping-generations-growth.ttl',
        'constraints/domains/macroeconomics/solow-swan-growth.ttl',
        'constraints/domains/macroeconomics/ramsey-cass-koopmans-growth.ttl',
        'constraints/extensions/epistemology/epistemic-guardian.ttl',
    ]:
        shapes = _load(relative)
        for query in shapes.objects(None, SH.select):
            sparql = str(query)
            assert not re.search(r'\bVALUES\b', sparql, re.IGNORECASE), relative
            parseQuery(sparql)


def test_guardian_supported_evidence_requires_source_provenance():
    sh = _load('constraints/extensions/epistemology/epistemic-guardian.ttl')
    query = _find_rule(sh, 'Supporting inferential warrants require an identifiable')
    g = guardian_fixture()
    g.set((X.resilienceWarrant,E.guardianWarrantDisposition,Literal('supported',datatype=XSD.string)))
    assert list(g.query(query,initBindings={'this':X.resilienceWarrant})) == []
    g.remove((X.loanEvidence,E.evidenceSource,None))
    assert list(g.query(query,initBindings={'this':X.resilienceWarrant}))


def test_diamond_model_association_query_matches_both_control_cases():
    """Exercise SHACL-SPARQL with RDFLib, not just the Python fallback checker."""
    from rdflib import Namespace
    sh = _load('constraints/domains/macroeconomics/diamond-overlapping-generations-growth.ttl')
    query = _find_rule(sh, 'Diamond household equations must reference their own model')
    g = _load('tests/fixtures/domains/diamond_olg_positive.ttl')
    diamond = Namespace('urn:effo:diamond-demo/')
    assert list(g.query(query, initBindings={'this': diamond.model})) == []
    g.set((diamond.euler, E.diamondEulerConditionModel, diamond.novelModel))
    assert list(g.query(query, initBindings={'this': diamond.model}))
