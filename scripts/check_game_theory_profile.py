"""Verify the byte-pinned Phase 3.7 game-theory ontology profile.

OWL identity, import closure, historical hashes and the term registry share
the same strict additive validator as later specialist profiles.
"""
from pathlib import Path

from scripts.profile_lock_validation import check_extension_profile

ROOT = Path(__file__).resolve().parents[1]


def check():
    return check_extension_profile(
        ROOT,
        "docs/validation/welfare-social-choice-profile-lock.json",
        "docs/validation/game-theory-profile-lock.json",
        "registry/domains/game-theory/game-theory.json",
        previous_name="welfare-social-choice",
        domain_name="game-theory",
        print_name="Game theory",
    )


if __name__ == "__main__":
    check()
