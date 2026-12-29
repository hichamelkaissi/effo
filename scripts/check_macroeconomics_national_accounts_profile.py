"""Verify Phase 4.1 byte-pinned ontology import closure and exact term registry."""
import json
from pathlib import Path

from scripts.profile_lock_validation import check_extension_profile

ROOT = Path(__file__).resolve().parents[1]
CURRENT_LOCK = "docs/validation/macroeconomics-national-accounts-profile-lock.json"
REGISTRY = "registry/domains/macroeconomics/national-accounts-foundations.json"


def check():
    current = json.loads((ROOT / CURRENT_LOCK).read_text(encoding="utf-8"))
    if len(current["modules"]) != 31:
        raise ValueError("Expected 31 registered modules for macroeconomics-national-accounts")
    modules = check_extension_profile(
        ROOT,
        "docs/validation/cross-domain-integration-profile-lock.json",
        CURRENT_LOCK,
        REGISTRY,
        previous_name="cross-domain-integration",
        domain_name="macroeconomics-national-accounts",
        print_name="macroeconomics-national-accounts",
    )
    # The earlier Phase 4.1/4.2 locks have no separate term_count field.
    term_count = json.loads((ROOT / REGISTRY).read_text(encoding="utf-8"))["term_count"]
    print(f"PASS Phase 4.1: {modules} version-locked modules; {term_count} new terms")
    return modules, term_count


if __name__ == "__main__":
    check()
