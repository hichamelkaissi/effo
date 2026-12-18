"""Live canonical naming policy and migration reference integrity.

Historical source comparisons remain evidence of the completed migration.
Nomenclature review is advisory; these tests check migration integrity only.
"""
import json
from pathlib import Path
from rdflib import Dataset, Graph, RDF, OWL, URIRef

ROOT = Path(__file__).resolve().parents[1]
NS = "https://w3id.org/effo/"




def test_migrated_references_are_live_and_legacy_identifiers_are_absent():
    spec = json.loads((ROOT / "registry/governance/semantic-naming-v2.json").read_text())
    registry = json.loads((ROOT / "registry/governance/ontology-consolidation-v1.json").read_text())
    all_rows = spec["rows"] + [r for key in ("renamed_properties", "renamed_datatype_properties", "retired_properties", "retired_classes") for r in registry.get(key, [])]
    legacy = {URIRef(row["iri"]) for row in all_rows}
    union = Graph()
    for folder in ("ontology", "constraints", "tests/fixtures", "mappings"):
        for path in (ROOT / folder).rglob("*.ttl"):
            graph = Graph().parse(path, format="turtle")
            for triple in graph:
                assert not set(triple).intersection(legacy), (path, triple)
            if folder == "ontology": union += graph
    from scripts.ontology_consolidation_v1 import canonical_iri
    for row in spec["rows"]:
        assert (canonical_iri(ROOT, row["replacement"]), RDF.type, OWL[row["kind"]]) in union


def test_non_turtle_fixtures_use_canonical_vocabulary():
    """All named-graph and tabular competency inputs must be migrated as well."""
    spec = json.loads((ROOT / "registry/governance/semantic-naming-v2.json").read_text())
    registry = json.loads((ROOT / "registry/governance/ontology-consolidation-v1.json").read_text())
    rows = spec["rows"] + [r for key in ("renamed_properties", "renamed_datatype_properties", "retired_properties", "retired_classes") for r in registry.get(key, [])]
    legacy = {URIRef(row["iri"]) for row in rows}
    old_names = {str(iri).removeprefix(NS) for iri in legacy}
    for path in (ROOT / "tests/fixtures").rglob("*.trig"):
        dataset = Dataset().parse(path, format="trig")
        for quad in dataset.quads((None, None, None, None)):
            assert not set(quad).intersection(legacy), (path, quad)
    for path in (ROOT / "tests/fixtures").rglob("*.tsv"):
        for line in path.read_text().splitlines():
            if line.startswith("#"):
                continue
            fields = [field.removeprefix(NS).removeprefix("e:") for field in line.split("\t")]
            assert not set(fields).intersection(old_names), (path, line)
