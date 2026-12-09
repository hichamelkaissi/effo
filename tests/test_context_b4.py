"""Integrated contextual acceptance: explicit records, not OWL entailment."""
import pytest
from rdflib import Graph, RDF, RDFS, XSD, Literal, URIRef
from rdflib.collection import Collection
from rdflib.compare import isomorphic
from scripts.validate_expressions import E, Invalid, validate
from scripts.strict_rdf import ingest_ntriples
from test_expressions import graphs, compound, setup_data
from test_remediation_d2 import source, run, F, T, P


def test_b4_deep_expression():
    r,g,s=graphs(); parent=F.atom
    for i in range(1100):
        node=F[f'b4deep{i}']; compound(g,node,E.NotExpression,[parent]); parent=node
    g.set((F.prop,E.hasExpression,parent)); before=set(g)
    assert validate(r,g,s)==1101 and set(g)==before


def test_b4_deep_cycle():
    r,g,s=graphs()
    # Force traversal from the first node through a long cycle.
    for i in range(1100):
        compound(g,F[f'b4cycle{i}'],E.NotExpression,[F[f'b4cycle{(i+1)%1100}']])
    with pytest.raises(Invalid,match='expression cycle'): validate(r,g,s)


@pytest.mark.parametrize('field',[RDF.first,RDF.rest])
def test_b4_nil_terminator(field):
    r,g,s=graphs(); compound(g,F.neg,E.NotExpression,[F.atom]); g.add((RDF.nil,field,F.atom))
    with pytest.raises(Invalid,match='malformed RDF nil'): validate(r,g,s)


def test_b4_shared_subexpression():
    r,g,s=graphs(); compound(g,F.neg,E.NotExpression,[F.atom]); compound(g,F.imp,E.ImpliesExpression,[F.neg,F.neg])
    assert validate(r,g,s)==3


def test_b4_ordered_nested_recovery():
    g=source(); r,_,_=graphs()
    for pred,obj in list(g.predicate_objects(F.atom)): g.add((F.atom2,pred,obj))
    g.set((F.atom2,E.objectResource,F.AA))
    compound(g,F.conj,E.AndExpression,[F.atom,F.atom2]); compound(g,F.neg,E.NotExpression,[F.conj])
    compound(g,F.neg2,E.NotExpression,[F.atom]); compound(g,F.conj2,E.AndExpression,[F.neg2,F.atom2])
    compound(g,F.imp,E.ImpliesExpression,[F.neg,F.conj2]); g.set((F.prop,E.hasExpression,F.imp))
    before=set(g); result=run(g,r=r); h=ingest_ntriples(result.export()['data'].encode())
    assert isomorphic(h,result.graph) and set(g)==before
    for node,expected in [(F.imp,[F.neg,F.conj2]),(F.neg,[F.conj]),(F.conj,[F.atom,F.atom2]),(F.conj2,[F.neg2,F.atom2])]:
        assert list(Collection(h,h.value(node,E.operands)))==expected
    assert result.views[0]['status']=='UnsupportedAtomicView'
    assert (F.BankA,F.hasRating,F.AAA) not in h


def test_b4_scopes_and_sources():
    g=source(); g.add((F.prop2,RDF.type,E.Proposition)); g.add((F.prop2,E.hasExpression,F.atom)); g.add((F.prop2,E.hasValidity,F.time)); g.add((F.prop2,E.hasApplicability,F.scope))
    g.add((F.a3,RDF.type,E.AssertionRecord)); g.add((F.a3,E.assertsContent,F.prop2)); g.add((F.a3,E.stance,E.Reported)); g.add((F.a3,E.reviewStatus,E.Candidate))
    result=run(g,roots=(P.a1,P.a2,F.a3,P.a1)); views={v['assertion']:v for v in result.views}
    assert len(views)==3 and views[P.a1]['proposition']==views[P.a2]['proposition']==F.prop
    assert views[F.a3]['proposition']==F.prop2 and views[F.a3]['tau']!=views[P.a1]['tau']
    assert views[P.a1]['pi']!=views[P.a2]['pi']
    assert views[P.a1]['epsilon']['stance']!=views[P.a2]['epsilon']['stance']
    assert (F.BankA,F.hasRating,F.AAA) not in result.graph


def test_b4_lexical_registry_roundtrip():
    g=source(); r,_,_=graphs(); setup_data(r,g); result=run(g,r=r)
    bundle=result.export(); h=ingest_ntriples(bundle['data'].encode()); reg=ingest_ntriples(bundle['registry'].encode())
    assert isomorphic(h,result.graph) and isomorphic(reg,r)
    assert h.value(F.atom,E.objectLiteral)==Literal('01',datatype=XSD.integer,normalize=False)
    assert result.views[0]['registry_version']==F.v1
    assert run(h,r=reg).views==result.views


@pytest.mark.parametrize('root',[None,Literal('bad'),URIRef('relative'),[]])
def test_b4_invalid_root(root):
    with pytest.raises(Invalid,match='Invalid assertion root'): run(source(),roots=(P.a3,root))

@pytest.mark.parametrize('state',[E.Unknown,E.NotApplicable,E.Specified])
def test_b4_qualification_states(state):
    g=source(); g.set((F.scope,E.qualificationState,state)); result=run(g)
    assert result.graph.value(F.scope,E.qualificationState)==state
    assert (str(F.scope) in result.metadata['unknown_qualification_nodes']) == (state==E.Unknown)


def test_b4_quoted_signature_no_projection():
    r,g,s=graphs(); s.add((F.hasRating,RDFS.domain,F.Bank)); before=set(g)
    assert validate(r,g,s)==1 and set(g)==before
    assert (F.BankA,RDF.type,F.Bank) not in g and (F.BankA,F.hasRating,F.AAA) not in g
    r.set((F.rating,E.predicateMode,E.DataMode))
    with pytest.raises(Invalid): validate(r,g,s)
