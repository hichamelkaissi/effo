"""Verify Phase 3.8e import closure, preserved previous profile and term registry."""
from pathlib import Path
from hashlib import sha256
import json
from rdflib import Graph, RDF, OWL, RDFS
ROOT = Path(__file__).resolve().parents[1]

def check():
    previous=json.loads((ROOT/'docs/validation/equilibrium-refinements-profile-lock.json').read_text())
    current=json.loads((ROOT/'docs/validation/global-games-selection-profile-lock.json').read_text())
    a,b=previous['modules'],current['modules']
    assert len(b)==len(a)+1 and all(b.get(k)==v for k,v in a.items())
    root=current['root']; assert root not in a and b[root]['imports']==[previous['root']]
    found=set(); active=set()
    def visit(uri):
        assert uri in b and uri not in active
        if uri in found:return
        active.add(uri)
        for imp in b[uri]['imports']:visit(imp)
        active.remove(uri);found.add(uri)
    visit(root);assert found==set(b)
    past=set()
    for uri,rec in b.items():
        data=ROOT/rec['path'];assert data.is_file()
        assert sha256(data.read_bytes()).hexdigest()==rec['sha256']
        g=Graph().parse(data,format='turtle'); assert (list(g.subjects(RDF.type,OWL.Ontology)))==[__import__('rdflib').URIRef(uri)]
        assert {str(x) for x in g.objects(__import__('rdflib').URIRef(uri),OWL.imports)}==set(rec['imports'])
        assert [str(x) for x in g.objects(__import__('rdflib').URIRef(uri),OWL.versionIRI)]==[rec['version']]
        terms={str(t) for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for t in g.subjects(RDF.type,typ)}
        if uri==root:
            assert not (terms & past)
            assert all(g.value(__import__('rdflib').URIRef(t),RDFS.label) and g.value(__import__('rdflib').URIRef(t),RDFS.comment) for t in terms)
        else:past |= terms
    reg=json.loads((ROOT/'registry/domains/game-theory/global-games-selection.json').read_text())
    assert reg['term_count']==len(terms)==len({t['iri'] for t in reg['terms']})
    print(f'PASS Phase 3.8e: {len(found)} modules, {len(terms)} new terms')
    return len(found),len(terms)
if __name__=='__main__':check()
