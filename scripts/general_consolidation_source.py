"""Resolve the exact pre-consolidation EFFO release from Git history."""
import argparse
from functools import cache
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import tarfile


ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "registry/general-consolidation/release.json"


@cache
def source_commit():
    return json.loads(RELEASE.read_text(encoding="utf-8"))["legacy_commit"]


def git_source(*args):
    repository = Path(os.environ.get("EFFO_HISTORY_REPO", ROOT)).resolve()
    try:
        return subprocess.run(
            ["git", "-C", str(repository), *args],
            check=True, capture_output=True,
        ).stdout
    except subprocess.CalledProcessError as error:
        raise ValueError(
            f"Unable to read pinned EFFO history in {repository} using git {args[0]}. "
            "Set EFFO_HISTORY_REPO to a checkout containing the required commit."
        ) from error


def materialise(destination):
    # Use the historical tree, including its original tests and archived contracts.
    destination.mkdir(parents=True, exist_ok=True)
    if any(destination.iterdir()):
        raise ValueError(f"Legacy output directory must be empty: {destination}")
    with tarfile.open(fileobj=BytesIO(git_source("archive", "--format=tar", source_commit())), mode="r:") as archive:
        archive.extractall(destination, filter="data")
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        print(materialise(args.destination))
    except (OSError, ValueError) as error:
        parser.error(str(error))
