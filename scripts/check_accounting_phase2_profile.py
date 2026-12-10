"""Validate the additive 42-document accounting phase 2 profile without rewriting historical locks."""
from pathlib import Path
from hashlib import sha256
import json
from rdflib import Graph, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[1]
LOCK='docs/validation/accounting-phase2-profile-lock.json'
OLD='docs/validation/accounting-ledger-reporting-profile-lock.json'
ROOT_IRI='https://w3id.org/effo/ontology/profiles/effo-accounting-phase2-closure'
NEW_IRI='https://w3id.org/effo/ontology/domains/accounting-period-allocation-measurement'
PREV='https://w3id.org/effo/ontology/profiles/effo-current-domain-closure'
ACCOUNT='https://w3id.org/effo/ontology/domains/accounting-ledger-reporting'

def check(root=ROOT):
 root=Path(root)
 old=json.loads((root/OLD).read_text())
 spec=json.loads((root/LOCK).read_text())
 assert spec['root']==ROOT_IRI
 assert len(old['modules'])==40 and len(spec['modules'])==42
 assert all(spec['modules'][k]==v for k,v in old['modules'].items()),'Historical module changed'
 assert set(spec['modules'][ROOT_IRI]['imports'])=={PREV,NEW_IRI}
 assert spec['modules'][NEW_IRI]['imports']==[ACCOUNT]
 seen_iri={};edges={};termsets={}
 for iri,meta in spec['modules'].items():
  p=root/meta['path']
  assert p.is_file() and sha256(p.read_bytes()).hexdigest()==meta['sha256'],p
  g=Graph().parse(p,format='turtle');u=URIRef(iri)
  assert set(g.subjects(RDF.type,OWL.Ontology))=={u},p
  assert str(g.value(u,OWL.versionIRI))==meta['version'],p
  assert set(map(str,g.objects(u,OWL.imports)))==set(meta['imports']),p
  edges[iri]=meta['imports']
  terms={str(s) for t in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for s in g.subjects(RDF.type,t)}
  termsets[iri]=terms
  if iri==ROOT_IRI:assert not terms,'Aggregate must contain no vocabulary'
  if iri==NEW_IRI:
   assert all(g.value(URIRef(t),RDFS.label) is not None and g.value(URIRef(t),RDFS.comment) is not None for t in terms)
    
 prior=set().union(*(t for u,t in termsets.items() if u not in (NEW_IRI,ROOT_IRI)))
 new=termsets[NEW_IRI]
 assert new and new.isdisjoint(prior),'New terms collide with published EFFO vocabulary'
 assert len(new)==spec['term_count']
 active=set();visited=set()
 def visit(u):
  assert u in edges and u not in active,('Missing or cyclic OWL import',u)
  if u in visited:return
  active.add(u)
  for v in edges[u]:visit(v)
  active.remove(u);visited.add(u)
 visit(ROOT_IRI)
 assert visited==set(edges)
 assert all((root/meta['path']).is_file() for meta in spec['modules'].values())
 return len(edges),len(new)

if __name__=='__main__':print(check())
