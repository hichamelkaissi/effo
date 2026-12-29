"""Shared loader for independently locked EFFO core ontology closures.

Only load the modules returned by an existing core closure checker.
Do not accept instance-supplied imports, infer new triples, or cache mutable graphs.
The individual validators remain responsible for lock and semantic checks.
"""
from pathlib import Path

from rdflib import Graph

from scripts.validate_expressions import parse


def load_locked_schema(root, closure):
    """Build a fresh graph using the original ordered module-union semantics."""
    graph = Graph()
    for row in closure["modules"].values():
        graph += parse(Path(root) / row["path"])
    return graph
