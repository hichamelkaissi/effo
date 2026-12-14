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


def test_macro_profile_retains_cardinality_and_lock_count_gates(locked_profile):
    """The macro wrapper must enforce repository size and source-declared totals."""
    from scripts.profile_lock_validation import check_macroeconomic_extension

    root, previous, current = locked_profile
    folder = root / "docs/validation"
    folder.mkdir(parents=True, exist_ok=True)
    registry_dir = root / "registry/domains/macroeconomics"
    registry_dir.mkdir(parents=True, exist_ok=True)
    (folder / "base-profile-lock.json").write_text(json.dumps(previous), encoding="utf-8")
    current["term_count"] = 1
    (folder / "extension-profile-lock.json").write_text(json.dumps(current), encoding="utf-8")
    (registry_dir / "extension.json").write_text(
        (root / "registry.json").read_text(encoding="utf-8"), encoding="utf-8"
    )
    ontology = root / "ontology"
    ontology.mkdir()
    (ontology / "one.ttl").write_text("", encoding="utf-8")
    (ontology / "two.ttl").write_text("", encoding="utf-8")

    def validate(expected=2):
        return check_macroeconomic_extension(root, "base", "extension", expected)

    assert validate() == (2, 1)
    with pytest.raises(ValueError, match="Expected 3 registered modules"):
        validate(3)
    (ontology / "two.ttl").unlink()
    with pytest.raises(ValueError, match="Ontology tree has fewer than 2"):
        validate()
    (ontology / "two.ttl").write_text("", encoding="utf-8")
    current["term_count"] = 999
    (folder / "extension-profile-lock.json").write_text(json.dumps(current), encoding="utf-8")
    with pytest.raises(ValueError, match="Profile and registry term-count mismatch"):
        validate()


@pytest.mark.parametrize(
    "module_name, previous, current, expected",
    [
        ("check_solow_swan_growth_profile", "epistemic-guardian", "solow-swan-growth", 35),
        ("check_ramsey_cass_koopmans_profile", "solow-swan-growth", "ramsey-cass-koopmans-growth", 36),
    ],
)
def test_macro_entry_points_preserve_two_count_api(
    monkeypatch, tmp_path, module_name, previous, current, expected
):
    import importlib

    module = importlib.import_module("scripts." + module_name)
    received = []

    def fake_check(*args):
        received.append(args)
        return (expected, 5)

    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "check_macroeconomic_extension", fake_check)
    assert module.check() == (expected, 5)
    assert received == [(tmp_path, previous, current, expected)]


def test_diamond_olg_preserves_both_named_validation_routes(monkeypatch, tmp_path):
    from scripts import check_diamond_olg_profile as module

    calls = []

    def fake_check(*args):
        calls.append(args)
        return args[-1], 6

    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "check_macroeconomic_extension", fake_check)
    assert module.check("macroeconomic-model-evolution") == (37, 6)
    assert module.check() == (38, 6)
    assert calls == [
        (tmp_path, "ramsey-cass-koopmans-growth", "macroeconomic-model-evolution", 37),
        (tmp_path, "macroeconomic-model-evolution", "diamond-overlapping-generations-growth", 38),
    ]
    with pytest.raises(AssertionError):
        module.check("nonexistent-stage")


def test_game_theory_foundation_retains_integer_check_api(monkeypatch, tmp_path):
    from scripts import check_game_theory_profile as module

    calls = []

    def verify(*args, **kwargs):
        calls.append((args, kwargs))
        return 25

    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "check_extension_profile", verify)
    assert module.check() == 25
    assert len(calls) == 1
    assert calls[0][0][0] == tmp_path
    assert calls[0][0][3] == "registry/domains/game-theory/game-theory.json"


def test_epistemic_game_profile_chain_preserves_two_stage_api(monkeypatch, tmp_path):
    from scripts import check_epistemic_game_information_profiles as module

    calls = []

    def verify(*args, **kwargs):
        calls.append((args, kwargs))
        return 24 + len(calls)

    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "check_extension_profile", verify)
    for index, (previous, current, registry_name) in enumerate(module.STEPS, 1):
        registry = tmp_path / registry_name
        registry.parent.mkdir(parents=True, exist_ok=True)
        registry.write_text(json.dumps({"term_count": 40 + index}), encoding="utf-8")

    assert module.check() == [(25, 41), (26, 42)]
    assert len(calls) == 2
    for (args, _), (previous, current, registry_name) in zip(calls, module.STEPS):
        assert args[:4] == (
            tmp_path, "docs/validation/" + previous,
            "docs/validation/" + current, registry_name,
        )


@pytest.mark.parametrize(
    "module_name,current_lock,expected,registry",
    [
        (
            "check_macroeconomics_national_accounts_profile",
            "macroeconomics-national-accounts", 31,
            "national-accounts-foundations",
        ),
        (
            "check_macroeconomic_models_profile",
            "macroeconomic-models", 32, "macroeconomic-models",
        ),
    ],
)
def test_early_macro_validators_preserve_count_and_return_contract(
    monkeypatch, tmp_path, module_name, current_lock, expected, registry
):
    """Older macro profile locks lack a term_count: use registry, not new lock keys."""
    import importlib

    module = importlib.import_module("scripts." + module_name)
    lock = tmp_path / module.CURRENT_LOCK
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text(
        json.dumps({"modules": {str(i): {} for i in range(expected)}}),
        encoding="utf-8",
    )
    reg = tmp_path / module.REGISTRY
    reg.parent.mkdir(parents=True, exist_ok=True)
    reg.write_text(json.dumps({"term_count": 9}), encoding="utf-8")
    called = []

    def verify(*args, **kwargs):
        called.append(args)
        return expected

    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "check_extension_profile", verify)
    assert module.check() == (expected, 9)
    assert len(called) == 1 and called[0][0] == tmp_path
    assert called[0][0][3] == module.REGISTRY
    lock.write_text(json.dumps({"modules": {}}), encoding="utf-8")
    with pytest.raises(ValueError, match="Expected .* registered modules"):
        module.check()
    assert len(called) == 1
