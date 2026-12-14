"""Check Solow Phase 4.3a byte-locked closure, source history and term registry."""
from pathlib import Path

from scripts.profile_lock_validation import check_macroeconomic_extension

ROOT = Path(__file__).resolve().parents[1]


def check():
    modules, terms = check_macroeconomic_extension(
        ROOT, "epistemic-guardian", "solow-swan-growth", 35
    )
    print(f"PASS Solow Phase 4.3a: {modules} modules, {terms} terms, prior 34 frozen")
    return modules, terms


if __name__ == "__main__":
    check()
