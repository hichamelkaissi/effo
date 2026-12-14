"""Check byte-pinned general equilibrium profile and registry without altering ontology semantics."""
from pathlib import Path

from scripts.profile_lock_validation import check_extension_profile

ROOT = Path(__file__).resolve().parents[1]


def check():
    return check_extension_profile(
        ROOT,
        "docs/validation/uncertainty-theory-profile-lock.json",
        "docs/validation/general-equilibrium-profile-lock.json",
        "registry/domains/microeconomics/microeconomics-general-equilibrium.json",
        previous_name="uncertainty",
        domain_name="General equilibrium",
        print_name="General-equilibrium",
    )


if __name__ == "__main__":
    check()
