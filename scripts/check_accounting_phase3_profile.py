"""Verify 44-document accounting Phase 3 closure without rewriting prior hashes."""
import json
from hashlib import sha256
from pathlib import Path
from rdflib import Graph, RDF, OWL, RDFS, URIRef
ROOT=Path(__file__).resolve().parents[1]
OLD='docs/validation/accounting-phase2-profile-lock.json'
LOCK='docs/validation/accounting-phase3-profile-lock.json'
PROFILE='https://w3id.org/effo/ontology/profiles/effo-accounting-phase3-closure'
DOMAIN='https://w3id.org/effo/ontology/domains/accounting-recognition-presentation'
PREV='https://w3id.org/effo/ontology/profiles/effo-accounting-phase2-closure'
DEPEND='https://w3id.org/effo/ontology/domains/accounting-period-allocation-measurement'

def check(root=ROOT):
 root=Path(root)
 old=json.loads((root/OLD).read_text())
 spec=json.loads((root/LOCK).read_text())
 assert spec['root']==PROFILE
 assert len(old['modules'])==42 and len(spec['modules'])==44
 assert all(spec['modules'][k]==v for k,v in old['modules'].items()),'Historical OWL module changed'
 assert set(spec['modules'][PROFILE]['imports'])=={PREV,DOMAIN}
 assert spec['modules'][DOMAIN]['imports']==[DEPEND]
 edges={}; termsets={}
 for iri,meta in spec['modules'].items():
  p=root/meta['path']
  assert p.is_file() and sha256(p.read_bytes()).hexdigest()==meta['sha256'],p
  g=Graph().parse(p,format='turtle');node=URIRef(iri)
  assert set(g.subjects(RDF.type,OWL.Ontology))=={node},p
  assert str(g.value(node,OWL.versionIRI))==meta['version'],p
  assert set(map(str,g.objects(node,OWL.imports)))==set(meta['imports']),p
  edges[iri]=meta['imports']
  terms={str(s) for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for s in g.subjects(RDF.type,typ)}
  termsets[iri]=terms
  if iri==PROFILE:assert not terms,'Aggregate declares ontology terms'
  if iri==DOMAIN:
   assert all(g.value(URIRef(t),RDFS.label) is not None and g.value(URIRef(t),RDFS.comment) is not None for t in terms)
 new=termsets[DOMAIN];prior=set().union(*(v for k,v in termsets.items() if k not in (DOMAIN,PROFILE)))
 assert new and new.isdisjoint(prior),'New ontology terms collide with prior EFFO'
 assert len(new)==spec['term_count']
 reached=set();active=set()
 def visit(iri):
  assert iri in edges and iri not in active,('Unresolved or cyclic import',iri)
  if iri in reached:return
  active.add(iri)
  for child in edges[iri]:visit(child)
  active.remove(iri);reached.add(iri)
 visit(PROFILE)
 assert reached==set(edges),'Disconnected OWL module in closure'
 return len(edges),len(new)

if __name__=='__main__':print(check())
