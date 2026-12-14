"""Lightweight tests of the static, non-destructive functional test inventory."""
from pathlib import Path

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
        "tests/test_risk_management_r[1-7].py",
        "tests/test_market_microstructure_mm[1-7].py",
        "tests/test_machine_learning_ml[1-8].py",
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
