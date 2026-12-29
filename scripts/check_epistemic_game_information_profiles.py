"""Validate both additive Phase 3.8 profiles against frozen historical locks."""
from pathlib import Path
import json

from scripts.profile_lock_validation import check_extension_profile

ROOT = Path(__file__).resolve().parents[1]
STEPS = (
    ("game-theory-profile-lock.json", "epistemic-game-theory-profile-lock.json", "registry/domains/game-theory/epistemic-game-theory.json"),
    ("epistemic-game-theory-profile-lock.json", "game-information-structures-profile-lock.json", "registry/domains/game-theory/game-information-structures.json"),
)


def check():
    result = []
    for previous_name, current_name, registry_name in STEPS:
        module_count = check_extension_profile(
            ROOT,
            "docs/validation/" + previous_name,
            "docs/validation/" + current_name,
            registry_name,
            previous_name=previous_name.removesuffix("-profile-lock.json"),
            domain_name=current_name.removesuffix("-profile-lock.json"),
            print_name=current_name.removesuffix("-profile-lock.json"),
        )
        # Preserve the existing two-tuple API without repeating RDF parsing.
        registry = json.loads((ROOT / registry_name).read_text(encoding="utf-8"))
        result.append((module_count, registry["term_count"]))
    print("PASS phase 3.8 profiles", result)
    return result


if __name__ == "__main__":
    check()
