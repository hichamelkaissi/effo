"""Check Ramsey Phase 4.3b byte-locked closure, source history and term registry."""
from pathlib import Path

from scripts.profile_lock_validation import check_macroeconomic_extension

ROOT = Path(__file__).resolve().parents[1]


def check():
    modules, terms = check_macroeconomic_extension(
        ROOT, "solow-swan-growth", "ramsey-cass-koopmans-growth", 36
    )
    print(f"PASS Ramsey Phase 4.3b: {modules} modules, {terms} terms, prior 35 frozen")
    return modules, terms


if __name__ == "__main__":
    check()
