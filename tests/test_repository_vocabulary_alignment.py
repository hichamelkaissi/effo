"""Cross-domain vocabulary reuse with opt-in, non-equivalence alignment."""
import hashlib
import importlib.util
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph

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
    assert (E.macroeconomicModelCaseFamily, RDFS.domain, E.MacroeconomicModelCase) in macro
    assert (E.MacroeconomicModelCase, RDFS.subClassOf, E.ModelSpecification) in macro
    assert (E.macroeconomicModelCaseFamily, RDFS.subPropertyOf, E.memberOfFamily) not in bridge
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
    assert not list(g.triples((example.specification, E.macroeconomicModelCaseFamily, None)))


def test_existing_38_owl_modules_remain_locked():
    lock = json.loads((ROOT / "docs/validation/diamond-overlapping-generations-growth-profile-lock.json").read_text())
    assert len(lock["modules"]) == 38
    for iri, record in lock["modules"].items():
        path = ROOT / record["path"]
        assert path.is_file(), iri
        assert hashlib.sha256(historical_bytes(ROOT, record["path"])).hexdigest() == record["sha256"], iri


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


A2_REGISTRY = "registry/governance/representation-alignment-a2.json"


def test_a23_representation_extension_exact_reviewed_signatures():
    from scripts.audit_model_vocabulary import sub_class_of
    spec = json.loads((ROOT / A2_REGISTRY).read_text(encoding="utf-8"))
    bridge = load(spec["bridge_file"])
    target = load(spec["target_module"])
    entries = spec["safe_alignments"]
    expected = {(E[x["source"]], RDFS.subPropertyOf, E[x["target"]]) for x in entries}
    assert len(expected) == len(entries) == 7
    assert set(bridge) == expected
    # Check direct signatures and source-specific hierarchy rather than infer
    # a match merely from labels or an unconstrained source.
    for entry in entries:
        source = load(entry["module"])
        p, q = E[entry["source"]], E[entry["target"]]
        assert entry["question"] and entry["rationale"]
        assert (p, RDF.type, OWL.ObjectProperty) in source
        assert (q, RDF.type, OWL.ObjectProperty) in target
        assert set(source.objects(p, RDFS.domain)) == {E[entry["domain"]]}
        assert set(source.objects(p, RDFS.range)) == {E[entry["range"]]}
        assert set(target.objects(q, RDFS.domain)) == {E.InformationContent}
        assert set(target.objects(q, RDFS.range)) == {E[entry["range"]]}
        hierarchy = source + load("ontology/domains/international-economics-finance/international-relations-foundations.ttl")
        assert sub_class_of(hierarchy, E[entry["domain"]], E.InformationContent)
    for entry in spec["excluded"]:
        assert (E[entry["source"]], RDFS.subPropertyOf, E[entry["target"]]) not in bridge
        assert entry["reason"]
    assert not list(bridge.triples((None, OWL.imports, None)))


def test_a23_unseen_graph_generic_query_preserves_direction_and_stance():
    from owlrl import DeductiveClosure, RDFS_Semantics
    spec = json.loads((ROOT / A2_REGISTRY).read_text(encoding="utf-8"))
    bridge = load(spec["bridge_file"])
    d = Namespace("urn:effo:a2:unseen:")
    graph = Graph()
    graph.add((d.transfer, E.industrialTransferAssessmentPremise, d.premise))
    graph.add((d.transfer, E.industrialTransferAssessmentCandidateClaim, d.conclusion))
    graph.add((d.revision, E.industrialEpistemicRevisionSource, d.source))
    graph.add((d.mechanism, E.internationalMechanismDescriptionAssessmentSource, d.source))
    graph.add((d.other, E.representationProposition, d.otherClaim))
    graph.add((d.assessment, E.industrialHypothesisAssessmentClaim, d.unverified))
    before = Graph()
    before += graph
    DeductiveClosure(RDFS_Semantics).expand(before)
    assert (d.transfer, E.representationProposition, d.premise) not in before
    graph += bridge
    graph += load(spec["target_module"])
    DeductiveClosure(RDFS_Semantics).expand(graph)
    assert set(graph.objects(d.transfer, E.representationProposition)) == {d.premise, d.conclusion}
    assert set(graph.subjects(E.representationSource, d.source)) == {d.revision, d.mechanism}
    assert (d.transfer, E.industrialTransferAssessmentPremise, d.conclusion) not in graph
    assert (d.other, E.industrialTransferAssessmentCandidateClaim, d.otherClaim) not in graph
    assert (d.assessment, E.representationProposition, d.unverified) not in graph
    assert (d.assessment, RDF.type, E.InformationContent) not in graph
    assert not list(graph.triples((d.transfer, E.assertsContent, None)))


def test_a23_role_preserving_query_families_match_declared_ranges():
    spec = json.loads((ROOT / A2_REGISTRY).read_text(encoding="utf-8"))
    bridge = load(spec["bridge_file"])
    seen = set()
    for family in spec["reviewed_query_families"]:
        for member in family["members"]:
            p = E[member["property"]]
            source = load(member["module"])
            assert p not in seen
            seen.add(p)
            assert (p, RDF.type, OWL.ObjectProperty) in source
            assert set(source.objects(p, RDFS.range)) == {E[family["range"]]}
            assert member["role"]
            assert not list(bridge.triples((p, RDFS.subPropertyOf, None)))
    assert len(seen) == 17


def test_a23_cross_domain_projection_preserves_original_roles():
    spec = json.loads((ROOT / A2_REGISTRY).read_text(encoding="utf-8"))
    d = Namespace("urn:effo:a2:unseen-projection:")
    data = Graph()
    data.add((d.transfer, E.industrialTransferAssessmentSourceContext, d.origin))
    data.add((d.transfer, E.industrialTransferAssessmentTargetContext, d.destination))
    data.add((d.composition, E.scopedMechanismCompositionContext, d.destination))
    data.add((d.step, E.conditionalCompositionStepModel, d.model))
    data.add((d.assessment, E.industrialHypothesisAssessmentEvidence, d.evidence))
    data.add((d.unclassified, E.representationAbout, d.destination))
    family = next(f for f in spec["reviewed_query_families"] if f["family"] == "context")
    values = " ".join(f"(<{E[m['property']]}> {json.dumps(m['role'])})"
                      for m in family["members"])
    query = ("SELECT ?record ?predicate ?value ?role WHERE { VALUES (?predicate ?role) { "
             + values + " } ?record ?predicate ?value . }")
    before = set(data)
    results = {(row.record, row.predicate, row.value, str(row.role))
               for row in data.query(query)}
    assert results == {
        (d.transfer, E.industrialTransferAssessmentSourceContext, d.origin, "transfer origin"),
        (d.transfer, E.industrialTransferAssessmentTargetContext, d.destination, "transfer destination"),
        (d.composition, E.scopedMechanismCompositionContext, d.destination, "composition review scope"),
    }
    assert set(data) == before
    assert (d.transfer, E.industrialTransferAssessmentSourceContext, d.destination) not in data
    assert (d.assessment, E.hasEvidence, d.evidence) not in data


def test_a24_comparative_ablation_all_reviewed_predicates():
    """Identical synthetic ABox; measure marginal entailment and query coverage."""
    from owlrl import DeductiveClosure, RDFS_Semantics
    spec = json.loads((ROOT / A2_REGISTRY).read_text(encoding="utf-8"))
    d = Namespace("urn:effo:a24:ablation:")
    data = Graph()
    schema = load(spec["target_module"])
    modules = {e["module"] for e in spec["safe_alignments"]}
    modules.update(m["module"] for f in spec["reviewed_query_families"] for m in f["members"])
    for module in sorted(modules):
        schema += load(module)
    schema += load("ontology/domains/international-economics-finance/international-relations-foundations.ttl")
    expected = set()
    for i, entry in enumerate(spec["safe_alignments"]):
        s, o = d[f"mapped{i}"], d[f"value{i}"]
        data.add((s, E[entry["source"]], o))
        expected.add((s, E[entry["target"]], o))
    projected = set()
    for family in spec["reviewed_query_families"]:
        for member in family["members"]:
            p = E[member["property"]]
            s, o = d[member["property"]], d[member["property"] + "_value"]
            data.add((s, p, o))
            projected.add((s, p, o, member["role"]))
    data.add((d.control, E.representationProposition, d.control_value))
    original = set(data)
    baseline = data + schema
    aligned = baseline + load(spec["bridge_file"])
    for graph in (baseline, aligned):
        DeductiveClosure(RDFS_Semantics).expand(graph)
        assert original <= set(graph)
    assert len(expected) == 7
    assert not expected.intersection(baseline)
    assert expected <= set(aligned)
    generic = {E.representationProposition, E.representationSource}
    gained = {(s,p,o) for s,p,o in aligned - baseline if p in generic and str(s).startswith(str(d))}
    assert gained == expected
    assert not any((d.control, E[e["source"]], d.control_value) in aligned for e in spec["safe_alignments"])
    assert not list(aligned.triples((d.control, E.assertsContent, None)))
    before_query = set(aligned)
    result = set()
    for family in spec["reviewed_query_families"]:
        values = " ".join(f"(<{E[m['property']]}> {json.dumps(m['role'])})" for m in family["members"])
        query = ("SELECT ?record ?predicate ?value ?role WHERE { VALUES (?predicate ?role) { "
                 + values + " } ?record ?predicate ?value . }")
        result.update((row.record, row.predicate, row.value, str(row.role)) for row in aligned.query(query))
    assert result == projected
    assert len(result) == 17
    assert set(aligned) == before_query
    assert set(data) == original
    print("A2 ablation: A=0 added generic edges; B=7; C=7 plus 17 canonical role-tagged query rows (post-consolidation)")


def test_a24_alignment_does_not_change_paper_conditional_closure():
    from scripts.g2_external_generalisation import case_graph, actual_conclusions, oracle_conclusions
    from owlrl import DeductiveClosure, RDFS_Semantics
    manifest = json.loads((ROOT / "docs/specifications/evaluation/a2-paper-benchmark.json").read_text(encoding="utf-8"))
    spec = json.loads((ROOT / A2_REGISTRY).read_text(encoding="utf-8"))
    bridge = load(spec["bridge_file"])
    for paper in manifest["cases"]:
        case = dict(paper, source_ids=[paper["id"]])
        graph, _ = case_graph(case)
        baseline = graph + load(spec["target_module"])
        aligned = baseline + bridge
        for configuration in (baseline, aligned):
            DeductiveClosure(RDFS_Semantics).expand(configuration)
            actual, _ = actual_conclusions(case, configuration)
            assert actual == oracle_conclusions(case) == set(case["expected_new_conclusions"])
            assert not actual.intersection(case["expected_not_entailed"])
