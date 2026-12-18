"""Verify the complete Epistemic Guardian profile and immutable older OWL documents."""
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph
import json,hashlib
from rdflib import Graph, RDF,OWL,RDFS,URIRef
ROOT=Path(__file__).resolve().parents[1]
def check():
  data=json.loads((ROOT/'docs/validation/epistemic-guardian-profile-lock.json').read_text())
  modules=data['modules']; root=data['root']
  assert len(modules)==34
  # Historical profile verifies its 34 exact locked files; later additive modules are allowed.
  assert len(list((ROOT/'ontology').rglob('*.ttl')))>=len(modules)
  seen=set(); active=set()
  def visit(x):
    assert x in modules and x not in active
    if x in seen:return
    active.add(x)
    for dep in modules[x]['imports']:visit(dep)
    active.remove(x);seen.add(x)
  visit(root)
  assert seen==set(modules)
  new=set(); old=set()
  for key,meta in modules.items():
    f=ROOT/meta['path'];assert f.is_file()
    assert hashlib.sha256(historical_bytes(ROOT, meta['path'])).hexdigest()==meta['sha256'],f
    g=historical_graph(ROOT, meta['path']);u=URIRef(key)
    assert list(g.subjects(RDF.type,OWL.Ontology))==[u]
    assert set(map(str,g.objects(u,OWL.imports)))==set(meta['imports'])
    assert str(g.value(u,OWL.versionIRI))==meta['version']
    terms={str(t) for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for t in g.subjects(RDF.type,k)}
    if key==root:
      new=terms
      assert all(g.value(URIRef(t),RDFS.label) and g.value(URIRef(t),RDFS.comment) for t in terms)
    else:old|=terms
  assert not old.intersection(new)
  registry=json.loads(historical_bytes(ROOT, 'registry/extensions/epistemology/epistemic-guardian.json'))
  assert registry['term_count']==data['term_count']==len(new)
  assert {t['iri'] for t in registry['terms']}==new
  print('PASS Epistemic Guardian: 34 OWL documents;',len(new),'new terms')
  return len(modules),len(new)
if __name__=='__main__':check()
