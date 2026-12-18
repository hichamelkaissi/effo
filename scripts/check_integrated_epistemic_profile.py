"""Standalone fail-closed check for the versioned integrated EFFO profile."""
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph
import hashlib
import json
import sys
from rdflib import Graph, OWL, RDF

ROOT=Path(__file__).resolve().parents[1]
LOCK=ROOT/'docs/validation/integrated-epistemic-profile-lock.json'

def check():
    data=json.loads(LOCK.read_text(encoding='utf-8'))
    modules=data['modules']
    if data['root'] not in modules or data['excluded_non_transitive_modules']:
        raise ValueError('Profile root missing or incomplete closure')
    seen=set()
    active=set()
    def walk(key):
        if key in active:raise ValueError('Cyclic ontology dependency: '+key)
        if key in seen:return
        if key not in modules:raise ValueError('Unregistered import: '+key)
        active.add(key)
        for dependency in modules[key]['imports']:walk(dependency)
        active.remove(key)
        seen.add(key)
    walk(data['root'])
    if seen!=set(modules):raise ValueError('Unreachable ontology modules')
    for key,meta in modules.items():
        path=ROOT/meta['path']
        if not path.is_file():raise ValueError('Missing ontology file: '+str(path))
        if hashlib.sha256(historical_bytes(ROOT, meta['path'])).hexdigest()!=meta['sha256']:
            raise ValueError('Unreviewed ontology byte change: '+str(path))
        g=historical_graph(ROOT, meta['path'])
        ids=list(g.subjects(RDF.type,OWL.Ontology))
        if len(ids)!=1 or str(ids[0])!=key:raise ValueError('Ontology identity mismatch: '+key)
        if set(map(str,g.objects(ids[0],OWL.imports)))!=set(meta['imports']):
            raise ValueError('Import mismatch: '+key)
        if str(next(g.objects(ids[0],OWL.versionIRI),'none'))!=meta['version']:
            raise ValueError('Version IRI mismatch: '+key)
    print(f'PASS: {len(seen)} integrated modules, all local imports and pinned bytes verified')

if __name__=='__main__':
    try:check()
    except (OSError,ValueError) as exc:
        print('FAIL:',exc,file=sys.stderr);raise SystemExit(1)
