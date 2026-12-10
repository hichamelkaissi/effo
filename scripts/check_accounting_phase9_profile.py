"""Verify Phase 9's axiom-free 55-document accounting import closure and competency manifest."""
from pathlib import Path
from hashlib import sha256
import json
from rdflib import Graph, OWL, RDF, URIRef
from scripts.check_accounting_phase8_profile import check as check_phase8
ROOT=Path(__file__).resolve().parents[1]
NEW='docs/validation/accounting-phase9-profile-lock.json'
PREV='docs/validation/accounting-phase8-profile-lock.json'
MATRIX='docs/validation/accounting-competency-matrix.json'
PROFILE='https://w3id.org/effo/ontology/profiles/effo-accounting-phase9-closure'
PRIOR='https://w3id.org/effo/ontology/profiles/effo-accounting-phase8-closure'

def check(root=ROOT):
 root=Path(root)
 assert check_phase8(root)==(54,35),'Phase 8 and historical lock acceptance required'
 lock=json.loads((root/NEW).read_text())
 assert lock['root']==PROFILE and lock['previous_lock']==PREV and lock['term_count']==0
 assert len(lock['modules'])==1 and PROFILE in lock['modules']
 info=lock['modules'][PROFILE];p=root/info['path']
 assert p.is_file() and sha256(p.read_bytes()).hexdigest()==info['sha256']
 g=Graph().parse(p,format='turtle');node=URIRef(PROFILE)
 assert set(g.subjects(RDF.type,OWL.Ontology))=={node}
 assert str(g.value(node,OWL.versionIRI))==info['version']
 assert set(map(str,g.objects(node,OWL.imports)))=={PRIOR}
 assert info['imports']==[PRIOR]
 assert not any(g.triples((None,RDF.type,OWL.Class)))
 assert not any(g.triples((None,RDF.type,OWL.ObjectProperty)))
 assert not any(g.triples((None,RDF.type,OWL.DatatypeProperty)))
 matrix=json.loads((root/MATRIX).read_text());entries=matrix['competencies']
 assert matrix['phase']==9 and matrix['status']=='proposed_test_coverage_not_certification'
 assert len(entries)>=20 and len({e['id'] for e in entries})==len(entries)
 for e in entries:
  path=root/e['test_file'];assert path.is_file(),path
  import ast
  functions={n.name for n in ast.parse(path.read_text()).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
  assert e['test_function'] in functions,(path,e['test_function'])
 assert {int(e['origin_phase']) for e in entries}==set(range(1,10))
 return 55,0,len(entries)

if __name__=='__main__':print(check())
