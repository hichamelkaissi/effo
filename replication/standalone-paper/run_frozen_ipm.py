"""Run the historical IPM evaluation against its immutable Git snapshot."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def run(output=None):
    baseline = json.loads((HERE / "ipm_replay_baseline.json").read_text())
    revision = baseline["archive_git_snapshot"]
    with tempfile.TemporaryDirectory(prefix="effo-frozen-") as tmp:
        root = Path(tmp)
        # Read exact locked blobs; the original replay independently verifies every hash.
        for name in baseline["files"]:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(subprocess.check_output(
                ["git", "show", revision + ":" + name], cwd=ROOT))
        replay_dir = root / "replication/standalone-paper"
        replay_dir.mkdir(parents=True, exist_ok=True)
        for source in HERE.glob("ipm_replay*"):
            if source.is_file():
                (replay_dir / source.name).write_bytes(source.read_bytes())
        # Pin the original replay executable from the pre-repair main commit.
        (replay_dir / "ipm_replay.py").write_bytes(subprocess.check_output(
            ["git", "show", "6865f5fc6f48a8ca69cc5e7aa559615d9920198d:replication/standalone-paper/ipm_replay.py"], cwd=ROOT))
        cmd = [sys.executable, str(replay_dir / "ipm_replay.py")]
        if output is not None:
            cmd += ["--output", str(Path(output).resolve())]
        subprocess.run(cmd, cwd=root, check=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    run(parser.parse_args().output)
