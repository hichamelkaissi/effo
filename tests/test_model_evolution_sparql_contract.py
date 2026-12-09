"""Regression for typed model-change operations in real RDFLib/SPARQL.

The direct query tests run even when pySHACL is absent. They prevent a
well-formed, but silently ineffective SHACL-SPARQL constraint from passing CI.
"""
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, RDF, SH, XSD

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
D = Namespace("urn:effo:diamond-demo/")


def fixture():
    return Graph().parse(
        ROOT / "tests/fixtures/domains/diamond_olg_positive.ttl",
        format="turtle",
    )


def query_for(shape):
    graph = Graph().parse(
        ROOT / "constraints/domains/macroeconomics/macroeconomic-model-evolution.ttl",
        format="turtle",
    )
    specs = list(graph.objects(E[shape], SH.sparql))
    assert len(specs) == 1
    return str(graph.value(specs[0], SH.select))


@pytest.mark.parametrize(
    "shape,node,operation,old_property,new_property",
    [
        ("EvolutionAssumptionChangeShape", D.changedAssumption, "relax", E.emrAssumptionBefore, E.emrAssumptionAfter),
        ("EvolutionEquationChangeShape", D.changedEquation, "replace", E.emrEquationBefore, E.emrEquationAfter),
    ],
)
def test_evolution_sparql_detects_missing_before_and_after(shape, node, operation, old_property, new_property):
    query = query_for(shape)
    source = fixture()
    source.add((node, RDF.type, E.EconomicAssumptionChange if shape == "EvolutionAssumptionChangeShape" else E.EconomicEquationChange))
    op_property = E.emrChangeOperation if shape == "EvolutionAssumptionChangeShape" else E.emrEquationOperation
    source.set((node, op_property, Literal(operation, datatype=XSD.string)))
    source.set((node, old_property, D.oldComponent))
    source.set((node, new_property, D.newComponent))

    def violations(graph):
        return list(graph.query(query, initBindings={"this": node}))

    assert violations(source) == [], f"Valid {operation} must be allowed"
    for missing in (old_property, new_property):
        changed = Graph()
        changed += source
        changed.remove((node, missing, None))
        assert violations(changed), f"{shape} failed to detect missing {missing}"


@pytest.mark.parametrize(
    "operation,require_before,require_after",
    [("add", False, True), ("remove", True, False), ("retain", True, True), ("relax", True, True), ("strengthen", True, True), ("replace", True, True)],
)
def test_assumption_operation_requirements_are_not_overgeneralised(operation, require_before, require_after):
    query = query_for("EvolutionAssumptionChangeShape")
    g = Graph()
    node = D.caseAssumption
    g.add((node, RDF.type, E.EconomicAssumptionChange))
    g.add((node, E.emrChangeOperation, Literal(operation, datatype=XSD.string)))
    if require_before:
        g.add((node, E.emrAssumptionBefore, D.oldComponent))
    if require_after:
        g.add((node, E.emrAssumptionAfter, D.newComponent))
    assert not list(g.query(query, initBindings={"this": node})), operation
    for required, predicate in ((require_before, E.emrAssumptionBefore), (require_after, E.emrAssumptionAfter)):
        if required:
            h = Graph()
            h += g
            h.remove((node, predicate, None))
            assert list(h.query(query, initBindings={"this": node})), (operation, predicate)
