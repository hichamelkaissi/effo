"""Verify the Phase 3.8d historical OWL profile and its term registry.

The shared validator enforces historical source hashes, exact OWL identities,
dependency closure, documentation, term non-reuse, and registry agreement.
"""
import json
from pathlib import Path

from scripts.profile_lock_validation import check_extension_profile

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "registry/domains/game-theory/equilibrium-refinements.json"


def check():
    modules = check_extension_profile(
        ROOT,
        "docs/validation/signalling-screening-profile-lock.json",
        "docs/validation/equilibrium-refinements-profile-lock.json",
        REGISTRY,
        previous_name="signalling-screening",
        domain_name="equilibrium-refinements",
        print_name="equilibrium-refinements",
    )
    # Preserve the established (module_count, newly_minted_term_count) API.
    term_count = json.loads((ROOT / REGISTRY).read_text(encoding="utf-8"))["term_count"]
    print(f"PASS Phase 3.8d: {modules} modules, {term_count} new terms")
    return modules, term_count


if __name__ == "__main__":
    check()
