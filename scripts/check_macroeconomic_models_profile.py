"""Verify exact Phase 4.2 32-module import closure, frozen history and term non-reuse."""
import hashlib,json
from pathlib import Path
from rdflib import Graph,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[1]
def check():
    previous=json.loads((ROOT/'docs/validation/macroeconomics-national-accounts-profile-lock.json').read_text())
    current=json.loads((ROOT/'docs/validation/macroeconomic-models-profile-lock.json').read_text())
    prior=previous['modules']; modules=current['modules']; root=current['root']
    assert len(modules)==len(prior)+1==32
    assert all(modules.get(k)==v for k,v in prior.items())
    assert modules[root]['imports']==[previous['root']]
    seen=set();active=set()
    def walk(iri):
        assert iri in modules and iri not in active
        if iri in seen:return
        active.add(iri)
        for p in modules[iri]['imports']:walk(p)
        active.remove(iri);seen.add(iri)
    walk(root);assert seen==set(modules)
    earlier=set();new=set()
    for iri,record in modules.items():
        f=ROOT/record['path'];assert f.is_file(),f
        assert hashlib.sha256(f.read_bytes()).hexdigest()==record['sha256'],f
        g=Graph().parse(f,format='turtle');u=URIRef(iri)
        assert list(g.subjects(RDF.type,OWL.Ontology))==[u]
        assert set(map(str,g.objects(u,OWL.imports)))==set(record['imports'])
        assert list(map(str,g.objects(u,OWL.versionIRI)))==[record['version']]
        terms={str(t) for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for t in g.subjects(RDF.type,kind)}
        if iri==root:
            assert not terms & earlier
            assert all(g.value(URIRef(t),RDFS.label) and g.value(URIRef(t),RDFS.comment) for t in terms)
            new=terms
        else:earlier.update(terms)
    reg=json.loads((ROOT/'registry/domains/macroeconomics/macroeconomic-models.json').read_text())
    assert reg['term_count']==len(new)
    assert {t['iri'] for t in reg['terms']}==new
    print(f'PASS Phase 4.2: {len(seen)} modules; {len(new)} new terms')
    return len(seen),len(new)
if __name__=='__main__':check()
