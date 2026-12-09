"""Explicit record controls; formal entailment is tested separately in Java."""
import pytest
from rdflib import Graph, RDF, RDFS, OWL, Literal
from scripts.validate_expressions import E, Invalid, validate
from test_competency_batch3 import fixture, registry, compound, F

def test_untyped_proposition_cannot_bypass():
    g=fixture('context_positive'); g.remove((F.prop,RDF.type,E.Proposition))
    with pytest.raises(Invalid,match='explicit proposition'): validate(registry(),g,Graph())

@pytest.mark.parametrize('expression',[F.missing,F.atom])
def test_disconnected_untyped_proposition(expression):
    g=fixture('context_positive'); g.add((F.untyped,E.hasExpression,expression))
    with pytest.raises(Invalid,match='explicit proposition'): validate(registry(),g,Graph())

def test_four_record_cases():
    g=fixture('context_positive'); compound(g,F.neg,E.NotExpression,[F.atom])
    for p,o in list(g.predicate_objects(F.prop)): g.add((F.negProp,p,o))
    g.set((F.negProp,E.hasExpression,F.neg))
    for p,o in list(g.predicate_objects(F.a1)): g.add((F.negAssert,p,o))
    g.set((F.negAssert,E.assertsContent,F.negProp))
    before=set(g); assert validate(registry(),g,Graph())==2
    q='''SELECT ?a ?p ?stance ?kind WHERE { ?a a e:AssertionRecord; e:assertsContent ?p; e:stance ?stance. ?p e:hasExpression ?expr. ?expr a ?kind. }'''
    assert set(g.query(q,initNs={'e':E}))=={(F.a1,F.prop,E.Affirmed,E.AtomicContent),(F.a2,F.prop,E.Denied,E.AtomicContent),(F.negAssert,F.negProp,E.Affirmed,E.NotExpression)}
    assert not list(g.subjects(E.assertsContent,F.unrelated))
    assert (F.BankA,F.hasRating,F.AAA) not in g
    assert not list(g.subjects(RDF.type,OWL.NegativePropertyAssertion))
    assert set(g)==before

def test_same_label_does_not_merge_explicit_records():
    g=Graph()
    for subject in (F.alpha1,F.alpha2):
        g.add((subject,RDF.type,E.PersistentEntity)); g.add((subject,RDFS.label,Literal('Alpha')))
    assert set(g.subjects(RDFS.label,Literal('Alpha')))=={F.alpha1,F.alpha2}
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert not list(g.triples((None,OWL.differentFrom,None)))
