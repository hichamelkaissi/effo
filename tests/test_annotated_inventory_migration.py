"""Exact data migrations and live ontology declarations for the annotated review."""

import json
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef

from scripts.ontology_consolidation_v1 import (
    REGISTRY,
    canonical_iri,
    migrate_annotated_inventory_graph,
)

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
CASE = Namespace("urn:effo:test:migration:")


def review():
    return json.loads((ROOT / REGISTRY).read_text())["annotated_inventory_review"]


def test_retirements_replace_declarations_and_aligned_roles_still_have_parents():
    changes = review()
    vocabulary = Graph()
    for module in (ROOT / "ontology").rglob("*.ttl"):
        vocabulary.parse(module)

    for old, new in changes["retired_predicates"].items():
        old, new = URIRef(old), canonical_iri(ROOT, new)
        assert canonical_iri(ROOT, old) == new
        assert not list(vocabulary.triples((old, None, None)))
        assert not list(vocabulary.triples((None, old, None)))
        assert not list(vocabulary.triples((None, None, old)))
        assert any((new, RDF.type, kind) in vocabulary
                   for kind in (OWL.ObjectProperty, OWL.DatatypeProperty))

    for group, predicate, kind in (
        ("retained_subproperties", RDFS.subPropertyOf, OWL.ObjectProperty),
        ("retained_subclasses", RDFS.subClassOf, OWL.Class),
    ):
        for previous, parent in changes[group].items():
            old, new = URIRef(previous), canonical_iri(ROOT, previous)
            if old == new:
                assert (old, predicate, canonical_iri(ROOT, parent)) in vocabulary
            else:
                assert (old, RDF.type, kind) not in vocabulary
                assert (new, RDF.type, kind) in vocabulary
    for iri, label in changes["updated_labels"].items():
        if canonical_iri(ROOT, iri) == URIRef(iri):
            assert label in {str(value) for value in vocabulary.objects(URIRef(iri), RDFS.label)}


def test_legacy_migration_preserves_scoped_types_and_datatype_values():
    data = Graph()
    premise = BNode()
    method = Literal("fixed point under a stated tolerance")
    retired_model = E.financialOptimisationProblemAccountModel
    old_numeric_method = E.financialNetworkENComputationReviewMethod
    application_roles = {
        old: new for old, new in review()["retired_predicates"].items()
        if old.startswith(str(E) + "consumer")
    }
    old_premise, = (URIRef(old) for old, new in application_roles.items()
                    if new == str(E.ruleApplicationPremiseAssessment))
    data.add((CASE.application, old_premise, premise))
    data.add((CASE.finance, retired_model, CASE.financeModel))
    data.add((CASE.micro, E.optimisationModel, CASE.microModel))
    data.add((CASE.clearing, old_numeric_method, method))
    migrated = migrate_annotated_inventory_graph(data)

    assert (CASE.application, E.ruleApplicationPremiseAssessment, premise) in migrated
    assert (CASE.application, RDF.type, E.ConsumerRuleApplication) in migrated
    assert (premise, RDF.type, E.AssumptionAssessment) in migrated
    assert (CASE.finance, E.optimisationModel, CASE.financeModel) in migrated
    assert (CASE.finance, RDF.type, E.FinancialOptimisationProblemAccount) in migrated
    assert (CASE.finance, RDF.type, E.OptimisationProblemDescription) not in migrated
    assert (CASE.micro, RDF.type, E.OptimisationProblemDescription) in migrated
    assert (CASE.clearing, E.numericalReviewMethodDescription, method) in migrated
    assert (CASE.clearing, RDF.type, E.FinancialNetworkENComputationReview) in migrated
    assert (CASE.clearing, old_numeric_method, method) in data
    assert not list(migrated.triples((None, old_numeric_method, None)))
