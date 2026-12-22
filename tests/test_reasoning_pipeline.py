import pytest
from rdflib import Dataset, URIRef

from scripts.check_financial_network_foundations_profile import check as check_network_profile
from scripts.check_guardian_integration_phase10 import check as check_guardian_profile
from scripts.g10_final_acceptance import engineering as evaluate_reasoning
from scripts.rr5_kg_readiness import DEFAULT_CONTRACT, DEFAULT_DATA, audit_dataset
from scripts.rr6_blind_stack import check_manifest
from scripts.rr6_final_acceptance import (
    create_freeze, engineering as evaluate_readiness, file_hash, read_json, write_json,
)
from scripts.validate_temporal import DATE, INSTANT, Endpoint, Extent, membership


def test_authored_reasoning_stress_and_premise_withdrawal(repository_root):
    result = evaluate_reasoning(repository_root, strict_repository=True)
    assert result["status"] == "engineering_passed_full_inventory_present"
    stress = result["authored_stress"]
    assert stress["case_count"] > 0 and stress["case_count"] == stress["passed_cases"]
    assert stress["false_positive"] == stress["false_negative"] == 0

    contracts = result["contracts"]
    assert contracts["g7_target_question.ttl"]["kg_contract"]["rdf_statements_reified"] > 0
    for name in ("g3_epistemic_cases.ttl", "g4_transfer_cases.ttl", "g7_target_question.ttl"):
        export = contracts[name]["kg_contract"]
        assert export["exact_quad_roundtrip"]
        assert export["promoted_factual_triples"] == 0
    revision = contracts["revision"]
    assert revision["no_longer_scoped"] > 0
    assert revision["archival_snapshot_preserved"] and revision["negation_not_inferred"]
    assert contracts["noninterference"]["unadopted_source_did_not_activate_premise"]
    assert result["independent_unseen_paper_performance"] == "unassessed"


def test_qualified_dataset_rejects_an_unregistered_named_graph(repository_root):
    contract = read_json(repository_root / DEFAULT_CONTRACT)
    dataset = Dataset(default_union=False)
    dataset.parse(repository_root / DEFAULT_DATA, format="trig")
    accepted = audit_dataset(dataset, contract)
    assert accepted["status"] == "passed"
    assert accepted["source_graphs_unchanged"] and accepted["world_assertions_generated"] == 0

    extra_graph = dataset.graph(URIRef("urn:effo:unregistered:graph"))
    extra_graph.add((
        URIRef("urn:effo:unregistered:claim"),
        URIRef("urn:effo:unregistered:property"),
        URIRef("urn:effo:unregistered:referent"),
    ))
    snapshot = set(dataset.quads((None, None, None, None)))
    rejected = audit_dataset(dataset, contract)
    assert rejected["status"] == "blocked"
    assert [(issue["code"], issue["graph"]) for issue in rejected["issues"]] == [
        ("undeclared_named_graph", str(extra_graph.identifier)),
    ]
    assert rejected["world_assertions_generated"] == 0
    assert set(dataset.quads((None, None, None, None))) == snapshot


def test_readiness_preserves_the_external_evaluation_boundary(repository_root):
    result = evaluate_readiness(repository_root)
    assert result["status"] == "engineering_passed_full_inventory", result
    assert not result["missing_required"] and not result["errors"], result
    assert not result["scientific_certification"]
    assert result["independent_paper_evaluation"] == "not_evaluated"


def test_standalone_validators_still_verify_relocated_examples(repository_root):
    network = check_network_profile(repository_root)
    assert network["historical_phase9_preserved"] and not network["release_certified"]
    guardian = check_guardian_profile(repository_root)
    assert guardian["historical_guardian_preserved"] and not guardian["release_certified"]
    assert not guardian["institutional_claims_accepted_as_true"]


def test_blind_intake_binds_inputs_and_rejects_substitution(repository_root, tmp_path):
    freeze = tmp_path / "freeze.json"
    write_json(freeze, create_freeze(repository_root, require_committed=False))
    source = tmp_path / "independent_challenges/cases"
    source.mkdir(parents=True)
    files = {
        "data": source / "case.trig",
        "reviews": source / "reviews.ttl",
        "compositions": source / "compositions.ttl",
        "rr5_dataset": source / "partitions.trig",
        "rr5_contract": source / "partitions.json",
    }
    for path in files.values():
        path.write_text("{}\n" if path.suffix == ".json" else "# Admission fixture\n", encoding="utf-8")
    manifest = {
        "schema_version": 1,
        "gate": "RR6",
        "mode": "cross_stack_blind_input",
        "freeze_sha256": file_hash(freeze),
        "protocol_id": "authored-admission-contract",
        "cases": [{
            "id": "authored-case", "source_id": "authored-source",
            "inputs": {field: path.relative_to(tmp_path).as_posix() for field, path in files.items()},
            "sha256": {field: file_hash(path) for field, path in files.items()},
        }],
    }
    assert check_manifest(
        manifest, freeze, repository_root, require_committed=False, challenge_root=tmp_path,
    )[0][1] == files
    files["reviews"].write_text("# Different evidence\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Input content fingerprint mismatch"):
        check_manifest(manifest, freeze, repository_root, require_committed=False, challenge_root=tmp_path)


@pytest.mark.parametrize(
    ("query", "domain", "expected"),
    [
        ("2030-01-01T00:00:00.0001Z", INSTANT, "DefiniteInside"),
        ("2029-12-31T19:00:00.0002-05:00", INSTANT, "DefiniteOutside"),
        ("2030-01-01", DATE, "Indeterminate"),
    ],
)
def test_time_window_preserves_precision_and_has_an_exclusive_end(query, domain, expected):
    window = Extent(
        "Specified", INSTANT, "Interval",
        Endpoint("Exact", "2030-01-01T00:00:00.0001Z"),
        Endpoint("Exact", "2030-01-01T00:00:00.0002Z"),
    )
    assert membership(window, query, domain) == expected
