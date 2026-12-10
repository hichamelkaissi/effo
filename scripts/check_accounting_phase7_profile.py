"""Phase 7 additive import-closure audit against phases 1-6 without changing prior hashes."""
from pathlib import Path
from hashlib import sha256
import json
from rdflib import Graph, OWL, RDF, RDFS, URIRef
from scripts.check_accounting_phase6_profile import check as check_phase6
ROOT=Path(__file__).resolve().parents[1]
OLD='docs/validation/accounting-phase6-profile-lock.json'
LOCK='docs/validation/accounting-phase7-profile-lock.json'
PROFILE='https://w3id.org/effo/ontology/profiles/effo-accounting-phase7-closure'
DOMAIN='https://w3id.org/effo/ontology/domains/accounting-advanced-assessments'
PREV='https://w3id.org/effo/ontology/profiles/effo-accounting-phase6-closure'
DEPEND='https://w3id.org/effo/ontology/domains/accounting-identities-cashflows'

def check(root=ROOT):
 root=Path(root)
 assert check_phase6(root)==(50,22)
 old=json.loads((root/OLD).read_text())
 delta=json.loads((root/LOCK).read_text())
 assert delta['root']==PROFILE and delta['previous_lock']==OLD
 assert set(delta['modules'])=={DOMAIN,PROFILE}
 assert delta['modules'][DOMAIN]['imports']==[DEPEND]
 assert set(delta['modules'][PROFILE]['imports'])=={PREV,DOMAIN}
 v5=json.loads((root/'docs/validation/accounting-phase5-profile-lock.json').read_text())
 modules={**v5['modules'],**old['modules'],**delta['modules']}
 assert len(modules)==52
 edges={}
 prior_terms=set()
 new_terms=set()
 for iri,meta in modules.items():
  path=root/meta['path']
  assert path.is_file() and sha256(path.read_bytes()).hexdigest()==meta['sha256'],path
  g=Graph().parse(path,format='turtle')
  node=URIRef(iri)
  assert set(g.subjects(RDF.type,OWL.Ontology))=={node},path
  assert str(g.value(node,OWL.versionIRI))==meta['version'],path
  assert set(map(str,g.objects(node,OWL.imports)))==set(meta['imports']),path
  terms={str(s) for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for s in g.subjects(RDF.type,k)}
  if iri in (PROFILE,PREV):
   assert not terms,'Release profile declares ontology terms'
  if iri==DOMAIN:
   assert all(g.value(URIRef(t),RDFS.label) and g.value(URIRef(t),RDFS.comment) for t in terms)
   new_terms=terms
  else:prior_terms.update(terms)
  edges[iri]=meta['imports']
 assert new_terms and new_terms.isdisjoint(prior_terms)
 assert len(new_terms)==delta['term_count']
 reached,active=set(),set()
 def visit(iri):
  assert iri in edges and iri not in active,('Unresolved/cyclic',iri)
  if iri in reached:return
  active.add(iri)
  for child in edges[iri]:visit(child)
  active.remove(iri);reached.add(iri)
 visit(PROFILE)
 assert reached==set(edges)
 return len(reached),len(new_terms)

if __name__=='__main__':print(check())
