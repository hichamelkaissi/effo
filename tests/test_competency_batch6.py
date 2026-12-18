from scripts.release_inventory import foundation_inventory
"""Partial contracts: explicit graph semantics, not formal non-entailment."""
import json
from pathlib import Path
from copy import deepcopy
import pytest
from rdflib import Graph, RDF, OWL, Namespace, Literal
from rdflib.compare import isomorphic
from scripts.atomic_interface import atomic_view
from scripts.lossless_rdf import export_turtle
from scripts.validate_expressions import E, Invalid, parse
from scripts.validate_temporal import DATE, membership, read_extent
from test_competency_batch3 import fixture, registry, compound, F, T
ROOT=Path(__file__).resolve().parents[1]
B=Namespace(str(E)+'fixture/batch6/')


def test_cq01_roles_independent_of_stance():
    g=fixture('context_positive')
    for a,b,r in [(B.a,B.lender,B.creditor),(B.b,B.borrower,B.debtor)]:
        for p,o in [(RDF.type,E.RoleAssignment),(E.roleBearer,b),(E.roleType,r),(E.assignmentContext,B.obligation)]: g.add((a,p,o))
    g.add((B.loan,RDF.type,E.Occurrence)); g.add((B.obligation,RDF.type,E.RelationOccurrence))
    g.set((F.atom,E.subjectResource,B.loan))
    def roles(): return {(g.value(a,E.roleBearer),g.value(a,E.roleType)) for a in g.subjects(E.assignmentContext,B.obligation)}
    assert roles()=={(B.lender,B.creditor),(B.borrower,B.debtor)}
    assert len({B.loan,B.obligation,F.prop,F.a1})==4
    g.set((F.a1,E.stance,E.Denied)); assert roles()=={(B.lender,B.creditor),(B.borrower,B.debtor)}


def test_cq15_expired_rule_temporal_component():
    g=fixture('temporal_positive')+fixture('context_positive'); g.set((F.prop,E.hasValidity,T.year))
    assert membership(read_extent(g,g.value(F.prop,E.hasValidity)),'2025-02-01',DATE)=='DefiniteOutside'
    assert (F.prop,RDF.type,E.Proposition) in g


def test_cq17_shared_identity_contexts():
    g=Graph()
    for a,r,c in [(B.a,B.asset,B.accounting),(B.b,B.liability,B.banking)]:
        for p,o in [(RDF.type,E.RoleAssignment),(E.roleBearer,B.obligation),(E.roleType,r),(E.assignmentContext,c)]: g.add((a,p,o))
    assert set(g.subjects(E.roleBearer,B.obligation))=={B.a,B.b}
    assert {g.value(a,E.roleType) for a in g.subjects(E.roleBearer,B.obligation)}=={B.asset,B.liability}
    assert (B.asset,OWL.sameAs,B.liability) not in g


def test_cq47_contextual_categories():
    g=fixture('science_positive'); s=Namespace(str(E)+'fixture/science/')
    assert set(g.subjects(E.roleContent,s.p))=={s.role1,s.role2}
    assert {g.value(a,E.scientificRole) for a in g.subjects(E.roleContent,s.p)}=={E.AssumptionRole,E.HypothesisRole}
    assert set(g.objects(s.p,RDF.type))=={E.Proposition}
    assert g.value(s.assertion,E.stance) is None


def test_cq59_temporal_exclusion_only():
    g=fixture('temporal_positive')
    assert membership(read_extent(g,T.year),'2024-06-01',DATE)=='DefiniteInside'
    assert membership(read_extent(g,T.year),'2025-01-01',DATE)=='DefiniteOutside'
    # No jurisdiction or exemption calculus exists yet; inside is not permission.


def scope_check(manifest,ledger,scope):
    f=set(scope['requirements_profile']['F']); l=set(scope['requirements_profile']['L'])
    assert not f&l and len(f)==47 and len(l)==22
    assert manifest['requirements_profile']==scope['requirements_profile']
    assert len(ledger)==len(manifest['questions'])==83
    assert len({q['id'] for q in ledger})==83
    for q,m in zip(ledger,manifest['questions']):
        assert (q['id'],q['profile'],q['requirements'])==(m['id'],m['profile'],m['requirements'])
        assert set(q['requirements'])<=f|l
    mapped=set().union(*(set(q['requirements']) for q in ledger if q['profile']!='L'))
    assert f<=mapped


def test_cq68_scope_and_missing_mapping():
    manifest=json.loads((ROOT/'docs/specifications/competency_manifest.json').read_text()); scope=json.loads((ROOT/'docs/specifications/scope_decisions.json').read_text()); ledger=json.loads((ROOT/'docs/validation/competency-ledger.json').read_text())['questions']
    scope_check(manifest,ledger,scope)
    bad=deepcopy(ledger); bad[0]['requirements']=[]
    with pytest.raises(AssertionError): scope_check(manifest,bad,scope)
    # This checks mapping integrity, not complete executed evidence.


def test_cq83_compound_rejected_without_mutation():
    g=fixture('context_positive'); r=registry()
    compound(g,F.conjunction,E.AndExpression,[F.atom,F.atom]); compound(g,F.implication,E.ImpliesExpression,[F.atom,F.conjunction]); g.set((F.prop,E.hasExpression,F.implication))
    before=set(g); view=atomic_view(g,r,Graph(),F.a1)
    assert view=={'status':'UnsupportedAtomicView','assertion':F.a1,'proposition':F.prop,'expression':F.implication}
    assert set(g)==before
    # The existing full export is independent of atomic projection.
    import rdflib
    old=rdflib.NORMALIZE_LITERALS
    try:
        rdflib.NORMALIZE_LITERALS=False
        assert isomorphic(g,Graph().parse(data=export_turtle(g),format='turtle'))
    finally: rdflib.NORMALIZE_LITERALS=old
    g.add((F.implication,E.subjectResource,F.BankA))
    with pytest.raises(Invalid): atomic_view(g,r,Graph(),F.a1)


def test_cq83_atomic_control():
    g=fixture('context_positive'); before=set(g)
    v=atomic_view(g,registry(),Graph(),F.a1)
    assert (v['s'],v['p'],v['o'])==(F.BankA,F.hasRating,F.AAA)
    assert (v['tau'],v['kappa'])==(F.time,F.scope)
    assert v['epsilon']['stance']==E.Affirmed and set(g)==before
    assert (F.BankA,F.hasRating,F.AAA) not in g


def test_cq63_no_unreviewed_external_import():
    from scripts.release_inventory import ontology_inventory, require_local_imports
    inventory=foundation_inventory(ROOT); require_local_imports(inventory)
    bad=deepcopy(inventory); next(iter(bad.values()))['imports'].append('https://example.org/unreviewed')
    with pytest.raises(ValueError,match='Unreviewed external import'): require_local_imports(bad)


def test_cq69_version_byte_identity():
    from scripts.release_inventory import ontology_inventory, require_same_version_bytes
    previous=json.loads((ROOT/'docs/validation/ontology-inventory-alpha9.json').read_text()); current=foundation_inventory(ROOT, historical=True)
    assert set(previous)==set(current)  # Alpha 9 baseline only
    require_same_version_bytes(previous,current)
    require_same_version_bytes(json.loads((ROOT/'docs/validation/ontology-inventory-alpha10.json').read_text()),current)
    assert current==json.loads((ROOT/'docs/validation/ontology-inventory-alpha11.json').read_text())
    previous=current
    current=deepcopy(current)
    entry=next(iter(current.values())); entry['sha256']='0'*64
    with pytest.raises(ValueError,match='Changed bytes under same version'): require_same_version_bytes(previous,current)


def test_batch6_ledger_links():
    rows=json.loads((ROOT/'docs/validation/competency-ledger.json').read_text())['questions']
    linked=[q for q in rows if q.get('batch6')]
    assert {q['id'] for q in linked}=={'CQ-01','CQ-15','CQ-17','CQ-47','CQ-59','CQ-63','CQ-68','CQ-69','CQ-83'}
    for q in linked:
        assert q['status']=='PARTIAL_CONTRACT'
        assert all(callable(globals()[name]) for name in q['batch6']['tests'])
        assert q['remaining']


def test_requirement_question_link_inventory():
    m=json.loads((ROOT/'docs/specifications/competency_manifest.json').read_text())
    ledger=json.loads((ROOT/'docs/validation/competency-ledger.json').read_text())['questions']
    audit=json.loads((ROOT/'docs/validation/requirement-question-links.json').read_text())
    assert audit['baseline']==m['version']
    expected={(rid,profile) for profile,ids in m['requirements_profile'].items() for rid in ids}
    rows=audit['requirements']
    assert len(rows)==len(expected)==69
    assert {(r['id'],r['profile']) for r in rows}==expected
    for r in rows:
        linked=[q for q in ledger if r['id'] in q['requirements']]
        assert r['question_links']==[q['id'] for q in linked]
        assert r['partial_question_links']==[q['id'] for q in linked if q['status']=='PARTIAL_CONTRACT' and r['profile']=='F']
        assert r['release_certified'] is False
