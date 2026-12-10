"""Cross-domain vocabulary reuse with opt-in, non-equivalence alignment."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, SH

from scripts.audit_model_vocabulary import (
    validate as check_alignment,
    load_ontology,
    inventory_records,
)

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")


def load(rel):
    return Graph().parse(ROOT / rel, format="turtle")


def alignment():
    return load("mappings/optional-model-vocabulary-alignment.ttl")


def test_repository_wide_alignment_audit():
    result = check_alignment(ROOT)
    assert result["errors"] == []
    assert result["ontology_documents"] >= 38
    assert result["opt_in_alignment_axioms"] == 5
    assert sum(result["ontology_term_declarations"].values()) > 1000
    assert set(result["ontology_modules_by_layer"]) >= {"foundations", "core", "domains", "extensions"}



def test_inventory_is_full_and_source_attributed():
    graph, owners, _ = load_ontology(ROOT)
    inventory = inventory_records(graph, owners)
    audit = check_alignment(ROOT)
    assert len(inventory) == sum(audit["ontology_term_declarations"].values())
    indexed = {record["iri"]: record for record in inventory}
    assert "ontology/foundations/context.ttl" in indexed[str(E.ModelSpecification)]["modules"]
    assert "ontology/domains/game-theory/game-theory.ttl" in indexed[str(E.GameEquilibriumCandidate)]["modules"]
    assert "ontology/domains/macroeconomics/solow-swan-growth.ttl" in indexed[str(E.SolowGrowthParameter)]["modules"]
    assert "ontology/extensions/epistemology/epistemic-guardian.ttl" in indexed[str(E.GuardianInferenceWarrant)]["modules"]
    assert all(record["modules"] for record in inventory)


def test_existing_classes_align_by_subsumption_not_equivalence():
    bridge = alignment()
    assert (E.RamseySolowComparison, RDFS.subClassOf, E.ModelComparison) in bridge
    assert (E.MacroeconomicModelFamily, RDFS.subClassOf, E.ModelFamily) in bridge
    assert (E.MicroeconomicResult, RDFS.subClassOf, E.ScientificResult) in bridge
    assert not list(bridge.triples((None, OWL.equivalentClass, None)))
    assert not list(bridge.triples((None, OWL.sameAs, None)))
    assert not list(bridge.triples((None, OWL.deprecated, None)))


def test_legacy_result_reuses_foundation_proposition_and_model_interface():
    bridge = alignment()
    assert (E.resultModel, RDFS.subPropertyOf, E.resultSpecification) in bridge
    assert (E.resultClaim, RDFS.subPropertyOf, E.resultContent) in bridge
    # The source and target domain/range types are legitimate across modules.
    micro = load("ontology/domains/microeconomics/microeconomics.ttl")
    foundation = load("ontology/foundations/context.ttl")
    assert (E.resultModel, RDFS.range, E.ModelSpecification) in micro
    assert (E.resultSpecification, RDFS.range, E.ModelSpecification) in foundation
    assert (E.resultClaim, RDFS.range, E.Proposition) in micro
    assert (E.resultContent, RDFS.range, E.Proposition) in foundation


def test_unsafe_family_property_merge_is_prohibited():
    base = load("ontology/foundations/context.ttl")
    macro = load("ontology/domains/macroeconomics/macroeconomic-models.ttl")
    bridge = alignment()
    assert (E.ScientificModel, OWL.disjointWith, E.ModelSpecification) in base
    assert (E.memberOfFamily, RDFS.domain, E.ScientificModel) in base
    assert (E.mmFamily, RDFS.domain, E.MacroeconomicModelCase) in macro
    assert (E.MacroeconomicModelCase, RDFS.subClassOf, E.ModelSpecification) in macro
    assert (E.mmFamily, RDFS.subPropertyOf, E.memberOfFamily) not in bridge
    # A family classification is descriptive, not a proof that a formulation
    # is the same entity as the more general ScientificModel it specifies.


def test_candidates_are_not_silently_equated():
    bridge = alignment()
    for source, target in [
        (E.GameEquilibriumCandidate, E.ModelEquilibriumSolution),
        (E.GuardianInferenceWarrant, E.AssertionRecord),
        (E.SolowGrowthParameter, E.RamseyParameter),
        (E.EconomicModelEquivalenceAssessment, E.ModelComparison),
    ]:
        assert (source, RDFS.subClassOf, target) not in bridge
        assert (source, OWL.equivalentClass, target) not in bridge
    assert len(bridge) == 5


def test_open_ended_parameter_needs_no_named_theory_class():
    g = Graph()
    example = Namespace("urn:effo:phase2:novel/")
    g.add((example.theory, RDF.type, E.ScientificModel))
    g.add((example.specification, RDF.type, E.ModelSpecification))
    g.add((example.specification, E.specifiesModel, example.theory))
    g.add((example.specification, E.specificationComponent, example.unfamiliarParameter))
    g.add((example.unfamiliarParameter, RDF.type, E.InformationContent))
    assert (example.specification, E.specificationComponent, example.unfamiliarParameter) in g
    assert (example.unfamiliarParameter, RDF.type, E.SolowGrowthParameter) not in g
    assert (example.unfamiliarParameter, RDF.type, E.RamseyParameter) not in g
    assert not list(g.triples((example.specification, E.mmFamily, None)))


def test_existing_38_owl_modules_remain_locked():
    lock = json.loads((ROOT / "docs/validation/diamond-overlapping-generations-growth-profile-lock.json").read_text())
    assert len(lock["modules"]) == 38
    for iri, record in lock["modules"].items():
        path = ROOT / record["path"]
        assert path.is_file(), iri
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"], iri


def test_opt_in_bridge_is_not_an_owl_module_or_default_shacl_profile():
    assert not (ROOT / "ontology/profiles/optional-model-vocabulary-alignment.ttl").exists()
    assert not list(alignment().triples((None, RDF.type, SH.NodeShape)))
    assert not list(alignment().triples((None, OWL.imports, None)))
    assert not list(alignment().triples((None, RDF.type, OWL.Ontology)))


@pytest.mark.skipif(importlib.util.find_spec("pyshacl") is None, reason="real pySHACL unavailable locally")
@pytest.mark.parametrize("missing_legacy_model", [False, True])
def test_real_shacl_opt_in_generic_result_interface(missing_legacy_model):
    """With RDFS enabled, legacy micro results fulfil generic result fields."""
    from pyshacl import validate

    d = Namespace("urn:effo:phase2:micro/")
    g = Graph()
    g.add((d.result, RDF.type, E.MicroeconomicResult))
    g.add((d.result, E.resultClaim, d.proposition))
    g.add((d.proposition, RDF.type, E.Proposition))
    g.add((d.model, RDF.type, E.ModelSpecification))
    g.add((d.scientificModel, RDF.type, E.ScientificModel))
    g.add((d.model, E.specifiesModel, d.scientificModel))
    if not missing_legacy_model:
        g.add((d.result, E.resultModel, d.model))
    ont = alignment()
    ont += load("ontology/foundations/context.ttl")
    ont += load("ontology/domains/microeconomics/microeconomics.ttl")
    ok, _, report = validate(
        data_graph=g,
        shacl_graph=load("constraints/science.ttl"),
        ont_graph=ont,
        inference="rdfs",
        advanced=True,
    )
    assert bool(ok) is (not missing_legacy_model), str(report)

@pytest.mark.skipif(importlib.util.find_spec("pyshacl") is None, reason="real pySHACL unavailable locally")
def test_real_shacl_unfamiliar_financial_model_without_family():
    """An unfamiliar model and a new component need no new named OWL class."""
    from pyshacl import validate

    d = Namespace("urn:effo:phase2:financial/")
    data = Graph()
    data.add((d.theory, RDF.type, E.ScientificModel))
    data.add((d.formulation, RDF.type, E.ModelSpecification))
    data.add((d.formulation, E.specifiesModel, d.theory))
    data.add((d.formulation, E.specificationComponent, d.unfamiliarComponent))
    data.add((d.unfamiliarComponent, RDF.type, E.InformationContent))
    ok, _, report = validate(
        data_graph=data,
        shacl_graph=load("constraints/science.ttl"),
        ont_graph=load("ontology/foundations/context.ttl"),
        inference="rdfs",
        advanced=True,
    )
    assert bool(ok), str(report)
