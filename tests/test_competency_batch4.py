from scripts.release_inventory import foundation_paths
from scripts.ontology_consolidation_v1 import migrated_version
"""Bounded modularity and explicit-record validation contracts."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, RDF, OWL, BNode, Literal
from rdflib.namespace import SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
C=Namespace(str(E)+'validation/cq/')


def modules():
    out={}
    for path in foundation_paths(ROOT):
        g=Graph().parse(path,format='turtle')
        ids=list(g.subjects(RDF.type,OWL.Ontology))
        assert len(ids)==1 and ids[0] not in out
        out[ids[0]]=g
    return out


def check_dependencies(graphs):
    for iri,g in graphs.items():
        versions=list(g.objects(iri,OWL.versionIRI))
        assert len(versions)==1 and str(versions[0]).startswith(str(iri)+'/')
        assert all(dep in graphs for dep in g.objects(iri,OWL.imports))
    def visit(iri,path):
        assert iri not in path
        for dep in graphs[iri].objects(iri,OWL.imports): visit(dep,path|{iri})
    for iri in graphs: visit(iri,set())


def test_cq60_dependency_inventory():
    graphs=modules(); check_dependencies(graphs)
    names=['effo','context','epistemology','relation','entity']
    ids=[E['ontology/'+n] for n in names]
    assert set(graphs)==set(ids)
    for i,iri in enumerate(ids):
        assert set(graphs[iri].objects(iri,OWL.imports))==({ids[i+1]} if i<4 else set())
    for i, iri in enumerate(ids):
        old_version = str(iri) + ('/0.1.0-alpha.11' if i in (0, 4) else '/0.1.0-alpha.12')
        assert set(graphs[iri].objects(iri, OWL.versionIRI)) == {migrated_version(ROOT, old_version)}


def test_cq60_unknown_import_rejected():
    graphs=modules(); root=E['ontology/effo']; graphs[root].add((root,OWL.imports,C.unknown))
    with pytest.raises(AssertionError): check_dependencies(graphs)


def test_cq60_cycle_rejected():
    graphs=modules(); entity=E['ontology/entity']; graphs[entity].add((entity,OWL.imports,E['ontology/effo']))
    with pytest.raises(AssertionError): check_dependencies(graphs)


def test_cq62_additive_module_inventory():
    graphs=modules(); original={i:set(g) for i,g in graphs.items()}
    g=Graph(); g.add((C.domain,RDF.type,OWL.Ontology)); g.add((C.domain,OWL.versionIRI,C['domain/1']))
    g.add((C.domain,OWL.imports,E['ontology/effo'])); graphs[C.domain]=g
    check_dependencies(graphs)
    assert all(set(graphs[i])==triples for i,triples in original.items())


@pytest.mark.parametrize('count',[0,1,2])
def test_cq52_cq67_explicit_cardinality(count):
    pyshacl=pytest.importorskip('pyshacl')
    g=Graph(); g.add((C.missing,RDF.type,C.Record))
    # Existential OWL axiom also checked in Java; explicit-data SHACL uses no inference.
    restriction=BNode(); g.add((restriction,RDF.type,OWL.Restriction)); g.add((restriction,OWL.onProperty,C.value)); g.add((restriction,OWL.someValuesFrom,OWL.Thing))
    from rdflib import RDFS
    g.add((C.Record,RDFS.subClassOf,restriction))
    for i in range(count): g.add((C.missing,C.value,C['v'+str(i)]))
    shapes=Graph(); shape=C.RecordShape; prop=BNode()
    for triple in [(shape,RDF.type,SH.NodeShape),(shape,SH.targetClass,C.Record),(shape,SH.property,prop),(prop,SH.path,C.value),(prop,SH.minCount,Literal(1)),(prop,SH.maxCount,Literal(1))]: shapes.add(triple)
    conforms,report,_=pyshacl.validate(g,shacl_graph=shapes,inference='none')
    assert conforms is (count==1)
    if not conforms:
        results=list(report.subjects(RDF.type,SH.ValidationResult))
        assert any(report.value(r,SH.focusNode)==C.missing and report.value(r,SH.resultPath)==C.value and report.value(r,SH.sourceConstraintComponent)==(SH.MinCountConstraintComponent if count==0 else SH.MaxCountConstraintComponent) for r in results)


def test_batch4_ledger_links():
    ledger=json.loads((ROOT/'docs/validation/competency-ledger.json').read_text())['questions']
    linked=[q for q in ledger if q.get('batch4')]
    assert {q['id'] for q in linked}=={'CQ-24','CQ-52','CQ-60','CQ-62','CQ-64','CQ-65','CQ-66','CQ-67','CQ-81'}
    for q in linked:
        assert q['status']=='PARTIAL_CONTRACT'
        for path in q['batch4']['files']: assert (ROOT/path).is_file()
