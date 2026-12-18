"""Regression for Phase 4: SHACL-SPARQL cannot use VALUES in pySHACL.

The omitted assumption test changes one of four declared kind values to a
second allowed kind. A simple sh:minCount 4 remains satisfied, but full
conditional model coverage must fail.
"""
from pathlib import Path
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, SH
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
C=Namespace('urn:effo:financial-network-clearing-phase4-fixture:')
SHAPES='constraints/domains/financial-networks/financial-network-clearing.ttl'
FIXTURES=('tests/fixtures/financial-networks/financial_network_cross_domain_phase1.ttl',
          'tests/fixtures/financial-networks/financial_network_foundations_phase2.ttl',
          'tests/fixtures/financial-networks/financial_network_clearing_phase4.ttl')

def fixture():
    g=Graph()
    for rel in FIXTURES:g.parse(ROOT/rel,format='turtle')
    return g

def shapes():
    return Graph().parse(ROOT/SHAPES,format='turtle')

def test_en_shapes_use_permitted_sparql_and_preserve_exact_assumption_scope():
    s=shapes()
    queries=[str(q) for q in s.objects(None,SH.select)]
    constraints = {query for node in s.objects(None, SH.sparql)
                   for query in s.objects(node, SH.select)}
    assert len(constraints) == 12
    assert all('VALUES ' not in q.upper() for q in queries)
    relevant=[q for q in queries if 'COUNT(DISTINCT ?kind)' in q]
    assert len(relevant)==1
    assert 'HAVING' in relevant[0]
    g=fixture()
    assert not list(g.query(relevant[0],initBindings={'this':C.enFullModel}))
    g.set((C.simultaneous,E.financialNetworkENAssumptionKind,Literal('limited-liability')))
    assert list(g.query(relevant[0],initBindings={'this':C.enFullModel}))


def test_real_pyshacl_accepts_positive_and_rejects_duplicated_assumption_kind():
    from pyshacl import validate  # hard dependency in CI, not skipped or mocked
    g=fixture()
    passed,_,report=validate(data_graph=g,shacl_graph=shapes(),inference='none',advanced=True,
                             allow_warnings=False,allow_infos=False,abort_on_first=False)
    assert passed,report
    g.set((C.simultaneous,E.financialNetworkENAssumptionKind,Literal('limited-liability')))
    passed,_,report=validate(data_graph=g,shacl_graph=shapes(),inference='none',advanced=True,
                             allow_warnings=False,allow_infos=False,abort_on_first=False)
    assert not passed,report
