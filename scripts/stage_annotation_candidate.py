"""Stage an unapproved annotation/declaration candidate outside the repository.

Never changes production ontology files or grants release approval.
"""
import argparse
import json
import re
from pathlib import Path
from rdflib import Graph, Literal, OWL, RDF, RDFS, URIRef
from rdflib.compare import isomorphic
from scripts.dependency_lock import verify, resolve, HISTORICAL_LOCK
from scripts.release_inventory import ontology_inventory, require_same_version_bytes

ROOT=Path(__file__).resolve().parents[1]
SOURCE='0.1.0-alpha.10'
CANDIDATE='0.1.0-alpha.11'


def stage(root, destination):
    root=Path(root).resolve(); destination=Path(destination).resolve()
    if destination==root or root in destination.parents or destination.exists():
        raise ValueError('Candidate destination must be a new directory outside the repository')
    lock=verify(root, lock_path=HISTORICAL_LOCK)
    data=json.loads((root/'registry/controlled-individuals-candidate.json').read_text())
    if data['status']!='proposed_pending_maintainer_approval' or data['source_version']!=SOURCE or data['candidate_version']!=CANDIDATE:
        raise ValueError('Unexpected candidate status or version')
    rows=data['individuals']; ids=[r['iri'] for r in rows]
    if len(ids)!=len(set(ids)):
        raise ValueError('Duplicate controlled individual')
    source_graphs={Path(v['path']).stem:Graph().parse(root/v['path']) for v in lock['modules'].values()}
    all_subjects={s for g in source_graphs.values() for s in g.subjects()}
    actual={s:name for name,g in source_graphs.items() for s,t in g.subject_objects(RDF.type)
            if isinstance(s,URIRef) and str(s).startswith('https://w3id.org/effo/') and
            (t==OWL.NamedIndividual or str(t).startswith('https://w3id.org/effo/'))}
    if {URIRef(r['iri']):r['owning_module'] for r in rows if not r['new_declaration']}!=actual:
        raise ValueError('Controlled individual inventory mismatch')
    extra={r['iri'].rsplit('/',1)[-1] for r in rows if r['new_declaration']}
    missing={x for x in re.findall(r'\bE\.([A-Za-z][A-Za-z0-9_]*)',(root/'scripts/validate_expressions.py').read_text()) if URIRef('https://w3id.org/effo/'+x) not in all_subjects}
    if extra!=missing:
        raise ValueError('Operational designator inventory mismatch')
    prepared={}; additions=0
    for identifier,v in lock['modules'].items():
        path=Path(v['path']); g=source_graphs[path.stem]; expected=Graph()
        for triple in g: expected.add(triple)
        old=URIRef(v['version']); new=URIRef(str(old).removesuffix(SOURCE)+CANDIDATE)
        if not str(old).endswith(SOURCE): raise ValueError('Unexpected source version')
        expected.remove((URIRef(identifier),OWL.versionIRI,old)); expected.add((URIRef(identifier),OWL.versionIRI,new))
        text=(root/path).read_text(); token='<'+str(old)+'>'
        if text.count(token)!=1: raise ValueError('Ambiguous version occurrence')
        text=text.replace(token,'<'+str(new)+'>')+'\n# Proposed controlled-vocabulary annotations; pending review.\n'
        for r in rows:
            if r['owning_module']!=path.stem: continue
            term=URIRef(r['iri'])
            if not r['label'].strip() or not r['definition'].strip(): raise ValueError('Empty annotation')
            triples=[]
            if r['new_declaration']:
                if term in all_subjects: raise ValueError('Designator already defined')
                triples.append((term,RDF.type,OWL.NamedIndividual))
            if not list(g.objects(term,RDFS.label)): triples.append((term,RDFS.label,Literal(r['label'],lang='en')))
            if not list(g.objects(term,RDFS.comment)): triples.append((term,RDFS.comment,Literal(r['definition'],lang='en')))
            for s,p,o in triples:
                expected.add((s,p,o)); text+=f'{s.n3()} {p.n3()} {o.n3()} .\n'; additions+=1
        if not isomorphic(expected,Graph().parse(data=text,format='turtle')):
            raise ValueError('Unexpected semantic graph delta')
        prepared[path]=text
    for path,text in prepared.items():
        target=destination/path; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(text,encoding='utf-8')
    entries=ontology_inventory(destination); require_same_version_bytes(lock['modules'],entries)
    closure=resolve(entries); closure['profile']='local-unapproved-annotation-candidate-alpha11'
    manifest={'status':'unapproved_candidate_not_release','release_ready':False,'source_version':SOURCE,'candidate_version':CANDIDATE,'controlled_individual_count':len(rows),'added_triples_excluding_version_replacement':additions,'closure':closure}
    (destination/'candidate-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('destination',type=Path); p.add_argument('--source-root',type=Path,default=ROOT); a=p.parse_args()
    print(json.dumps(stage(a.source_root,a.destination),indent=2))
