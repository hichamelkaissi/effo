from scripts.release_inventory import foundation_paths
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal
from rdflib.compare import isomorphic
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('https://w3id.org/effo/fixture/')
FILES=list(foundation_paths(ROOT))
def ontology():
    g=Graph()
    for f in FILES: g.parse(f,format='turtle')
    return g
def fixture(): return Graph().parse(ROOT/'tests/fixtures/context_positive.ttl',format='turtle')
def test_parse_roundtrip():
    for f in FILES+list((ROOT/'constraints').glob('*.ttl'))+list((ROOT/'tests/fixtures').glob('*.ttl')):
        g=Graph().parse(f,format='turtle')
        assert isomorphic(g,Graph().parse(data=g.serialize(format='turtle'),format='turtle'))
def test_import_closure():
    g=ontology(); ids=set(g.subjects(RDF.type,OWL.Ontology)); assert len(ids)==len(FILES)==5
    def visit(i,stack):
        assert i not in stack and i in ids
        return {i}.union(*(visit(j,stack|{i}) for j in g.objects(i,OWL.imports)))
    assert visit(E['ontology/effo'],set())==ids
def test_registry():
    g=ontology(); rows=json.loads((ROOT/'registry/terms.json').read_text()); from rdflib import URIRef
    assert len({r['iri'] for r in rows})==len(rows)
    expected=set().union(*(set(g.subjects(RDF.type,k)) for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)))
    assert {URIRef(r['iri']) for r in rows}==expected
    for r in rows:
        u=URIRef(r['iri']); assert (u,RDFS.label,None) in g and (u,RDFS.comment,None) in g
def test_context_retrieval():
    g=fixture(); rows=list(g.query('PREFIX e: <https://w3id.org/effo/> SELECT ?a ?p ?stance WHERE {?a e:assertsContent ?p; e:stance ?stance}'))
    assert set(map(tuple,rows))=={(F.a1,F.prop,E.Affirmed),(F.a2,F.prop,E.Denied)}
def test_no_asserted_projection():
    g=ontology()+fixture()+Graph().parse(ROOT/'tests/fixtures/predicate_registry.ttl'); assert (F.BankA,F.hasRating,F.AAA) not in g
    assert (E.PersistentEntity,OWL.disjointWith,E.Occurrence) in g
@pytest.mark.parametrize('negative',[False,True])
def test_shacl_slice(negative):
    pyshacl=pytest.importorskip('pyshacl')
    g=ontology()+fixture()+Graph().parse(ROOT/'tests/fixtures/predicate_registry.ttl')
    if negative: g.add((F.atom,E.objectLiteral,Literal('invalid second object')))
    conforms,_,_=pyshacl.validate(g,shacl_graph=Graph().parse(ROOT/'constraints/context.ttl'),inference='rdfs')
    assert conforms is (not negative)
