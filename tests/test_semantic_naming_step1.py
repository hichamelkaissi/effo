"""Semantic identifier migration: prove exact preservation of the RDF TBox
under a bijective renaming, excluding only labels and version metadata.
No new OWL domain, range, class or epistemic commitment is introduced.
"""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parents[1]
NS = "https://w3id.org/effo/"
REGISTRY = ROOT / "registry/governance/ontology-consolidation-v1.json"
MODULES = [
    "ontology/domains/international-economics-finance/international-relations-foundations.ttl",
    "ontology/profiles/effo-representation-referent-integration.ttl",
]
ARCHIVE = "docs/validation/archive/semantic-naming-step1/"


def mapping():
    rows = json.loads(REGISTRY.read_text())["renamed_properties"]
    return {URIRef(row["iri"]): URIRef(row["replacement"]) for row in rows}


@pytest.mark.parametrize("path", MODULES)
def test_semantic_rename_preserves_all_non_label_non_version_axioms(path):
    previous = Graph().parse(ROOT / (ARCHIVE + path + ".txt"), format="turtle")
    current = Graph().parse(ROOT / path, format="turtle")
    rename = mapping()
    assert len(rename) == len(set(rename.values()))
    expected, actual = Graph(), Graph()
    for triple in previous:
        if triple[1] not in (RDFS.label, RDFS.comment, OWL.versionIRI):
            expected.add(tuple(rename.get(node, node) for node in triple))
    for triple in current:
        if triple[1] not in (RDFS.label, RDFS.comment, OWL.versionIRI):
            actual.add(triple)
    assert isomorphic(expected, actual)
    assert set(previous.objects(None, OWL.versionIRI)).isdisjoint(
        current.objects(None, OWL.versionIRI))


def test_renamed_properties_are_declared_and_no_legacy_iri_in_live_rdf():
    rename = mapping()
    foundation = Graph().parse(ROOT / MODULES[0], format="turtle")
    assert set(foundation.subjects(RDF.type, OWL.ObjectProperty)) <= set(rename.values())
    assert len(set(foundation.subjects(RDF.type, OWL.ObjectProperty))) == 21
    for new in foundation.subjects(RDF.type, OWL.ObjectProperty):
        assert not str(new).removeprefix(NS).startswith("ief")
        assert list(foundation.objects(new, RDFS.label))
        assert list(foundation.objects(new, RDFS.comment))
    for folder in ("ontology", "constraints", "tests/fixtures", "mappings"):
        for path in (ROOT / folder).rglob("*.ttl"):
            g = Graph().parse(path, format="turtle")
            for triple in g:
                assert not set(triple).intersection(rename), (path, triple)
