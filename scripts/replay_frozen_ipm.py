"""Run the original checksum-pinned IPM executable in its own source tree."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tarfile import open as open_archive
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "replication/frozen/ipm-1.2.0.tar.gz"
ARCHIVE_SHA256 = "d2d1cd39cb7ed542baaa99818929760973a4db8a2168ebb1c92161051164ca40"
REPLAY = Path("replication/standalone-paper/ipm_replay.py")
REPLAY_SHA256 = "89d81c6180190d5103a5771ab304e52c5a6b0c53c869c024084c559dc22a68d3"


def run(*args):
    if sha256(ARCHIVE.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Frozen IPM archive checksum mismatch")
    with TemporaryDirectory(prefix="effo-ipm-") as temp:
        tree = Path(temp)
        with open_archive(ARCHIVE, "r:gz") as archive:
            archive.extractall(tree, filter="data")
        if sha256((tree / REPLAY).read_bytes()).hexdigest() != REPLAY_SHA256:
            raise ValueError("Frozen IPM executable checksum mismatch")
        return subprocess.run(
            [sys.executable, "-IB", str(tree / REPLAY), *args], cwd=tree,
            check=True, capture_output=True, text=True,
        ).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    flags = ["--verify-only"] if args.verify_only else []
    if args.output:
        flags += ["--output", str(args.output.resolve())]
    try:
        print(run(*flags), end="")
    except subprocess.CalledProcessError as error:
        parser.exit(error.returncode, error.stderr)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
