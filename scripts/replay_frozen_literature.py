"""Replay the archived literature checks using their pinned EFFO Git edition."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tarfile import open as open_archive
from tempfile import TemporaryDirectory

from scripts.general_consolidation_source import git_source

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "replication/frozen/literature-cases.tar.gz"
ARCHIVE_SHA256 = "7056133de26cdd69136de598d5ade9f3bc114ba98cbbeefa51c3fc85aee49f6a"
PAPER_COMMIT = "11f655e626c73945c25abb05e7f0d135ce195c77"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    options = parser.parse_args()
    if sha256(ARCHIVE.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        parser.exit(1, "Frozen literature archive checksum mismatch\n")
    print("Verified the locked literature inputs and executable checks.", flush=True)
    if options.verify_only:
        return
    with TemporaryDirectory(prefix="effo-literature-") as tmp:
        root = Path(tmp)
        inputs, source = root / "inputs", root / "source"
        with open_archive(ARCHIVE, "r:gz") as archive:
            archive.extractall(inputs, filter="data")
        try:
            source_bytes = git_source("archive", "--format=tar", PAPER_COMMIT)
        except ValueError as error:
            parser.exit(1, f"Cannot resolve the paper engine commit {PAPER_COMMIT}. {error}\n")
        with open_archive(fileobj=BytesIO(source_bytes), mode="r:") as archive:
            archive.extractall(source, filter="data")
        cases = (
            ("check_shapes.py",), ("paper_check.py", source), ("run_owl.py", source),
            ("risk_shapes.py",), ("risk_check.py", source), ("run_owl.py", source, "risk_case.ttl"),
        )
        for script, *arguments in cases:
            print(f"Running {script}", flush=True)
            subprocess.run([sys.executable, "-IB", str(inputs / script), *map(str, arguments)],
                           cwd=inputs, check=True)


if __name__ == "__main__":
    main()
