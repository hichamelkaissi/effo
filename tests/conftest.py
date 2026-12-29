from collections import Counter
import json
import os
from pathlib import Path

import pytest
from owlrl import DeductiveClosure, RDFS_Semantics
from rdflib import Graph, OWL, RDF, RDFS, URIRef

from scripts.general_consolidation_source import materialise
from scripts.inspect_ontology_modules import plan

WARNINGS = Counter()


def pytest_warning_recorded(warning_message):
    if os.environ.get("EFFO_WARNING_REPORT"):
        key = (warning_message.category.__name__, warning_message.filename,
               warning_message.lineno, str(warning_message.message))
        WARNINGS[key] += 1


def pytest_terminal_summary(terminalreporter):
    destination = os.environ.get("EFFO_WARNING_REPORT")
    if destination:
        report = [{"category": category, "file": filename, "line": line, "message": message, "count": count}
                  for (category, filename, line, message), count in WARNINGS.most_common()]
        Path(destination).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        terminalreporter.write_line(f"EFFO warning inventory: {sum(WARNINGS.values())} occurrences at {len(report)} entries")


@pytest.fixture(scope="session")
def repository_root(tmp_path_factory):
    """Original ontology and contracts for unchanged compatibility tests."""
    return materialise(tmp_path_factory.mktemp("effo-legacy"))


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


@pytest.fixture(scope="session")
def materialise_roles():
    def infer(schema, assertions):
        """Apply RDFS to the named property and type paths reachable from fresh records."""
        facts = tuple(assertions)
        selected = Graph()
        classes = {obj for _, predicate, obj in facts if predicate == RDF.type}
        for predicate in {predicate for _, predicate, _ in facts}:
            for ancestor in schema.transitive_objects(predicate, RDFS.subPropertyOf):
                selected += schema.triples((ancestor, RDFS.subPropertyOf, None))
                for relation in (RDFS.domain, RDFS.range):
                    for class_iri in schema.objects(ancestor, relation):
                        selected.add((ancestor, relation, class_iri))
                        classes.add(class_iri)
        for class_iri in classes:
            for ancestor in schema.transitive_objects(class_iri, RDFS.subClassOf):
                selected += schema.triples((ancestor, RDFS.subClassOf, None))
        for fact in facts:
            selected.add(fact)
        DeductiveClosure(RDFS_Semantics).expand(selected)
        return selected

    return infer
