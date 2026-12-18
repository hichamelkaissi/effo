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
    # This historical comparison is scoped to the terms actually present in
    # the archived module, not unrelated later many-to-one consolidations.
    all_renames = mapping()
    historical_nodes = {node for triple in previous for node in triple}
    rename = {old: new for old, new in all_renames.items() if old in historical_nodes}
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
    historical = Graph().parse(ROOT / (ARCHIVE + MODULES[0] + ".txt"), format="turtle")
    expected = {rename.get(old, old) for old in historical.subjects(RDF.type, OWL.ObjectProperty)}
    # Verify the migrated declarations, without imposing a vocabulary-size cap.
    assert expected <= set(foundation.subjects(RDF.type, OWL.ObjectProperty))
    for new in expected:
        assert list(foundation.objects(new, RDFS.label))
        assert list(foundation.objects(new, RDFS.comment))
    for folder in ("ontology", "constraints", "tests/fixtures", "mappings"):
        for path in (ROOT / folder).rglob("*.ttl"):
            g = Graph().parse(path, format="turtle")
            for triple in g:
                assert not set(triple).intersection(rename), (path, triple)
