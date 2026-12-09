"""Verify Phase 4.1's 31-module version-locked import closure and non-reused terms."""
from pathlib import Path
import hashlib,json
from rdflib import Graph, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[1]

def check():
    previous=json.loads((ROOT/'docs/validation/cross-domain-integration-profile-lock.json').read_text())
    current=json.loads((ROOT/'docs/validation/macroeconomics-national-accounts-profile-lock.json').read_text())
    modules=current['modules']; prior=previous['modules']; root=current['root']
    assert len(modules)==len(prior)+1==31
    assert all(modules.get(k)==v for k,v in prior.items())
    assert modules[root]['imports']==[previous['root']]
    visited=set(); active=set()
    def walk(iri):
        assert iri in modules and iri not in active
        if iri in visited:return
        active.add(iri)
        for parent in modules[iri]['imports']:walk(parent)
        active.remove(iri);visited.add(iri)
    walk(root)
    assert visited==set(modules)
    prior_terms=set(); latest_terms=set()
    for iri,record in modules.items():
        f=ROOT/record['path']
        assert f.is_file(),f
        assert hashlib.sha256(f.read_bytes()).hexdigest()==record['sha256'],f
        g=Graph().parse(f,format='turtle');u=URIRef(iri)
        assert list(g.subjects(RDF.type,OWL.Ontology))==[u]
        assert set(map(str,g.objects(u,OWL.imports)))==set(record['imports'])
        assert list(map(str,g.objects(u,OWL.versionIRI)))==[record['version']]
        terms={str(x) for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for x in g.subjects(RDF.type,typ)}
        if iri==root:
            assert not (terms & prior_terms)
            assert all(g.value(URIRef(t),RDFS.label) and g.value(URIRef(t),RDFS.comment) for t in terms)
            latest_terms=terms
        else:prior_terms.update(terms)
    reg=json.loads((ROOT/'registry/domains/macroeconomics/national-accounts-foundations.json').read_text())
    assert reg['term_count']==len(latest_terms)
    assert {i['iri'] for i in reg['terms']}==latest_terms
    assert len(set(i['iri'] for i in reg['terms']))==len(latest_terms)
    print(f'PASS Phase 4.1: {len(visited)} version-locked modules; {len(latest_terms)} new terms')
    return len(visited),len(latest_terms)
if __name__=='__main__':check()
