"""Independent acceptance for the canonical model-aware epistemic research profile.

Alpha 11 foundation remains a byte-pinned historical release, while this
profile explicitly integrates the epistemic module with Phase 3 economics.
"""
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph
import hashlib
import json
from rdflib import Graph, RDF, OWL, RDFS, Namespace, URIRef

ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
LOCK=ROOT/'docs/validation/integrated-epistemic-profile-lock.json'

def test_integrated_profile_is_closed_and_byte_pinned():
    lock=json.loads(LOCK.read_text())
    assert len(lock['modules'])>=18
    assert not lock['excluded_non_transitive_modules']
    for uri, meta in lock['modules'].items():
        path=ROOT/meta['path']
        assert path.is_file()
        assert hashlib.sha256(historical_bytes(ROOT, meta['path'])).hexdigest()==meta['sha256']
        g=historical_graph(ROOT, meta['path'])
        ids=list(g.subjects(RDF.type,OWL.Ontology))
        assert len(ids)==1 and str(ids[0])==uri
        assert set(map(str,g.objects(ids[0],OWL.imports)))==set(meta['imports'])
        assert str(next(g.objects(ids[0],OWL.versionIRI)))==meta['version']
        for dep in meta['imports']: assert dep in lock['modules']

def test_canonical_profile_imports_both_epistemology_and_microtheory():
    lock=json.loads(LOCK.read_text())
    entry=lock['modules'][lock['root']]
    assert set(entry['imports'])=={
      'https://w3id.org/effo/ontology/epistemic-evaluation',
      'https://w3id.org/effo/ontology/domains/microeconomics-theory'}

def test_epistemic_terms_are_independently_registered():
    registry=json.loads((ROOT/'registry/extensions/epistemology/epistemic-evaluation.json').read_text())
    ontology=Graph().parse(ROOT/'ontology/extensions/epistemology/epistemic-evaluation.ttl')
    declared = {term for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
                for term in ontology.subjects(RDF.type, kind)}
    assert registry['term_count'] == len(registry['terms']) == len(declared)
    assert {URIRef(row['iri']) for row in registry['terms']} == declared
    for row in registry['terms']:
        iri=URIRef(row['iri'])
        assert (iri,RDF.type,URIRef(row['type'])) in ontology
        assert (iri,RDFS.comment,None) in ontology

def test_no_global_truth_or_knowledge_entailments():
    ontology=Graph().parse(ROOT/'ontology/extensions/epistemology/epistemic-evaluation.ttl')
    assert not list(ontology.triples((None,OWL.equivalentClass,None)))
    assert not list(ontology.triples((None,OWL.equivalentProperty,None)))
    assert not list(ontology.triples((E.EvidenceBearingAssessment,RDFS.subClassOf,E.Proposition)))

def test_foundation_release_remains_unmodified():
    from scripts.dependency_lock import verify
    assert len(verify(ROOT)['modules'])==5


def test_consumer_entry_point_exposes_the_evaluation_foundation_types():
    lock = json.loads(LOCK.read_text())
    graph = Graph()
    for module in lock['modules'].values():
        graph.parse(ROOT / module['path'], format='turtle')
    for term, parent in [(E.SourceVersion, E.InformationArtefact),
                         (E.EvidenceItem, E.InformationContent),
                         (E.ModelSpecification, E.InformationContent)]:
        assert (term, RDFS.subClassOf, parent) in graph
