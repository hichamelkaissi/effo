import pytest
import rdflib
from rdflib import Graph, Dataset, RDF, RDFS, XSD, Literal
from rdflib.compare import isomorphic, to_isomorphic
from scripts.contextual_recovery import recover
from scripts.validate_expressions import E, Invalid
from test_competency_batch3 import fixture, registry, compound, F, T, P


def source():
    g=fixture('context_positive')+fixture('provenance_positive')+fixture('temporal_positive')
    g.set((F.prop,E.hasValidity,T.year))
    g.add((P.s1,E.hasAvailability,T.pubAvail))
    g.add((P.s1,E.publicationTime,T.tJan2))
    g.add((P.s1,RDFS.label,Literal('Rapport',lang='fr')))
    g.add((P.s1,E.sourceIdentifier,Literal('001',datatype=XSD.string,normalize=False)))
    g.add((F.BankA,F.domainEdge,F.Unrelated))
    return g


def run(g, roots=(P.a3,), r=None):
    r=registry() if r is None else r
    return recover(g,r,Graph(),roots,expected_registry_digest=str(to_isomorphic(r).graph_digest()))


def test_linked_recovery():
    g=source(); before=set(g); result=run(g); h=result.graph
    expected={P.a3,P.p3,P.derive,P.a1,P.a2,P.p1,P.p2,P.s1,P.s2,P.work,P.credit1,P.credit2,P.extract,P.act,P.method,P.eval1,P.eval2,P.eval3,P.ev1,P.ev2,P.scale,P.role1,P.role2,F.prop,F.atom,F.scope,T.year,T.jan24,T.jan25,T.tFeb1,T.feb1,T.tApr1,T.apr1,T.pubAvail,T.tJan5,T.jan5,T.tJan2,T.jan2}
    assert set(h.subjects())==expected
    assert set(h)=={triple for triple in g if triple[0] in expected}
    assert set(g)==before and (F.BankA,F.hasRating,F.AAA) not in h
    assert result.views[0]['pi']==(P.p3,)
    assert result.views[0]['tau']==T.year
    assert result.views[0]['kappa']==F.scope
    assert result.views[0]['epsilon']['stance']==E.Reported
    assert isomorphic(result.registry,registry())
    assert any(x[2]==str(F.BankA) for x in result.metadata['boundary_references'])


def test_roundtrip_recovery():
    result=run(source()); bundle=result.export()
    old=rdflib.NORMALIZE_LITERALS
    try:
        rdflib.NORMALIZE_LITERALS=False
        h=Graph().parse(data=bundle['data'],format='turtle')
        r=Graph().parse(data=bundle['registry'],format='turtle')
    finally: rdflib.NORMALIZE_LITERALS=old
    assert isomorphic(h,result.graph) and isomorphic(r,result.registry)
    assert run(h,r=r).metadata==result.metadata
    assert (P.s1,RDFS.label,Literal('Rapport',lang='fr')) in h
    assert (P.s1,E.sourceIdentifier,Literal('001',datatype=XSD.string,normalize=False)) in h


def test_compound_recovery():
    g=source(); cell=compound(g,F.neg,E.NotExpression,[F.atom]); g.set((F.prop,E.hasExpression,F.neg))
    result=run(g); assert result.views[0]['status']=='UnsupportedAtomicView'
    assert (cell,RDF.first,F.atom) in result.graph
    assert (cell,RDF.rest,RDF.nil) in result.graph
    assert (F.BankA,F.hasRating,F.AAA) not in result.graph
    result.export()


def test_unknown_qualification_and_root_selection():
    result=run(fixture('context_positive'),(F.a1,))
    assert result.metadata['unknown_qualification_nodes']==(str(F.time),)
    assert F.a2 not in set(result.graph.subjects())


@pytest.mark.parametrize('defect',['dangling','unknown','registry','dataset','missing_scope','bad_stance'])
def test_fail_closed(defect):
    g=source(); r=registry()
    if defect=='dangling': g.remove((P.work,None,None))
    if defect=='unknown': g.add((F.scope,F.undeclaredContext,F.other))
    if defect=='missing_scope': g.remove((F.scope,E.qualificationState,None))
    if defect=='bad_stance': g.set((P.a3,E.stance,F.bad))
    if defect=='dataset': g=Dataset()
    if defect=='registry':
        with pytest.raises(Invalid,match='digest mismatch'):
            recover(g,r,Graph(),[P.a3],expected_registry_digest='0')
        return
    with pytest.raises(ValueError): run(g,r=r)


def test_alpha10_classification_in_atomic_interface():
    g=source(); g.add((F.prop,E.contentKind,E.NormativeContent))
    result=run(g)
    assert (F.prop,E.contentKind,E.NormativeContent) in result.graph
    assert result.views[0]['status']=='AtomicView'
    g.set((F.prop,E.contentKind,E.CompoundProposition))
    with pytest.raises(Invalid): run(g)


def test_literal_atom_exact_lexical_recovery():
    from test_expressions import setup_data
    g=source(); r=registry(); setup_data(r,g)
    result=run(g,r=r); assert str(result.views[0]['o'])=='01'
    old=rdflib.NORMALIZE_LITERALS
    try:
        rdflib.NORMALIZE_LITERALS=False
        h=Graph().parse(data=result.export()['data'],format='turtle')
    finally: rdflib.NORMALIZE_LITERALS=old
    assert (F.atom,E.objectLiteral,Literal('01',datatype=XSD.integer,normalize=False)) in h
    assert isomorphic(h,result.graph)
