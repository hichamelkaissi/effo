"""Verify Phase 6 additive OWL closure against the frozen Phase 5 lock.

The compact Phase 6 delta lock preserves the previous 48-document lock rather
than duplicating its metadata. This checker verifies both and all 50 imports.
"""
import json
from hashlib import sha256
from pathlib import Path
from rdflib import Graph, RDF, OWL, RDFS, URIRef
from scripts.check_accounting_phase5_profile import check as check_phase5

ROOT = Path(__file__).resolve().parents[1]
OLD = 'docs/validation/accounting-phase5-profile-lock.json'
LOCK = 'docs/validation/accounting-phase6-profile-lock.json'
PROFILE = 'https://w3id.org/effo/ontology/profiles/effo-accounting-phase6-closure'
DOMAIN = 'https://w3id.org/effo/ontology/domains/accounting-identities-cashflows'
PREV = 'https://w3id.org/effo/ontology/profiles/effo-accounting-phase5-closure'
DEPEND = 'https://w3id.org/effo/ontology/domains/accounting-integrity-reconciliation'

def check(root=ROOT):
    root = Path(root)
    assert check_phase5(root) == (48, 8)
    old = json.loads((root/OLD).read_text())
    delta = json.loads((root/LOCK).read_text())
    assert delta['root'] == PROFILE and delta['previous_lock'] == OLD
    assert set(delta['modules']) == {PROFILE, DOMAIN}
    assert set(delta['modules'][PROFILE]['imports']) == {PREV, DOMAIN}
    assert delta['modules'][DOMAIN]['imports'] == [DEPEND]
    allmodules = {**old['modules'], **delta['modules']}
    assert len(allmodules) == 50
    prev_terms = set()
    for iri, meta in old['modules'].items():
        g = Graph().parse(root / meta['path'], format='turtle')
        prev_terms.update(str(s) for typ in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
                          for s in g.subjects(RDF.type, typ))
    edges = {}
    new_terms = set()
    for iri, meta in allmodules.items():
        path = root / meta['path']
        assert path.is_file() and sha256(path.read_bytes()).hexdigest() == meta['sha256'], path
        if iri in old['modules']:
            edges[iri] = meta['imports']; continue
        g = Graph().parse(path, format='turtle')
        node = URIRef(iri)
        assert set(g.subjects(RDF.type, OWL.Ontology)) == {node}
        assert str(g.value(node, OWL.versionIRI)) == meta['version']
        assert set(map(str, g.objects(node, OWL.imports))) == set(meta['imports'])
        terms = {str(s) for typ in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
                 for s in g.subjects(RDF.type, typ)}
        if iri == PROFILE: assert not terms, 'Aggregate must not declare terms'
        else:
            assert not terms & prev_terms, 'Duplicate term in historical ontology'
            assert all(g.value(URIRef(t), RDFS.label) is not None and
                       g.value(URIRef(t), RDFS.comment) is not None for t in terms)
            new_terms = terms
        edges[iri] = meta['imports']
    assert len(new_terms) == delta['term_count']
    reached, active = set(), set()
    def visit(iri):
        assert iri in edges and iri not in active, ('Unresolved or cyclic import', iri)
        if iri in reached: return
        active.add(iri)
        for child in edges[iri]: visit(child)
        active.remove(iri); reached.add(iri)
    visit(PROFILE)
    assert reached == set(edges), 'Disconnected ontology in lock'
    return len(reached), len(new_terms)

if __name__ == '__main__':
    print(check())
