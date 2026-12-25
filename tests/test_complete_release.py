"""The published download must reproduce the complete, versioned authoring graph."""
from pathlib import Path
import subprocess
import sys

from rdflib import Graph, OWL, RDF, URIRef
from rdflib.compare import isomorphic


ROOT = Path(__file__).resolve().parents[1]


def test_complete_release_matches_offline_export(tmp_path):
    output = tmp_path / "complete.ttl"
    subprocess.run([sys.executable, "-m", "scripts.effo_migrate", "schema", str(output)],
                   cwd=ROOT, check=True)
    modular = Graph().parse(ROOT / "ontology/effo-general-consolidation.ttl")
    release = Graph().parse(ROOT / "effo-complete.ttl")
    entry, = modular.subjects(RDF.type, OWL.Ontology)
    resolved, = release.subjects(RDF.type, OWL.Ontology)
    version, = modular.objects(entry, OWL.versionInfo)
    assert set(release.objects(resolved, OWL.versionInfo)) == {version}
    assert set(release.objects(resolved, OWL.versionIRI)) == {
        URIRef(f"{resolved}:{version}" if str(version).endswith("-dev") else f"https://raw.githubusercontent.com/hichamelkaissi/effo/v{version}/effo-complete.ttl")}
    assert not any(release.triples((None, OWL.imports, None)))
    assert isomorphic(release, Graph().parse(output))
