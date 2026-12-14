"""Verify Phase 4.2 byte-pinned ontology import closure and exact term registry."""
import json
from pathlib import Path

from scripts.profile_lock_validation import check_extension_profile

ROOT = Path(__file__).resolve().parents[1]
CURRENT_LOCK = "docs/validation/macroeconomic-models-profile-lock.json"
REGISTRY = "registry/domains/macroeconomics/macroeconomic-models.json"


def check():
    current = json.loads((ROOT / CURRENT_LOCK).read_text(encoding="utf-8"))
    if len(current["modules"]) != 32:
        raise ValueError("Expected 32 registered modules for macroeconomic-models")
    modules = check_extension_profile(
        ROOT,
        "docs/validation/macroeconomics-national-accounts-profile-lock.json",
        CURRENT_LOCK,
        REGISTRY,
        previous_name="macroeconomics-national-accounts",
        domain_name="macroeconomic-models",
        print_name="macroeconomic-models",
    )
    # The earlier Phase 4.1/4.2 locks have no separate term_count field.
    term_count = json.loads((ROOT / REGISTRY).read_text(encoding="utf-8"))["term_count"]
    print(f"PASS Phase 4.2: {modules}  modules; {term_count} new terms")
    return modules, term_count


if __name__ == "__main__":
    check()
