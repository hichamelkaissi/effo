import json

from scripts.check_retirement_compatibility import REGISTRY, compare_retirement


PREFIXES = """@prefix e: <urn:retirement-test:> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""
ROLE = "e:old a owl:ObjectProperty ; rdfs:domain e:Assessment .\n"
RESTRICTION = "e:Assessment rdfs:subClassOf [ a owl:Restriction ; owl:onProperty e:uses ; owl:someValuesFrom e:Source ] .\n"


def write_module(root, path, iri, body):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(f"{PREFIXES}e:{iri} a owl:Ontology .\n{body}", encoding="utf-8")


def test_retirement_gate_preserves_legacy_closures_and_checks_anonymous_axioms(tmp_path):
    baseline, candidate = tmp_path / "baseline", tmp_path / "candidate"
    active, legacy = "ontology/authoring/active.ttl", "ontology/legacy.ttl"
    for root in (baseline, candidate):
        registry = root / REGISTRY
        registry.parent.mkdir(parents=True)
        registry.write_text(json.dumps({"profiles": []}), encoding="utf-8")
        write_module(root, legacy, "legacy", "e:legacy owl:imports e:active .\n")
    write_module(baseline, active, "active", ROLE + RESTRICTION)
    write_module(candidate, active, "active", RESTRICTION)
    write_module(candidate, legacy, "legacy", "e:legacy owl:imports e:active, e:compatibility .\n")
    compatibility = "ontology/compatibility.ttl"
    write_module(candidate, compatibility, "compatibility", ROLE + "e:old owl:deprecated true .\n")
    (candidate / REGISTRY).write_text(json.dumps({"profiles": [{
        "authoring_profile": active, "legacy_profile": legacy,
        "retirements": [{"predicate": "urn:retirement-test:old"}],
    }]}), encoding="utf-8")

    result = compare_retirement(baseline, candidate)
    assert result["errors"] == []
    assert result["legacy_closures_checked"] == 1
    assert result["profiles"][0]["authoring_object_properties"] == 0

    write_module(candidate, compatibility, "compatibility", ROLE.replace("e:Assessment", "e:OtherAssessment"))
    assert any("urn:retirement-test:legacy: vocabulary payload changed" in error
               for error in compare_retirement(baseline, candidate)["errors"])

    write_module(candidate, compatibility, "compatibility", ROLE)
    write_module(candidate, active, "active", RESTRICTION.replace("e:Source", "e:Record"))
    assert any("urn:retirement-test:legacy: anonymous axiom payload changed" in error
               for error in compare_retirement(baseline, candidate)["errors"])
