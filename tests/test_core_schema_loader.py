"""Differential contracts for core schema loading without repeated graph re-parsing.

Every locked domain closure is compared with its original explicit RDF union.
A separate test verifies fresh graph ownership for the shared implementation.
"""
from pathlib import Path

import pytest
from rdflib import Graph, URIRef

from scripts.core_schema_loader import load_locked_schema
from scripts.validate_expressions import parse
from scripts import (
    validate_core_agents,
    validate_core_resources,
    validate_core_rights,
    validate_core_value,
    validate_core_activities,
    validate_core_instruments,
    validate_core_measurement,
    validate_core_decisions,
)

ROOT = Path(__file__).resolve().parents[1]
VALIDATORS = (
    (validate_core_agents, "agents_closure"),
    (validate_core_resources, "resources_closure"),
    (validate_core_rights, "rights_closure"),
    (validate_core_value, "value_closure"),
    (validate_core_activities, "activities_closure"),
    (validate_core_instruments, "instruments_closure"),
    (validate_core_measurement, "measurement_closure"),
    (validate_core_decisions, "decisions_closure"),
)


@pytest.mark.parametrize("module,closure_name", VALIDATORS, ids=[
    "agents", "resources", "rights", "value", "activities",
    "instruments", "measurement", "decisions",
])
def test_core_schema_graph_matches_original_union(module, closure_name):
    closure = getattr(module, closure_name)(ROOT)
    expected = Graph()
    for row in closure["modules"].values():
        expected += parse(ROOT / row["path"])

    # Exercises the public wrapper and the shared loader together. Closure
    # locks remain checked by the unmodified domain-specific closure function.
    assert module.schema_graph(ROOT).isomorphic(expected)


def test_shared_loader_does_not_reuse_mutable_graph():
    closure = validate_core_agents.agents_closure(ROOT)
    first = load_locked_schema(ROOT, closure)
    second = load_locked_schema(ROOT, closure)
    assert first is not second
    assert first.isomorphic(second)

    marker = (
        URIRef("urn:effo:loader-isolation:subject"),
        URIRef("urn:effo:loader-isolation:predicate"),
        URIRef("urn:effo:loader-isolation:object"),
    )
    assert marker not in first
    first.add(marker)
    assert marker not in second
    assert marker not in load_locked_schema(ROOT, closure)
