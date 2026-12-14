"""Check byte-pinned uncertainty profile and registry without altering ontology semantics."""
from pathlib import Path

from scripts.profile_lock_validation import check_extension_profile

ROOT = Path(__file__).resolve().parents[1]


def check():
    return check_extension_profile(
        ROOT,
        "docs/validation/production-theory-profile-lock.json",
        "docs/validation/uncertainty-theory-profile-lock.json",
        "registry/domains/microeconomics/microeconomics-uncertainty.json",
        previous_name="production",
        domain_name="Uncertainty",
        print_name="Uncertainty",
    )


if __name__ == "__main__":
    check()
