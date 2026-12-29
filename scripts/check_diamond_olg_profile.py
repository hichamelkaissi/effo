"""Verify additive model-evolution and Diamond OLG historical OWL profiles."""
from pathlib import Path

from scripts.profile_lock_validation import check_macroeconomic_extension

ROOT = Path(__file__).resolve().parents[1]
NEW = [
    ("macroeconomic-model-evolution", "ramsey-cass-koopmans-growth", 37),
    ("diamond-overlapping-generations-growth", "macroeconomic-model-evolution", 38),
]


def check(name="diamond-overlapping-generations-growth"):
    """Keep the original selectable two-stage macro profile API."""
    options = {current: (previous, count) for current, previous, count in NEW}
    assert name in options
    previous, expected = options[name]
    return check_macroeconomic_extension(ROOT, previous, name, expected)


if __name__ == "__main__":
    print(check())
