"""Check byte-pinned production profile and registry without altering ontology semantics."""
from pathlib import Path

from scripts.profile_lock_validation import check_extension_profile

ROOT = Path(__file__).resolve().parents[1]


def check():
    return check_extension_profile(
        ROOT,
        "docs/validation/consumer-theory-profile-lock.json",
        "docs/validation/production-theory-profile-lock.json",
        "registry/domains/microeconomics/microeconomics-production.json",
        previous_name="consumer",
        domain_name="Production",
        print_name="Production",
    )


if __name__ == "__main__":
    check()
