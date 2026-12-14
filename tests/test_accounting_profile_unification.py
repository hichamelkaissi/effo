"""Accounting phase 2–9 source/hash and competency locks, without legacy wrappers.

The original eight independent checkers were compared to the new common
implementation before retirement. Historical lock metadata and source bytes
remain immutable; these cases continue to verify every release boundary.
"""
from pathlib import Path

import pytest

from scripts.check_accounting_profiles import check_phase, EXPECTED_TERMS

ROOT = Path(__file__).resolve().parents[1]
OUTCOMES = (
    (2, (42, 16)), (3, (44, 14)), (4, (46, 13)), (5, (48, 8)),
    (6, (50, 22)), (7, (52, 41)), (8, (54, 35)), (9, (55, 0, 22)),
)


@pytest.mark.parametrize("phase,expected", OUTCOMES, ids=[f"accounting-{n}" for n, _ in OUTCOMES])
def test_historical_accounting_ontology_lock_and_competency_mapping(phase, expected):
    assert check_phase(phase) == expected


@pytest.mark.parametrize("bad", (1, 10, 0, -3, True, "9", None))
def test_reject_unrecognised_phase(bad):
    with pytest.raises(ValueError):
        check_phase(bad)


def test_history_kept_but_obsolete_python_entry_points_retired():
    assert len(EXPECTED_TERMS) == 8
    for phase in EXPECTED_TERMS:
        assert not (ROOT / "scripts" / f"check_accounting_phase{phase}_profile.py").exists()


def test_no_live_python_or_workflow_references_obsolete_checkers():
    roots = (ROOT / "scripts", ROOT / "tests", ROOT / ".github" / "workflows", ROOT / "tools")
    sources = (p for folder in roots for p in folder.rglob("*")
               if p.is_file() and p.suffix.lower() in (".py", ".yml", ".yaml", ".java"))
    obsolete_references = []
    for source in sources:
        if "archive" in source.parts or "__pycache__" in source.parts:
            continue
        content = source.read_text(encoding="utf-8")
        for phase in EXPECTED_TERMS:
            if f"check_accounting_phase{phase}_profile" in content:
                obsolete_references.append(source.relative_to(ROOT).as_posix())
    assert not obsolete_references, sorted(set(obsolete_references))
