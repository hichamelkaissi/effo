"""Ensure the complete specialised OWL reasoning profile covers every local ontology."""
from pathlib import Path
import re
from rdflib import Graph, RDF, OWL, URIRef

ROOT=Path(__file__).resolve().parents[1]
PROFILE=ROOT/'ontology/profiles/effo-full-specialised-reasoning.ttl'
DECL=re.compile(r'<([^>]+)>\s+a\s+owl:Ontology\s*;')
IMPORT=re.compile(r'owl:imports\s+<([^>]+)>')

def inventory():
    modules={}
    edges={}
    for path in (ROOT/'ontology').rglob('*.ttl'):
        text=path.read_text()
        match=DECL.search(text)
        assert match, path
        iri=match.group(1)
        assert iri not in modules
        modules[iri]=path
        edges[iri]=set(IMPORT.findall(text))
    return modules,edges

def test_complete_local_owl_import_closure():
    modules,edges=inventory()
    assert len(modules)==33
    assert all(x in modules for es in edges.values() for x in es)
    root='https://w3id.org/effo/ontology/profiles/effo-full-specialised-reasoning'
    assert modules[root]==PROFILE
    leaves=set(modules)-set.union(set(),*edges.values())
    assert leaves=={root}
    reached=set(); todo=[root]
    while todo:
        key=todo.pop()
        if key in reached:continue
        reached.add(key);todo.extend(edges[key])
    assert reached==set(modules)
    graph=Graph().parse(PROFILE,format='turtle')
    assert len(list(graph.objects(URIRef(root), OWL.imports)))==5

def test_old_macroeconomic_profile_still_locked():
    from scripts.check_macroeconomic_models_profile import check
    assert check()[0]==32

def test_no_new_semantic_assertions_in_aggregation_profile():
    graph=Graph().parse(PROFILE,format='turtle')
    assert len(list(graph.subjects(RDF.type,OWL.Class)))==0
    assert len(list(graph.subjects(RDF.type,OWL.ObjectProperty)))==0
    assert len(list(graph.subjects(RDF.type,OWL.DatatypeProperty)))==0
