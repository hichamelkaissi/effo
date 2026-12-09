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
    assert len(modules)==38
    assert all(x in modules for es in edges.values() for x in es)
    root='https://w3id.org/effo/ontology/domains/diamond-overlapping-generations-growth'
    assert modules['https://w3id.org/effo/ontology/profiles/effo-full-specialised-reasoning']==PROFILE
    leaves=set(modules)-set.union(set(),*edges.values())
    assert leaves=={root}
    reached=set(); todo=[root]
    while todo:
        key=todo.pop()
        if key in reached:continue
        reached.add(key);todo.extend(edges[key])
    assert reached==set(modules)
    graph=Graph().parse(PROFILE,format='turtle')
    assert len(list(graph.objects(URIRef('https://w3id.org/effo/ontology/profiles/effo-full-specialised-reasoning'), OWL.imports)))==5

def test_old_macroeconomic_profile_still_locked():
    from scripts.check_macroeconomic_models_profile import check
    assert check()[0]==32

def test_no_new_semantic_assertions_in_aggregation_profile():
    graph=Graph().parse(PROFILE,format='turtle')
    assert len(list(graph.subjects(RDF.type,OWL.Class)))==0
    assert len(list(graph.subjects(RDF.type,OWL.ObjectProperty)))==0
    assert len(list(graph.subjects(RDF.type,OWL.DatatypeProperty)))==0


def test_full_import_closure_supplies_foundation_classes_used_by_epistemic_extension():
    """The combined OWL profile supplies declarations across independent imports.

    The original epistemic extension references these three ranges without
    importing their declaration module directly. They are all declared in the
    complete, checked 38-ontology union, so combined reasoning must not drop
    the context module or replace this check with a profile-violation waiver.
    """
    modules, edges = inventory()
    root = 'https://w3id.org/effo/ontology/domains/diamond-overlapping-generations-growth'
    closure = set()
    todo = [root]
    while todo:
        current = todo.pop()
        if current in closure:
            continue
        closure.add(current)
        todo.extend(edges[current])
    assert closure == set(modules)

    union = Graph()
    for iri in closure:
        union.parse(modules[iri], format='turtle')

    ns = 'https://w3id.org/effo/'
    context = 'https://w3id.org/effo/ontology/context'
    assert context in closure
    extension = Graph().parse(
        ROOT/'ontology/extensions/epistemology/epistemic-evaluation.ttl',
        format='turtle'
    )
    from rdflib import RDFS
    for term in ['EvidenceItem', 'ModelSpecification', 'SourceVersion']:
        uri = URIRef(ns + term)
        assert (None, RDFS.range, uri) in extension
        assert (uri, RDF.type, OWL.Class) in union


def test_specialised_profile_checks_combined_axioms_without_waiving_owl2dl():
    """Keep the full OWL 2 DL gate, rather than ignoring undeclared classes."""
    source = (ROOT/'tools/owl-validation/src/main/java/org/effo/validation/'
              'SpecialisedProfileChecks.java').read_text()
    assert 'm.addAxioms(combined, item.getAxioms())' in source
    assert 'new OWL2DLProfile().checkOntology(combined)' in source
    assert 'require(violations.isInProfile(), "S2: specialised OWL 2 DL profile")' in source
    assert 'reasoner.isConsistent()' in source
    assert 'getUnsatisfiableClasses()' in source
