"""Identity and lossless interchange controls for the local release profile."""
import pytest
from rdflib import URIRef, Literal, Graph, OWL, RDF
from rdflib.compare import isomorphic
from scripts.validate_expressions import iri
from scripts.strict_rdf import ingest_ntriples
from scripts.lossless_rdf import export_turtle
from scripts.release_inventory import ontology_inventory

@pytest.mark.parametrize('value', [' urn:x', '\x00urn:x', 'urn:x\x7f', 'urn:x\x80', 'urn:x%GG', 'urn:x%', 'https://[invalid', 'relative', 'urn:x\ud800'])
def test_invalid_iri(value):
    assert not iri(URIRef(value))

@pytest.mark.parametrize('value', ['urn:x', 'https://example.org/caf\u00e9', 'https://example.org/a%20b', 'did:example:abc'])
def test_absolute_iri(value):
    assert iri(URIRef(value))

@pytest.mark.parametrize('raw', [br'<urn:s\u0000> <urn:p> <urn:o> .', br'<urn:s> <urn:p> "x"^^<urn:t%ZZ> .', br'<urn:s> <urn:p> <urn:o\u007F> .'])
def test_invalid_interchange_iri(raw):
    with pytest.raises(ValueError):
        ingest_ntriples(raw)

@pytest.mark.parametrize('field', ['ontology', 'version', 'import'])
def test_inventory_rejects_non_iri(tmp_path, field):
    directory = tmp_path / 'ontology'; directory.mkdir()
    subject = URIRef('urn:ontology')
    g = Graph()
    if field == 'ontology':
        from rdflib import BNode
        subject = BNode()
    g.add((subject, RDF.type, OWL.Ontology))
    g.add((subject, OWL.versionIRI, Literal('urn:version') if field == 'version' else URIRef('urn:version')))
    if field == 'import':
        g.add((subject, OWL.imports, Literal('urn:dependency')))
    g.serialize(destination=str(directory / 'module.ttl'), format='turtle')
    with pytest.raises(ValueError):
        ontology_inventory(tmp_path)

def test_mapping_exchange_no_identity_projection():
    data = b'<urn:a> <http://www.w3.org/2004/02/skos/core#exactMatch> <urn:b> .\n<urn:a> <urn:label> "same" .\n<urn:b> <urn:label> "same" .'
    g = ingest_ntriples(data)
    restored = ingest_ntriples(export_turtle(g).encode())
    assert isomorphic(g, restored)
    assert (URIRef('urn:a'), OWL.sameAs, URIRef('urn:b')) not in restored
    assert (URIRef('urn:a'), OWL.differentFrom, URIRef('urn:b')) not in restored
