"""Check Phase 4.3b exact OWL profile, existing history and term registry."""
from pathlib import Path
import json,hashlib
from rdflib import Graph,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[1]
def check():
 old=json.loads((ROOT/'docs/validation/solow-swan-growth-profile-lock.json').read_text())
 new=json.loads((ROOT/'docs/validation/ramsey-cass-koopmans-growth-profile-lock.json').read_text())
 modules=new['modules'];iri=new['root'];previous=old['modules'];assert len(modules)==len(previous)+1==36
 assert all(modules[k]==v for k,v in previous.items())
 assert modules[iri]['imports']==[old['root']]
 actual={}; prior=set();fresh=set()
 for key,meta in modules.items():
  f=ROOT/meta['path'];assert f.is_file(),f
  assert hashlib.sha256(f.read_bytes()).hexdigest()==meta['sha256'],f
  g=Graph().parse(f,format='turtle');u=URIRef(key)
  assert list(g.subjects(RDF.type,OWL.Ontology))==[u]
  assert {str(x) for x in g.objects(u,OWL.imports)}==set(meta['imports'])
  assert str(g.value(u,OWL.versionIRI))==meta['version']
  actual[key]=meta['imports']
  terms={str(x) for type_ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for x in g.subjects(RDF.type,type_)}
  if key==iri:
   fresh=terms
   assert all(g.value(URIRef(t),RDFS.label) and g.value(URIRef(t),RDFS.comment) for t in terms)
  else:prior.update(terms)
 assert fresh.isdisjoint(prior)
 seen=set();active=set()
 def visit(k):
  assert k in actual and k not in active
  if k in seen:return
  active.add(k)
  for dep in actual[k]:visit(dep)
  active.remove(k);seen.add(k)
 visit(iri);assert seen==set(actual)
 assert len(list((ROOT/'ontology').rglob('*.ttl'))) >= 36
 registry=json.loads((ROOT/'registry/domains/macroeconomics/ramsey-cass-koopmans-growth.json').read_text())
 assert registry['term_count']==new['term_count']==len(fresh)
 assert {v['iri'] for v in registry['terms']}==fresh
 print(f'PASS Ramsey Phase 4.3b: {len(modules)} modules, {len(fresh)} terms, prior 35 frozen')
 return len(modules),len(fresh)
if __name__=='__main__':check()
