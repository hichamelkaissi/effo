"""Check byte-pinned welfare-social-choice profile and registry without altering ontology semantics."""
from pathlib import Path

from scripts.profile_lock_validation import check_extension_profile

ROOT = Path(__file__).resolve().parents[1]


def check():
    return check_extension_profile(
        ROOT,
        "docs/validation/general-equilibrium-profile-lock.json",
        "docs/validation/welfare-social-choice-profile-lock.json",
        "registry/domains/microeconomics/microeconomics-welfare-social-choice.json",
        previous_name="general equilibrium",
        domain_name="Welfare-social-choice",
        print_name="Welfare-social-choice",
    )


if __name__ == "__main__":
    check()
