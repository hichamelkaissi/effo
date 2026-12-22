from pathlib import Path

import pytest
from rdflib import Graph, OWL, RDF, URIRef

from scripts.inspect_ontology_modules import plan


@pytest.fixture(scope="session")
def repository_root():
    return Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def ontology_modules(repository_root):
    all_modules = {}
    for path in sorted((repository_root / "ontology").rglob("*.ttl")):
        all_modules[path.relative_to(repository_root).as_posix()] = Graph().parse(path, format="turtle")
    assert all_modules, "No ontology modules were discovered"
    return all_modules


@pytest.fixture(scope="session")
def ontology_graph(ontology_modules):
    union = Graph()
    for module in ontology_modules.values():
        union += module
    return union


@pytest.fixture(scope="session")
def schema_for(ontology_modules):
    module_index = {}
    ontology_ids = {}
    for path, graph in ontology_modules.items():
        identifiers = set(graph.subjects(RDF.type, OWL.Ontology))
        assert len(identifiers) == 1, f"Expected one ontology IRI in {path}"
        identifier = identifiers.pop()
        assert isinstance(identifier, URIRef), f"Ontology name is not an IRI in {path}"
        assert str(identifier) not in module_index, f"Duplicate ontology IRI {identifier}"
        dependencies = set(graph.objects(identifier, OWL.imports))
        assert all(isinstance(node, URIRef) for node in dependencies), f"Non-IRI import in {path}"
        ontology_ids[path] = str(identifier)
        module_index[str(identifier)] = {"path": path, "imports": sorted(map(str, dependencies))}

    def load_schema(*paths):
        output = Graph()
        for module in plan(module_index, [ontology_ids[Path(path).as_posix()] for path in paths]):
            output += ontology_modules[module["path"]]
        return output

    return load_schema
