"""Phase 8 additive 54-document import and hash lock; historical modules remain unchanged."""
from pathlib import Path
from hashlib import sha256
import json
from rdflib import Graph, RDF, OWL, RDFS, URIRef
from scripts.check_accounting_phase7_profile import check as check_phase7
ROOT=Path(__file__).resolve().parents[1]
NEW='docs/validation/accounting-phase8-profile-lock.json'
OLD='docs/validation/accounting-phase7-profile-lock.json'
V5='docs/validation/accounting-phase5-profile-lock.json'
V6='docs/validation/accounting-phase6-profile-lock.json'
PROFILE='https://w3id.org/effo/ontology/profiles/effo-accounting-phase8-closure'
DOMAIN='https://w3id.org/effo/ontology/domains/accounting-digital-interoperability'
PREV='https://w3id.org/effo/ontology/profiles/effo-accounting-phase7-closure'
DEPEND='https://w3id.org/effo/ontology/domains/accounting-advanced-assessments'
def check(root=ROOT):
 root=Path(root)
 assert check_phase7(root)==(52,41)
 new=json.loads((root/NEW).read_text())
 assert new['root']==PROFILE and new['previous_lock']==OLD
 assert set(new['modules'])=={PROFILE,DOMAIN}
 assert new['modules'][DOMAIN]['imports']==[DEPEND]
 assert set(new['modules'][PROFILE]['imports'])=={PREV,DOMAIN}
 locks=[json.loads((root/p).read_text()) for p in (V5,V6,OLD,NEW)]
 modules={}
 for lock in locks:
  for iri,entry in lock['modules'].items():
   assert iri not in modules,('Duplicate locked IRI',iri)
   modules[iri]=entry
 assert len(modules)==54
 edges={}; prior=set(); fresh=set()
 for iri,entry in modules.items():
  p=root/entry['path']
  assert p.is_file() and sha256(p.read_bytes()).hexdigest()==entry['sha256'],p
  g=Graph().parse(p,format='turtle');u=URIRef(iri)
  assert set(g.subjects(RDF.type,OWL.Ontology))=={u},p
  assert str(g.value(u,OWL.versionIRI))==entry['version']
  assert set(map(str,g.objects(u,OWL.imports)))==set(entry['imports'])
  terms={str(s) for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for s in g.subjects(RDF.type,typ)}
  if iri==PROFILE:assert not terms
  if iri==DOMAIN:
   assert all(g.value(URIRef(t),RDFS.label) and g.value(URIRef(t),RDFS.comment) for t in terms)
   fresh=terms
  else:prior.update(terms)
  edges[iri]=entry['imports']
 assert fresh and fresh.isdisjoint(prior) and len(fresh)==new['term_count']
 reached=set();active=set()
 def visit(iri):
  assert iri in edges and iri not in active,('Unresolved import or cycle',iri)
  if iri in reached:return
  active.add(iri)
  for child in edges[iri]:visit(child)
  active.remove(iri);reached.add(iri)
 visit(PROFILE)
 assert reached==set(edges)
 return len(reached),len(fresh)
if __name__=='__main__':print(check())
