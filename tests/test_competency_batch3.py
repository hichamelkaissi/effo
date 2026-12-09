from scripts.release_inventory import foundation_paths
"""Bounded CQ contracts; no claim of formal non-entailment."""
from pathlib import Path
import json
import pytest
import rdflib
from rdflib import Graph, Namespace, URIRef, Literal, RDF, RDFS, OWL, XSD, BNode
from rdflib.collection import Collection
from rdflib.compare import isomorphic
from scripts.validate_expressions import E, Invalid, parse, load_registry, validate as expressions
from scripts.validate_temporal import DATE, INSTANT, Endpoint, Extent, membership, cutoff, availability, read_extent, validate_temporal_graph
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from scripts.validate_provenance import validate as provenance, ProvenanceError
ROOT=Path(__file__).resolve().parents[1]
F=Namespace(str(E)+'fixture/')
T=Namespace(str(E)+'fixture/temporal/')
P=Namespace(str(E)+'fixture/provenance/')
def fixture(name): return parse(ROOT/'tests/fixtures'/f'{name}.ttl')
def registry(): return load_registry(ROOT/'tests/fixtures/predicate_registry.ttl',(ROOT/'tests/fixtures/predicate_registry.sha256').read_text().strip())
def compound(g,n,k,args):
    cell=BNode(); Collection(g,cell,args); g.add((n,RDF.type,k)); g.add((n,E.operands,cell)); return cell

def test_cq03_public_cutoff():
    g=fixture('temporal_positive')
    assert availability(g,T.report,T.public,'2025-01-03',DATE)=='DefiniteUnavailable'
    assert availability(g,T.report,T.public,'2025-01-05',DATE)=='DefiniteAvailable'
    assert availability(g,T.report,T.regulator,'2025-01-03',DATE)=='DefiniteAvailable'

def test_cq26_unknown_unbounded_ongoing_precision():
    start=Endpoint('Exact','2025-01-01')
    unknown=Extent('Specified',DATE,'Interval',start,Endpoint('Unknown'))
    unbounded=Extent('Specified',DATE,'Interval',start,Endpoint('Unbounded'))
    assert membership(unknown,'2025-02-01',DATE)=='Indeterminate'
    assert membership(unbounded,'2025-02-01',DATE)=='DefiniteInside'
    g=fixture('temporal_positive'); g.set((T.jan25,E.endpointMode,E.Unknown)); g.remove((T.jan25,E.endpointValue,None)); g.add((T.year,E.ongoingAsOf,T.tJan2))
    assert T.year in validate_temporal_graph(g)
    assert membership(read_extent(g,T.year),'2025-02-01',DATE)=='Indeterminate'
    assert cutoff(Extent('Specified',DATE,'Instant',Endpoint('Imprecise','2025-01-01','2025-01-31')),'2025-01-15',DATE)=='PossibleAvailable'
    a=Extent('Specified',INSTANT,'Instant',Endpoint('Exact','2025-01-01T00:00:00Z'))
    assert membership(a,'2025-01-01T01:00:00+01:00',INSTANT)=='DefiniteInside'

def test_cq28_atemporal_publication():
    g=fixture('temporal_positive'); g.add((T.theorem,E.hasValidity,T.atemporal)); g.add((T.theorem,E.hasProvenance,T.theoremProv)); g.add((T.theoremProv,E.sourceVersion,T.report));
    assert g.value(T.report,E.publicationTime)==T.tJan2
    assert membership(read_extent(g,g.value(T.theorem,E.hasValidity)),'2025-01-02',DATE)=='NotApplicable'
    assert (T.atemporal,E.startEndpoint,None) not in g

def test_cq51_roundtrip():
    g=fixture('context_positive')+fixture('temporal_positive')+fixture('provenance_positive')
    g.add((F.lexicalExample,F.testValue,Literal('01',datatype=XSD.integer,normalize=False)))
    old=rdflib.NORMALIZE_LITERALS
    try:
        rdflib.NORMALIZE_LITERALS=False
        for fmt in ('nt','xml'):
            out=Graph().parse(data=g.serialize(format=fmt),format=fmt)
            assert isomorphic(g,out)
    finally: rdflib.NORMALIZE_LITERALS=old

def test_cq73_nested_trees():
    g=fixture('context_positive'); r=registry(); schema=Graph()
    for pred,obj in list(g.predicate_objects(F.atom)): g.add((F.atom2,pred,obj))
    g.set((F.atom2,E.objectResource,F.AA))
    compound(g,F.and1,E.AndExpression,[F.atom,F.atom2]); compound(g,F.not1,E.NotExpression,[F.and1]); compound(g,F.not2,E.NotExpression,[F.atom]); compound(g,F.and2,E.AndExpression,[F.not2,F.atom2]); compound(g,F.or1,E.OrExpression,[F.atom,F.not2]); compound(g,F.imp,E.ImpliesExpression,[F.and1,F.or1]);
    assert expressions(r,g,schema)==8
    assert isomorphic(g,Graph().parse(data=g.serialize(format='turtle'),format='turtle'))
    assert list(Collection(g,g.value(F.not1,E.operands)))==[F.and1]
    assert list(Collection(g,g.value(F.and2,E.operands)))==[F.not2,F.atom2]
    compound(g,F.bad,E.AndExpression,[F.atom])
    with pytest.raises(Invalid): expressions(r,g,schema)
    cell=g.value(F.bad,E.operands); g.remove((F.bad,None,None)); g.remove((cell,None,None))
    compound(g,F.cycle,E.NotExpression,[F.cycle])
    with pytest.raises(Invalid): expressions(r,g,schema)

def test_cq74_registry_guards():
    r=registry(); g=fixture('context_positive'); schema=Graph(); schema.add((F.hasRating,RDFS.domain,F.Bank))
    assert expressions(r,g,schema)==1
    assert (F.BankA,RDF.type,F.Bank) not in g
    assert (F.BankA,F.hasRating,F.AAA) not in g
    for pred,obj in [(E.predicateDesignator,F.unknown),(E.objectResource,Literal('not a resource'))]:
        bad=Graph()+g; bad.set((F.atom,pred,obj))
        with pytest.raises(Invalid): expressions(r,bad,schema)
    r.set((F.rating,E.predicateIRI,Literal('relative',datatype=XSD.anyURI)))
    with pytest.raises(Invalid): expressions(r,g,schema)

def test_cq79_approval_anchor():
    g=fixture('context_positive')+fixture('temporal_positive')+fixture('provenance_positive'); provenance(g)
    for prop in (E.sourceLocator,E.sourceVersion):
        bad=Graph()+g; bad.remove((P.p1,prop,None))
        with pytest.raises(ProvenanceError): provenance(bad)
        bad.set((P.a1,E.reviewStatus,E.Candidate)); provenance(bad)
        assert bad.value(P.a1,E.reviewStatus)==E.Candidate

def test_cq23_annotation_inventory():
    g=Graph()
    for path in foundation_paths(ROOT): g+=parse(path)
    rows=json.loads((ROOT/'registry/terms.json').read_text())
    def annotated(u): return all(any(str(v).strip() for v in g.objects(u,p)) for p in (RDFS.label,RDFS.comment))
    assert all(annotated(URIRef(r['iri'])) for r in rows)
    g.add((F.unannotated,RDF.type,OWL.Class)); g.add((F.unannotated,RDFS.label,Literal('Candidate')))
    assert not annotated(F.unannotated)

def test_batch3_ledger_links():
    ledger=json.loads((ROOT/'docs/validation/competency-ledger.json').read_text())['questions']
    linked=[q for q in ledger if q.get('algorithm_test')=='tests/test_competency_batch3.py']
    assert len(linked)==8
    for q in linked:
        assert q['status']=='PARTIAL_CONTRACT'
        assert len(q['algorithm_cases'])==1
        name=q['algorithm_cases'][0]
        assert name.startswith('test_'+q['id'].lower().replace('-','')+'_')
        assert callable(globals().get(name))
