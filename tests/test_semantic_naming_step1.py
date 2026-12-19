"""Semantic identifier migration: prove exact preservation of the RDF TBox
under a bijective renaming, excluding only labels and version metadata.
No new OWL domain, range, class or epistemic commitment is introduced.
"""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL
from rdflib.compare import isomorphic
from scripts.ontology_consolidation_v1 import canonical_iri, git_blob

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
    review = json.loads(REGISTRY.read_text())["vocabulary_removal_review"]["prior_renaming_snapshot"]
    accepted = review["sources"][path]
    raw = (ROOT / accepted["archive"]).read_bytes()
    assert git_blob(raw) == accepted["git_blob"]
    current = Graph().parse(data=raw.decode("utf-8"), format="turtle")
    # Compare the two accepted naming snapshots before later consolidation.
    all_renames = mapping()
    all_renames.update({URIRef(old): URIRef(new) for old, new in review["renames_superseded"].items()})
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
    historical = Graph().parse(ROOT / (ARCHIVE + MODULES[0] + ".txt"), format="turtle")
    expected = {canonical_iri(ROOT, old) for old in historical.subjects(RDF.type, OWL.ObjectProperty)}
    owners = Graph().parse(ROOT / MODULES[0], format="turtle")
    owners.parse(ROOT / "ontology/foundations/context.ttl", format="turtle")
    assert expected <= set(owners.subjects(RDF.type, OWL.ObjectProperty))
    for new in expected:
        assert list(owners.objects(new, RDFS.label))
        assert list(owners.objects(new, RDFS.comment))
    for folder in ("ontology", "constraints", "tests/fixtures", "mappings"):
        for path in (ROOT / folder).rglob("*.ttl"):
            g = Graph().parse(path, format="turtle")
            for triple in g:
                assert not set(triple).intersection(rename), (path, triple)
