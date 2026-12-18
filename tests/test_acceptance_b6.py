from scripts.release_inventory import foundation_inventory
from scripts.release_inventory import foundation_paths
"""B6: explicit modularity and release inventory controls, not release approval."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes
import shutil
import xml.etree.ElementTree as ET

import pytest
from rdflib import Graph, Namespace, OWL, RDF, RDFS, URIRef
from scripts.dependency_lock import ENTRY, resolve, verify
from scripts.release_inventory import ontology_inventory, require_same_version_bytes
from scripts.validate_expressions import iri

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/effo-b6/')


def load(path):
    return json.loads((ROOT/path).read_text())


def test_b6_registry_ownership_and_annotations():
    graphs = {p.stem: Graph().parse(p) for p in foundation_paths(ROOT)}
    kinds = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty}
    rows = load('registry/terms.json')
    for row in rows:
        term = URIRef(row['iri'])
        owners = {name for name, g in graphs.items() if any((term,RDF.type,k) in g for k in kinds)}
        assert iri(term) and owners == {row['owning_module']}
        g = graphs[row['owning_module']]
        assert row['label'] in {str(v) for v in g.objects(term,RDFS.label)}
        assert row['definition'] in {str(v) for v in g.objects(term,RDFS.comment)}
        assert row['definition'].strip() and row['decision'].strip()


def test_b6_controlled_individual_draft_complete(tmp_path):
    from alpha10_fixture import historical_root
    source = historical_root(ROOT,tmp_path/'source')
    graphs = {p.stem: Graph().parse(p) for p in (source/'ontology').rglob('*.ttl')}
    actual = {}
    for name,g in graphs.items():
        for s,t in g.subject_objects(RDF.type):
            if isinstance(s,URIRef) and str(s).startswith(str(E)) and (t==OWL.NamedIndividual or isinstance(t,URIRef) and str(t).startswith(str(E))):
                assert s not in actual or actual[s] == name
                actual[s] = name
    doc = load('registry/controlled-individuals-draft.json')
    assert doc['status'] == 'proposed_pending_review'
    rows = doc['individuals']
    assert len(rows) == len({r['iri'] for r in rows}) == len(actual)
    assert {URIRef(r['iri']):r['owning_module'] for r in rows} == actual
    for r in rows:
        term=URIRef(r['iri']); g=graphs[r['owning_module']]
        assert r['declared_types']==sorted(map(str,g.objects(term,RDF.type)))
        assert r['existing_labels']==sorted(map(str,g.objects(term,RDFS.label)))
        assert r['existing_definitions']==sorted(map(str,g.objects(term,RDFS.comment)))
        assert r['proposed_label'].strip() and r['proposed_definition'].strip()
        assert r['status']=='proposed_pending_review'


@pytest.mark.parametrize('predicate',[OWL.imports,OWL.versionIRI])
def test_b6_misplaced_ontology_metadata(tmp_path,predicate):
    directory=tmp_path/'ontology'; directory.mkdir()
    g=Graph(); g.add((X.module,RDF.type,OWL.Ontology)); g.add((X.module,OWL.versionIRI,X.version))
    g.add((X.other,predicate,X.undeclared))
    g.serialize(directory/'module.ttl',format='turtle')
    with pytest.raises(ValueError,match='Misplaced ontology metadata'):
        ontology_inventory(tmp_path)


def extension(tmp_path):
    for path in foundation_paths(ROOT):
        target=tmp_path/path.relative_to(ROOT); target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(path,target)
    def module(name,imports,classification=None):
        ident=X[name]; g=Graph(); g.add((ident,RDF.type,OWL.Ontology));g.add((ident,OWL.versionIRI,X[name+'/v1']))
        for dep in imports: g.add((ident,OWL.imports,dep))
        if classification:
            g.add((classification,RDF.type,OWL.Class)); g.add((classification,RDFS.subClassOf,E.Entity))
            g.add((X.shared,RDF.type,classification));g.add((X.shared,RDF.type,E.Entity))
        g.serialize(tmp_path/'ontology'/f'{name}.ttl',format='turtle')
        return g
    a=module('banking',[URIRef(ENTRY)],X.BankView)
    b=module('accounting',[URIRef(ENTRY)],X.AccountingView)
    module('bridge',[X.banking,X.accounting])
    return a,b


def test_b6_synthetic_extension_imports_and_identity(tmp_path):
    a,b=extension(tmp_path)
    assert (X.shared,RDF.type,E.Entity) in a and (X.shared,RDF.type,E.Entity) in b
    assert (X.shared,RDF.type,X.BankView) in a and (X.shared,RDF.type,X.AccountingView) in b
    assert (X.BankView,OWL.equivalentClass,X.AccountingView) not in a+b
    entries=ontology_inventory(tmp_path)
    closure=resolve(entries,entry=str(X.bridge))
    assert len(closure['modules'])==8 and closure['profile']=='local-extension-review'
    assert {i['ontology'] for i in closure['modules'][str(X.bridge)]['resolved_imports']}=={str(X.banking),str(X.accounting)}
    prior=foundation_inventory(ROOT)
    assert {k:entries[k] for k in prior}==prior
    require_same_version_bytes(prior,entries)


def test_b6_extension_rejects_undeclared_dependency(tmp_path):
    extension(tmp_path); entries=ontology_inventory(tmp_path)
    entries[str(X.bridge)]['imports'].append(str(X.undeclared))
    with pytest.raises(ValueError,match='Unreviewed external import'):
        resolve(entries,entry=str(X.bridge))


def test_b6_distribution_inventory():
    doc=load('docs/specifications/foundation-distribution-alpha11.json')
    lock=verify(ROOT)
    assert doc['modules']==lock['modules'] and doc['ontology_root']==lock['root']
    assert doc['external_ontology_imports']==lock['external_imports']==[]
    assert doc['original_material_licence']=='MIT' and (ROOT/'LICENSE').read_text().startswith('MIT License')
    assert doc['status']=='draft_not_release_authorisation' and not doc['release_ready']
    for path,digest in doc['fingerprints'].items():
        assert sha256(historical_bytes(ROOT, path)).hexdigest()==digest
    assert doc['python_direct_requirements']==(ROOT/'requirements-dev.txt').read_text().splitlines()
    ns={'m':'http://maven.apache.org/POM/4.0.0'}
    pom=ET.parse(ROOT/'tools/owl-validation/pom.xml')
    for key,xpath in [('maven_direct_dependencies','m:dependencies/m:dependency'),('maven_build_plugins','m:build/m:plugins/m:plugin')]:
        assert doc[key]==[{k:e.findtext('m:'+k,namespaces=ns) for k in ('groupId','artifactId','version')} for e in pom.findall(xpath,ns)]
