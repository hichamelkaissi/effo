"""Fail-closed tests for additive ontology profile verification.

Synthetic Turtle and lock files exercise the shared validator independently
of EFFO's immutable historical manifests.
"""
import hashlib
import json

import pytest

from scripts.profile_lock_validation import check_extension_profile


BASE_IRI = "urn:effo:test:base"
NEW_IRI = "urn:effo:test:extension"


@pytest.fixture
def locked_profile(tmp_path):
    base = tmp_path / "base.ttl"
    ext = tmp_path / "extension.ttl"
    base.write_text(
        '@prefix owl: <http://www.w3.org/2002/07/owl#> .\n'
        f'<{BASE_IRI}> a owl:Ontology ; owl:versionIRI <urn:base:v1> .\n',
        encoding="utf-8",
    )
    ext.write_text(
        '@prefix owl: <http://www.w3.org/2002/07/owl#> .\n'
        '@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n'
        f'<{NEW_IRI}> a owl:Ontology ; owl:imports <{BASE_IRI}> ;'
        ' owl:versionIRI <urn:extension:v1> .\n'
        '<urn:effo:test:new-class> a owl:Class ; rdfs:label "New class" ;'
        ' rdfs:comment "Test extension term" .\n',
        encoding="utf-8",
    )
    def entry(path, imports, version):
        return {
            "path": path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "imports": imports,
            "version": version,
        }
    base_entry = entry(base, [], "urn:base:v1")
    new_entry = entry(ext, [BASE_IRI], "urn:extension:v1")
    previous = {"root": BASE_IRI, "modules": {BASE_IRI: base_entry}}
    current = {
        "root": NEW_IRI,
        "modules": {BASE_IRI: base_entry, NEW_IRI: new_entry},
    }
    (tmp_path / "previous.json").write_text(json.dumps(previous), encoding="utf-8")
    (tmp_path / "current.json").write_text(json.dumps(current), encoding="utf-8")
    (tmp_path / "registry.json").write_text(
        json.dumps({"terms": [{"iri": "urn:effo:test:new-class"}], "term_count": 1}),
        encoding="utf-8",
    )
    return tmp_path, previous, current


def check(root):
    return check_extension_profile(
        root,
        "previous.json",
        "current.json",
        "registry.json",
        previous_name="baseline",
        domain_name="Extension",
        print_name="Extension",
    )


def test_additive_profile_accepts_verified_single_module(locked_profile):
    root, _, _ = locked_profile
    assert check(root) == 2


@pytest.mark.parametrize(
    "change, expected",
    [
        ("historical", "Historical baseline profile was changed"),
        ("import", "Unexpected extension module imports"),
        ("cycle", "Cyclic OWL imports"),
        ("digest", "Byte pin mismatch"),
        ("registry", "Extension registry differs"),
    ],
)
def test_additive_profile_rejects_contract_drift(locked_profile, change, expected):
    root, previous, current = locked_profile
    if change == "historical":
        current["modules"][BASE_IRI] = {**current["modules"][BASE_IRI], "version": "wrong"}
    elif change == "import":
        current["modules"][NEW_IRI]["imports"] = []
    elif change == "cycle":
        # Both registered modules retain declared identities and are reachable.
        previous["modules"][BASE_IRI]["imports"] = [NEW_IRI]
        current["modules"][BASE_IRI]["imports"] = [NEW_IRI]
        (root / "previous.json").write_text(json.dumps(previous), encoding="utf-8")
    elif change == "digest":
        current["modules"][NEW_IRI]["sha256"] = "0" * 64
    elif change == "registry":
        (root / "registry.json").write_text(
            json.dumps({"terms": [{"iri": "urn:wrong"}], "term_count": 1}),
            encoding="utf-8",
        )
    (root / "current.json").write_text(json.dumps(current), encoding="utf-8")
    with pytest.raises(ValueError, match=expected):
        check(root)


@pytest.mark.parametrize(
    "module_name, registry_name",
    [
        ("check_signalling_screening_profile", "signalling-screening"),
        ("check_equilibrium_refinements_profile", "equilibrium-refinements"),
        ("check_global_games_selection_profile", "global-games-selection"),
    ],
)
def test_game_theory_entry_points_preserve_result_contract(
    monkeypatch, tmp_path, module_name, registry_name
):
    """Refactoring must preserve established two-number check() results."""
    import importlib

    module = importlib.import_module("scripts." + module_name)
    registry = tmp_path / "registry/domains/game-theory" / (registry_name + ".json")
    registry.parent.mkdir(parents=True, exist_ok=True)
    registry.write_text(json.dumps({"term_count": 7}), encoding="utf-8")
    called = []

    def verify(*args, **kwargs):
        called.append((args, kwargs))
        return 29

    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "check_extension_profile", verify)
    assert module.check() == (29, 7)
    assert len(called) == 1
    assert called[0][0][0] == tmp_path
    assert called[0][0][3] == module.REGISTRY
