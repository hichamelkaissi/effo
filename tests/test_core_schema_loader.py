"""Differential contracts for the shared core schema loader.

Each existing closure checker is still authoritative; this compares the new
loader against the original explicit union and checks graph isolation.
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
def test_core_schema_loader_matches_original_union(module, closure_name):
    closure = getattr(module, closure_name)(ROOT)
    expected = Graph()
    for row in closure["modules"].values():
        expected += parse(ROOT / row["path"])

    actual = load_locked_schema(ROOT, closure)
    assert actual.isomorphic(expected)
    assert module.schema_graph(ROOT).isomorphic(expected)

    # Each call is independent: neither callers nor fixtures may contaminate
    # another validator's schema graph by mutating its result.
    marker = (
        URIRef("urn:effo:loader-isolation:subject"),
        URIRef("urn:effo:loader-isolation:predicate"),
        URIRef("urn:effo:loader-isolation:object"),
    )
    assert marker not in actual
    actual.add(marker)
    assert marker not in load_locked_schema(ROOT, closure)
    assert marker not in module.schema_graph(ROOT)
