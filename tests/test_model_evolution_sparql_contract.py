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
        ("EvolutionAssumptionChangeShape", D.changedAssumption, "relax", E.economicAssumptionChangeBefore, E.economicAssumptionChangeAfter),
        ("EvolutionEquationChangeShape", D.changedEquation, "replace", E.economicEquationChangeBefore, E.economicEquationChangeAfter),
    ],
)
def test_evolution_sparql_detects_missing_before_and_after(shape, node, operation, old_property, new_property):
    query = query_for(shape)
    source = fixture()
    source.add((node, RDF.type, E.EconomicAssumptionChange if shape == "EvolutionAssumptionChangeShape" else E.EconomicEquationChange))
    op_property = E.economicAssumptionChangeOperation if shape == "EvolutionAssumptionChangeShape" else E.economicAssumptionChangeOperation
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
    g.add((node, E.economicAssumptionChangeOperation, Literal(operation, datatype=XSD.string)))
    if require_before:
        g.add((node, E.economicAssumptionChangeBefore, D.oldComponent))
    if require_after:
        g.add((node, E.economicAssumptionChangeAfter, D.newComponent))
    assert not list(g.query(query, initBindings={"this": node})), operation
    for required, predicate in ((require_before, E.economicAssumptionChangeBefore), (require_after, E.economicAssumptionChangeAfter)):
        if required:
            h = Graph()
            h += g
            h.remove((node, predicate, None))
            assert list(h.query(query, initBindings={"this": node})), (operation, predicate)


@pytest.mark.parametrize('case,expected', [
    ('unadopted_author_assessment', True), ('status_alone', False),
    ('sourced_revised_model', True), ('parent_model', False), ('different_claim', False),
    ('missing_source', False), ('challenged_warrant', False), ('open_defeater', False),
])
def test_agent_adoption_of_a_model_change_impact(case, expected):
    from pyshacl import validate
    from rdflib import Literal

    policy = Namespace('urn:effo:model-revision-adoption:')
    graph = fixture()
    graph.set((D.impact, E.economicModelChangeImpactStatus, Literal('supported', datatype=XSD.string)))
    if case != 'unadopted_author_assessment':
        graph.add((D.impact, RDF.type, policy.AdoptedRevisionImpact))
        graph.add((D.impact, policy.revision, D.revision))
        graph.add((D.impact, policy.context, D.childInquiry))
        graph.add((D.childInquiry, RDF.type, E.EpistemicEvaluationContext))
        graph.add((D.childInquiry, E.evaluationModel, D.model if case == 'parent_model' else D.novelModel))
        graph.add((D.claim, RDF.type, E.Proposition))
    if case not in {'unadopted_author_assessment', 'status_alone'}:
        graph.add((D.impact, policy.warrant, D.freshWarrant))
        graph.add((D.freshWarrant, RDF.type, E.GuardianInferenceWarrant))
        graph.add((D.freshWarrant, E.guardianWarrantConclusion, D.other if case == 'different_claim' else D.claim))
        graph.add((D.freshWarrant, E.guardianWarrantContext, D.childInquiry))
        status = 'challenged' if case == 'challenged_warrant' else 'supported'
        graph.add((D.freshWarrant, E.guardianWarrantDisposition, Literal(status, datatype=XSD.string)))
        graph.add((D.freshWarrant, E.guardianWarrantPremise, D.revisedPremise))
        graph.add((D.revisedPremise, RDF.type, E.Proposition))
        graph.add((D.freshWarrant, E.guardianWarrantEvidence, D.derivation))
        graph.add((D.derivation, RDF.type, E.EvidenceItem))
        if case != 'missing_source':
            graph.add((D.derivation, E.evidenceSource, D.novelSource))
        if case == 'open_defeater':
            graph.add((D.impact, policy.openDefeater, D.objection))
            graph.add((D.objection, E.guardianChallengeWarrant, D.freshWarrant))
    shapes = Graph().parse(ROOT / 'constraints/profiles/epistemology/model-revision-adoption.ttl')
    ok, _, report = validate(graph, shacl_graph=shapes, inference='none')
    assert bool(ok) is expected, str(report)
