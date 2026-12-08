from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, OWL, XSD, Literal, BNode
from scripts.validate_expressions import E, Invalid, validate, parse, load_registry
ROOT=Path(__file__).resolve().parents[1]
F=Namespace(str(E)+'fixture/')

def graphs():
    return (load_registry(ROOT/'tests/fixtures/predicate_registry.ttl',(ROOT/'tests/fixtures/predicate_registry.sha256').read_text().strip()),parse(ROOT/'tests/fixtures/context_positive.ttl'),Graph())

def compound(g,n,k,children):
    from rdflib.collection import Collection
    cell=BNode(); Collection(g,cell,children); g.add((n,RDF.type,k)); g.add((n,E.operands,cell)); return cell

def test_nested():
    r,g,s=graphs(); compound(g,F.neg,E.NotExpression,[F.atom]); compound(g,F.imp,E.ImpliesExpression,[F.atom,F.neg]); assert validate(r,g,s)==3
    assert (F.BankA,F.hasRating,F.AAA) not in g

@pytest.mark.parametrize('case',['unknown','missing_signature','bad_mode','wrong_type','bad_arity','cycle','list_cycle','shared_list','two_kinds','extra_field','blank_subject','legacy_kind','reverse_data','wrong_datatype','unregistered_class','relative_predicate','instance_override'])
def test_reject(case):
    r,g,s=graphs()
    if case=='unknown': g.set((F.atom,E.predicateDesignator,F.unknown))
    elif case=='missing_signature': r.remove((F.rating,E.objectSignature,None))
    elif case=='bad_mode': r.set((F.rating,E.predicateMode,E.DataMode))
    elif case=='wrong_type': r.set((F.resource,E.signatureKind,E.ClassConstraint)); r.add((F.resource,E.signatureTargetIRI,Literal(str(F.Bank),datatype=XSD.anyURI)))
    elif case=='bad_arity': compound(g,F.neg,E.NotExpression,[F.atom,F.atom])
    elif case=='cycle': compound(g,F.neg,E.NotExpression,[F.neg])
    elif case=='list_cycle': c=compound(g,F.neg,E.NotExpression,[F.atom]); g.set((c,RDF.rest,c))
    elif case=='shared_list': c=compound(g,F.neg,E.NotExpression,[F.atom]); g.add((F.neg2,RDF.type,E.NotExpression)); g.add((F.neg2,E.operands,c))
    elif case=='two_kinds': g.add((F.atom,RDF.type,E.NotExpression))
    elif case=='extra_field': g.add((F.atom,E.objectLiteral,Literal('x')))
    elif case=='blank_subject': g.set((F.atom,E.subjectResource,BNode()))
    elif case=='legacy_kind': g.add((F.prop,E.contentKind,E.CompoundProposition))
    elif case=='reverse_data': r.set((F.rating,E.predicateMode,E.DataMode)); r.set((F.rating,E.direction,E.Reverse))
    elif case=='wrong_datatype': setup_data(r,g); g.set((F.atom,E.objectLiteral,Literal('wrong')))
    elif case=='unregistered_class': setup_membership(r,g); r.remove((F.AAA,RDF.type,OWL.Class))
    elif case=='relative_predicate': r.set((F.rating,E.predicateIRI,Literal('relative',datatype=XSD.anyURI)))
    elif case=='instance_override': g.add((F.rating,E.direction,E.Reverse))
    with pytest.raises(Invalid): validate(r,g,s)

def setup_data(r,g):
    r.set((F.rating,E.predicateMode,E.DataMode)); r.remove((F.hasRating,RDF.type,OWL.ObjectProperty)); r.add((F.hasRating,RDF.type,OWL.DatatypeProperty)); r.set((F.rating,E.objectSignature,F.literal)); r.add((F.literal,RDF.type,E.ArgumentSignature)); r.add((F.literal,E.signatureKind,E.DatatypeConstraint)); r.add((F.literal,E.signatureTargetIRI,Literal(str(XSD.integer),datatype=XSD.anyURI))); g.remove((F.atom,E.objectResource,None)); g.add((F.atom,E.objectLiteral,Literal('01',datatype=XSD.integer,normalize=False)))

def setup_membership(r,g):
    r.set((F.rating,E.predicateMode,E.ClassMembershipMode)); r.set((F.rating,E.predicateIRI,Literal(str(RDF.type),datatype=XSD.anyURI))); r.set((F.rating,E.objectSignature,F.member)); r.add((F.member,RDF.type,E.ArgumentSignature)); r.add((F.member,E.signatureKind,E.RegisteredClass)); r.add((F.AAA,RDF.type,OWL.Class))

@pytest.mark.parametrize('mode',['forward','reverse','literal','membership'])
def test_modes(mode):
    r,g,s=graphs()
    if mode=='reverse':
        r.set((F.rating,E.direction,E.Reverse)); r.set((F.rating,E.subjectSignature,F.typed)); r.add((F.typed,RDF.type,E.ArgumentSignature)); r.add((F.typed,E.signatureKind,E.ClassConstraint)); r.add((F.typed,E.signatureTargetIRI,Literal(str(F.Rating),datatype=XSD.anyURI))); g.add((F.AAA,RDF.type,F.Rating))
    elif mode=='literal': setup_data(r,g)
    elif mode=='membership': setup_membership(r,g)
    assert validate(r,g,s)==1

def test_digest():
    with pytest.raises(Invalid): load_registry(ROOT/'tests/fixtures/predicate_registry.ttl','0'*64)
