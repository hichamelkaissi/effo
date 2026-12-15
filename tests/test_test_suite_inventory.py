"""Lightweight tests of the static, non-destructive functional test inventory."""
from pathlib import Path

import pytest

from scripts.test_suite_inventory import build_inventory, group_for


def test_groups_are_functional_not_phase_directories():
    assert group_for(Path("tests/test_rr4_mechanism_composition.py")) == "epistemic_reasoning"
    assert group_for(Path("tests/test_ief6_crises_integration.py")) == "domain_competencies"
    assert group_for(Path("tests/test_g5_structural_generalisation.py")) == "symbolic_reasoning"


def test_inventory_reports_workflow_overlap_without_dropping_cases(tmp_path):
    tests = tmp_path / "tests"
    workflows = tmp_path / ".github" / "workflows"
    tests.mkdir()
    workflows.mkdir(parents=True)
    for name in ("test_ief1.py", "test_ief2.py"):
        (tests / name).write_text("def test_a():\n    assert True\n", encoding="utf-8")
    (workflows / "first.yml").write_text("run: pytest tests/test_ief*.py\n", encoding="utf-8")
    (workflows / "second.yml").write_text("run: pytest tests/test_ief1.py\n", encoding="utf-8")
    report = build_inventory(tmp_path)
    assert report["counts"]["test_files"] == 2
    assert report["counts"]["test_function_definitions"] == 2
    assert report["counts"]["duplicate_body_candidate_groups"] == 1
    assert report["explicit_workflow_test_references"][".github/workflows/first.yml"] == ["tests/test_ief*.py"]
    assert report["explicit_workflow_test_references"][".github/workflows/second.yml"] == ["tests/test_ief1.py"]
    assert report["scope"] == "static_inventory_not_test_execution"


def test_inventory_reports_root_yaml_as_dormant_not_active(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / "unused.yml").write_text("name: dormant\n", encoding="utf-8")
    report = build_inventory(tmp_path)
    assert report["root_level_dormant_yaml"] == ["unused.yml"]
    assert report["counts"]["workflow_files"] == 0


def test_new_ief_structural_contract_suite_is_grouped_by_function():
    assert group_for(Path("tests/test_ontology_schema_contracts.py")) == "ontology_foundations"
    assert group_for(Path("tests/test_bounded_rdfs_shared.py")) == "ontology_foundations"


def test_functional_groups_have_unique_registered_markers():
    from scripts.test_suite_inventory import GROUP_MARKERS
    assert len(GROUP_MARKERS) == len(set(GROUP_MARKERS.values()))
    assert set(GROUP_MARKERS) >= {
        "domain_competencies", "symbolic_reasoning", "epistemic_reasoning",
        "ontology_foundations", "interoperability_integration",
        "validation_infrastructure",
    }

def test_consolidated_symbolic_workflow_keeps_all_unique_gate_checks():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github/workflows/symbolic-reasoning-acceptance.yml").read_text(encoding="utf-8")
    for name in (
        "tests/test_g3_epistemic_audit.py",
        "tests/test_g4_contextual_transfer.py",
        "tests/test_g5_structural_generalisation.py",
        "tests/test_g6_unseen_evaluation.py",
        "tests/test_g7_assumption_discovery.py",
        "tests/test_g8_independent_research.py",
        "scripts.g3_epistemic_audit",
        "scripts.g4_contextual_transfer",
        "scripts.g5_structural_generalisation",
        "scripts.g6_unseen_evaluation",
        "independent_unseen_generalisation",
        "blinded_unseen_problem_performance",
        "new_ontology_terms",
        "asserted_real_world_facts",
        "independent_paper_gold",
        "xfail_strict=true",
    ):
        assert name in workflow, name
    assert "pull_request:" in workflow
    assert "workflow_dispatch:" in workflow
    for filename in (
        "g3-epistemic-acceptance.yml",
        "g4-contextual-transfer-acceptance.yml",
        "g5-structural-generality-acceptance.yml",
        "g6-unseen-evaluation-acceptance.yml",
        "g7-assumption-discovery-acceptance.yml",
        "g8-independent-research-acceptance.yml",
    ):
        assert not (root / ".github/workflows" / filename).exists(), filename


def test_specialist_workflow_keeps_domain_audits_and_no_skip_policy():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github/workflows/specialist-domain-audits.yml").read_text(encoding="utf-8")
    for name in (
        "tests/domains/risk_management/test_risk_management_r[1-7].py",
        "tests/domains/market_microstructure/test_market_microstructure_mm[1-7].py",
        "tests/domains/machine_learning/test_machine_learning_ml[1-8].py",
        "scripts.r7_acceptance_audit",
        "scripts.mm7_acceptance_audit",
        "scripts.ml8_acceptance_audit",
        "fail-fast: false",
        "--check",
        "--strict-markers",
        "xfail_strict=true",
    ):
        assert name in workflow, name
    for filename in (
        "risk-management-acceptance-audit.yml",
        "market-microstructure-acceptance-audit.yml",
        "ml-acceptance-audit.yml",
    ):
        assert not (root / ".github/workflows" / filename).exists(), filename

def test_epistemic_stack_workflow_retains_independent_gates():
    root = Path(__file__).resolve().parents[1]
    path = root / ".github/workflows/epistemic-stack-acceptance.yml"
    assert path.is_file()
    content = path.read_text(encoding="utf-8")
    # These are intentionally distinct acceptance oracles, not just repeated tests.
    required = (
        "scripts.rr1_referent_acceptance",
        "scripts.ontological_strata_audit",
        "scripts.rr2_scoped_referents",
        "scripts.rr3_guarded_generalisation",
        "scripts.rr4_mechanism_composition",
        "scripts.rr5_kg_readiness",
        "audit_g9_view",
        "rr4_generic_reviews.ttl",
        "rr4_direct_warrants.ttl",
        "rr5_partitioned_hypothetical.trig",
        "guarded-generalisation-review.ttl",
        "scoped-referent-review.ttl",
        "representation-referent-review.ttl",
        "scoped-mechanism-composition-review.ttl",
        "epistemic-kg-readiness-review.ttl",
        "g9_qualified_export",
        "world_assertions_generated",
        "scientific_truth",
        "independent_unseen_papers",
        "--strict-markers",
        "xfail_strict=true",
    )
    for item in required:
        assert item in content, item
    for stage in (
        "test_rr1_representation_referent.py",
        "test_rr1_precommit_semantics.py",
        "test_rr2_scoped_referents.py",
        "test_rr3_guarded_generalisation.py",
        "test_rr4_mechanism_composition.py",
        "test_rr5_kg_readiness.py",
    ):
        assert stage in content, stage
    obsolete = (
        "representation-referent-acceptance.yml",
        "rr2-scoped-referent-acceptance.yml",
        "rr3-guarded-generalisation-acceptance.yml",
        "rr4-scoped-mechanism-composition-acceptance.yml",
        "rr5-ontology-kg-readiness-acceptance.yml",
    )
    for name in obsolete:
        assert not (root / ".github/workflows" / name).exists(), name


def test_international_economics_workflow_has_six_competency_engines():
    root = Path(__file__).resolve().parents[1]
    path = root / ".github/workflows/international-economics-acceptance.yml"
    assert path.is_file()
    content = path.read_text(encoding="utf-8")
    assert "for stage in 1 2 3 4 5 6" in content
    assert "scripts.ief_comprehensive_acceptance" in content
    assert "tests/domains/international_economics_finance/test_ief*.py" in content
    assert "tests/test_ontology_schema_contracts.py" in content
    assert "SH.ValidationResult" in content
    assert "--strict" in content and "--junitxml" in content

def test_retired_execution_paths_remain_absent_and_recoverable():
    """One repository-wide gate for all retired generated execution artefacts.

    The restoration manifests are evidence; no historical suite or semantic
    lock is removed. New nested JUnit reports must also fail the guard.
    """
    import json

    root = Path(__file__).resolve().parents[1]
    archive = root / 'docs/validation/archive'
    manifests = (
        'retired-pytest-reports-2026-12-14.json',
        'retired-nested-pytest-reports-2026-12-14.json',
        'retired-local-execution-snapshots-2026-12-14.json',
    )
    retired = set()
    for name in manifests:
        payload = json.loads((archive / name).read_text(encoding='utf-8'))
        assert payload['source_commit'], name
        assert payload['files'], name
        for entry in payload['files']:
            path = entry['path']
            assert path not in retired, ('duplicate retired path', path)
            assert path.startswith('docs/validation/'), path
            assert not path.startswith('docs/validation/archive/'), path
            assert entry['bytes'] > 0, path
            assert entry.get('sha256') or entry.get('git_blob_sha1'), path
            retired.add(path)

    assert len(retired) == 21  # 16 earlier reports + 2 nested + 3 environment/OWL outputs.
    assert not [path for path in sorted(retired) if (root / path).exists()]

    folder = root / 'docs/validation'
    generated = {
        p.relative_to(root).as_posix()
        for pattern in ('pytest-alpha*.xml', 'pytest-alpha*.txt', 'alpha*-local-environment.txt')
        for p in folder.glob(pattern)
        if p.is_file()
    }
    generated |= {
        p.relative_to(root).as_posix()
        for p in folder.rglob('*.xml')
        if p.is_file() and (p.name == 'pytest.xml' or p.name.endswith('-local-pytest.xml'))
    }
    assert not generated, (
        'Generated execution reports belong in CI artefacts, not the active repository: '
        + str(sorted(generated))
    )


def test_readme_local_paths_resolve_in_active_repository():
    """Prevent documentation drift after whole-repository path retirement."""
    import re
    root = Path(__file__).resolve().parents[1]
    text = (root / "README.md").read_text(encoding="utf-8")
    # Markdown links only. Absolute URLs, anchors and mailto are not local paths.
    links = [item.split("#", 1)[0] for item in re.findall(r"\]\(([^)]+)\)", text)]
    missing = sorted({
        path for path in links
        if not path.startswith(("https://", "http://", "mailto:"))
        and not (root / path).exists()
    })
    assert not missing, "README links to missing repository paths: " + str(missing)


_PRESERVED_SNAPSHOT_MANIFESTS = {
    "retired-asset-pricing-unified-evidence-snapshots-2026-12-14.json": 6,
    "retired-asset-pricing-specialised-reasoning-snapshots-2026-12-14.json": 4,
    "retired-statistics-modular-planner-snapshots-2026-12-14.json": 4,
}


def _verify_preserved_snapshots(root: Path) -> None:
    """Fail closed on missing, altered or miscatalogued historical source bytes."""
    from hashlib import sha1
    import json

    archive = root / "docs/validation/archive"
    preserved = set()
    for name, count in _PRESERVED_SNAPSHOT_MANIFESTS.items():
        record = json.loads((archive / name).read_text(encoding="utf-8"))
        assert record["source_commit"] and record["restore_instruction"], name
        assert record["status"] == "preserved_immutable_historical_sources", name
        assert len(record["files"]) == count, name
        for entry in record["files"]:
            source = entry["path"]
            assert source not in preserved, ("duplicated historical source", source)
            assert source.startswith("docs/validation/archive/"), source
            assert ".." not in Path(source).parts, ("unsafe archive path", source)
            assert "/pre-integration/" in source, source
            assert source.endswith(".py.txt"), source
            assert entry["bytes"] > 0 and entry["git_blob_sha1"], source
            snapshot = root / source
            assert snapshot.is_file(), ("missing historical snapshot", source)
            raw = snapshot.read_bytes()
            assert len(raw) == entry["bytes"], source
            blob_id = sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
            assert blob_id == entry["git_blob_sha1"], source
            preserved.add(source)

    assert len(preserved) == 14


def test_retired_tc9_archived_sources_remain_recoverable_and_out_of_active_tree():
    """Preserve exact historical bytes without restoring executable pytest paths."""
    root = Path(__file__).resolve().parents[1]
    _verify_preserved_snapshots(root)
    for live in (
        "tests/test_unified_evidence.py",
        "tests/test_specialised_reasoning_closure.py",
        "scripts/plan_modular_competencies.py",
    ):
        assert (root / live).is_file(), live


def _make_synthetic_preserved_snapshots(root: Path):
    """Independent, tiny archive matching the real three-manifest contract."""
    from hashlib import sha1
    import json

    archive = root / "docs/validation/archive"
    archive.mkdir(parents=True)
    sources = []
    for manifest, count in _PRESERVED_SNAPSHOT_MANIFESTS.items():
        entries = []
        for index in range(count):
            source = (
                f"docs/validation/archive/{manifest.removesuffix('.json')}/"
                f"pre-integration/tests/source_{index}.py.txt"
            )
            payload = f"historical:{manifest}:{index}\n".encode("utf-8")
            target = root / source
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
            digest = sha1(
                b"blob " + str(len(payload)).encode("ascii") + b"\0" + payload
            ).hexdigest()
            entries.append({"path": source, "bytes": len(payload), "git_blob_sha1": digest})
            sources.append(target)
        record = {
            "source_commit": "a" * 40,
            "restore_instruction": "git show <source_commit>:<path> > <path>",
            "status": "preserved_immutable_historical_sources",
            "files": entries,
        }
        (archive / manifest).write_text(json.dumps(record), encoding="utf-8")
    return sources


def test_archival_guard_accepts_independent_valid_snapshots(tmp_path):
    """The validator must accept genuine, unmodified historical source bytes."""
    sources = _make_synthetic_preserved_snapshots(tmp_path)
    assert len(sources) == 14
    _verify_preserved_snapshots(tmp_path)


@pytest.mark.parametrize("mutation", (
    "same_length_byte_change",
    "truncated_file",
    "missing_file",
    "changed_digest",
    "changed_manifest_size",
    "duplicate_manifest_path",
    "unsafe_relative_path",
    "missing_provenance",
))
def test_archival_guard_rejects_corruption(tmp_path, mutation):
    """Each independent mutation must fail; never revise the accepted hash."""
    import json

    sources = _make_synthetic_preserved_snapshots(tmp_path)
    archive = tmp_path / "docs/validation/archive"
    name = next(iter(_PRESERVED_SNAPSHOT_MANIFESTS))
    manifest = archive / name
    record = json.loads(manifest.read_text(encoding="utf-8"))
    if mutation == "same_length_byte_change":
        data = sources[0].read_bytes()
        sources[0].write_bytes(bytes([data[0] ^ 1]) + data[1:])
    elif mutation == "truncated_file":
        sources[0].write_bytes(sources[0].read_bytes()[:-1])
    elif mutation == "missing_file":
        sources[0].unlink()
    elif mutation == "changed_digest":
        record["files"][0]["git_blob_sha1"] = "0" * 40
    elif mutation == "changed_manifest_size":
        record["files"][0]["bytes"] += 1
    elif mutation == "duplicate_manifest_path":
        record["files"][1]["path"] = record["files"][0]["path"]
    elif mutation == "unsafe_relative_path":
        record["files"][0]["path"] = record["files"][0]["path"].replace(
            "/pre-integration/", "/../pre-integration/"
        )
    elif mutation == "missing_provenance":
        record["source_commit"] = ""
    manifest.write_text(json.dumps(record), encoding="utf-8")

    with pytest.raises(AssertionError):
        _verify_preserved_snapshots(tmp_path)


def test_script_reference_inventory_distinguishes_active_paths_from_review_candidates(tmp_path):
    """Imports and workflow CLIs protect live entrypoints from auto-deletion."""
    from scripts.test_suite_inventory import script_reference_inventory

    scripts = tmp_path / "scripts"
    tests = tmp_path / "tests"
    workflows = tmp_path / ".github/workflows"
    scripts.mkdir()
    tests.mkdir()
    workflows.mkdir(parents=True)
    for stem in ("through_import", "through_cli", "through_from", "candidate"):
        (scripts / (stem + ".py")).write_text("def check(): pass\n", encoding="utf-8")
    (tests / "test_references.py").write_text(
        "import scripts.through_import\nfrom scripts import through_from\n",
        encoding="utf-8",
    )
    (workflows / "validation.yml").write_text(
        "run: python scripts/through_cli.py\n", encoding="utf-8",
    )
    inventory = script_reference_inventory(tmp_path)
    assert inventory["references"]["scripts/through_import.py"] == ["tests/test_references.py"]
    assert inventory["references"]["scripts/through_from.py"] == ["tests/test_references.py"]
    assert inventory["references"]["scripts/through_cli.py"] == [".github/workflows/validation.yml"]
    assert inventory["unreferenced_candidates"] == ["scripts/candidate.py"]
    assert "not dead code" in inventory["warning"]


def test_script_references_from_nested_tooling_and_root_yaml_are_not_missed(tmp_path):
    """Do not mark a script obsolete when another live entrypoint uses it."""
    from scripts.test_suite_inventory import script_reference_inventory

    scripts = tmp_path / "scripts"
    nested = tmp_path / "tools" / "audit"
    scripts.mkdir()
    nested.mkdir(parents=True)
    for stem in ("nested_target", "root_yaml_target", "archived_only"):
        (scripts / (stem + ".py")).write_text("def check(): pass\n", encoding="utf-8")
    (nested / "runner.py").write_text(
        "from scripts.nested_target import check\n", encoding="utf-8"
    )
    (tmp_path / "release.yaml").write_text(
        "run: python -m scripts.root_yaml_target\n", encoding="utf-8"
    )
    archive = tmp_path / "docs" / "validation" / "archive"
    archive.mkdir(parents=True)
    (archive / "obsolete.yaml").write_text(
        "run: python -m scripts.archived_only\n", encoding="utf-8"
    )
    result = script_reference_inventory(tmp_path)
    assert result["references"]["scripts/nested_target.py"] == ["tools/audit/runner.py"]
    assert result["references"]["scripts/root_yaml_target.py"] == ["release.yaml"]
    assert result["unreferenced_candidates"] == ["scripts/archived_only.py"]


def test_inventory_includes_yaml_workflows_without_changing_pytest_collection(tmp_path):
    """Both GitHub-supported workflow suffixes belong in the static inventory."""
    (tmp_path / "tests").mkdir()
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "primary.yml").write_text(
        "run: pytest tests/test_primary.py\n", encoding="utf-8"
    )
    (workflows / "secondary.yaml").write_text(
        "run: pytest tests/test_secondary.py\n", encoding="utf-8"
    )
    report = build_inventory(tmp_path)
    assert report["counts"]["workflow_files"] == 2
    assert report["explicit_workflow_test_references"] == {
        ".github/workflows/primary.yml": ["tests/test_primary.py"],
        ".github/workflows/secondary.yaml": ["tests/test_secondary.py"],
    }


def test_inventory_without_github_workflow_directory_remains_valid(tmp_path):
    """Missing optional CI metadata must not crash the read-only inventory."""
    (tmp_path / "tests").mkdir()
    report = build_inventory(tmp_path)
    assert report["counts"]["workflow_files"] == 0
    assert report["explicit_workflow_test_references"] == {}


def test_multiline_and_aliased_python_imports_protect_live_scripts(tmp_path):
    """AST import discovery must prevent false obsolete-path candidates."""
    from scripts.test_suite_inventory import script_reference_inventory

    scripts = tmp_path / "scripts"
    callers = tmp_path / "tools"
    scripts.mkdir()
    callers.mkdir()
    for name in ("grouped", "aliased", "module_import", "candidate"):
        (scripts / (name + ".py")).write_text("def check(): pass\n", encoding="utf-8")
    (callers / "runner.py").write_text(
        "from scripts import (\n"
        "    grouped,\n"
        "    aliased as alias,\n"
        ")\n"
        "import scripts.module_import as mod\n",
        encoding="utf-8",
    )
    inventory = script_reference_inventory(tmp_path)
    for name in ("grouped", "aliased", "module_import"):
        assert inventory["references"]["scripts/" + name + ".py"] == ["tools/runner.py"]
    assert inventory["unreferenced_candidates"] == ["scripts/candidate.py"]
