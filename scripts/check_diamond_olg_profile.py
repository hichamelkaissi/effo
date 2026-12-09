"""Verify version-locked previous ontology and latest additive modules."""
from pathlib import Path
import hashlib,json
from rdflib import Graph,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[1]
NEW=[('macroeconomic-model-evolution','ramsey-cass-koopmans-growth',37),('diamond-overlapping-generations-growth','macroeconomic-model-evolution',38)]
def check(name='diamond-overlapping-generations-growth'):
 assert name in {x[0] for x in NEW}
 previous='ramsey-cass-koopmans-growth' if name==NEW[0][0] else NEW[0][0]
 prev=json.loads((ROOT/'docs/validation'/f'{previous}-profile-lock.json').read_text())
 lock=json.loads((ROOT/'docs/validation'/f'{name}-profile-lock.json').read_text())
 modules=lock['modules'];iri=lock['root'];expected=37 if name==NEW[0][0] else 38
 assert len(modules)==expected and len(modules)==len(prev['modules'])+1
 assert all(modules[k]==v for k,v in prev['modules'].items())
 assert modules[iri]['imports']==[prev['root']]
 seen=set();active=set();edges={};prior=set();new=set()
 for k,v in modules.items():
  path=ROOT/v['path'];assert path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==v['sha256'],path
  g=Graph().parse(path,format='turtle');u=URIRef(k)
  assert list(g.subjects(RDF.type,OWL.Ontology))==[u]
  assert str(g.value(u,OWL.versionIRI))==v['version']
  assert set(str(i) for i in g.objects(u,OWL.imports))==set(v['imports'])
  terms=set(str(i) for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for i in g.subjects(RDF.type,kind))
  if k==iri:
   new=terms
   assert all(g.value(URIRef(i),RDFS.label) and g.value(URIRef(i),RDFS.comment) for i in terms)
  else:prior.update(terms)
  edges[k]=v['imports']
 assert new.isdisjoint(prior)
 def walk(k):
  assert k in edges and k not in active
  if k in seen:return
  active.add(k)
  for j in edges[k]:walk(j)
  active.remove(k);seen.add(k)
 walk(iri)
 assert seen==set(edges)
 # Old locks deliberately verify their frozen subset and permit later additive modules.
 assert len(list((ROOT/'ontology').rglob('*.ttl'))) >= expected
 reg=json.loads((ROOT/'registry/domains/macroeconomics'/f'{name}.json').read_text())
 assert reg['term_count']==lock['term_count']==len(new)
 assert set(i['iri'] for i in reg['terms'])==new
 return expected,len(new)
if __name__=='__main__':print(check())
