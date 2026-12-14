"""Unreferenced old pytest artefacts are only candidates, not auto-deletions."""
from pathlib import Path
from scripts.obsolete_path_inventory import inventory


def test_report_reference_is_discovered_from_live_code(tmp_path):
    root = Path(tmp_path)
    base = root / "docs/validation"
    base.mkdir(parents=True)
    (base / "pytest-alpha97-fixture.xml").write_text("<testsuite />", encoding="utf-8")
    code = root / "scripts/run.py"
    code.parent.mkdir()
    code.write_text("REPORT = 'docs/validation/pytest-alpha97-fixture.xml'\n", encoding="utf-8")
    data = inventory(root)
    assert data["counts"]["candidate_reports"] == 1
    assert data["candidates"][0]["active_source_references"] == ["scripts/run.py"]
    assert data["candidates"][0]["retirement_candidate"] is False


def test_report_without_reference_is_a_candidate_only(tmp_path):
    base = tmp_path / "docs/validation"
    base.mkdir(parents=True)
    (base / "pytest-alpha98-fixture.xml").write_text("<testsuite />", encoding="utf-8")
    result = inventory(tmp_path)
    assert result["status"] == "inventory_only_no_deletions"
    assert result["counts"]["unreferenced_reports"] == 1
    assert result["candidates"][0]["retirement_candidate"] is True
