"""Exact, versioned migration of approved release assets; no broad hash exemption."""
import hashlib
import json
from pathlib import Path
from rdflib import Graph

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "registry/governance/ontology-consolidation-v1.json"

def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def historical_bytes(root, relative):
    """Resolve a historical lock only from the exact migrated live bytes.
    Unchanged or independently staged files are still checked by the caller.
    """
    root = Path(root).resolve()
    relative = Path(relative).as_posix()
    live = (root / relative).read_bytes()
    archive_root = root if (root / REGISTRY).is_file() else ROOT
    manifest = archive_root / REGISTRY
    if not manifest.is_file():
        return live
    entries = json.loads(manifest.read_text(encoding="utf-8"))["entries"]
    matches = [entry for entry in entries if entry["path"] == relative]
    if not matches:
        return live
    if len(matches) != 1:
        raise ValueError("Ambiguous approved migration: " + relative)
    row = matches[0]
    if git_blob(live) != row["new_git_blob"]:
        return live
    historical = (archive_root / row["historical"]).read_bytes()
    if git_blob(historical) != row["old_git_blob"]:
        raise ValueError("Corrupt historical migration archive: " + relative)
    return historical

def historical_graph(root, relative):
    return Graph().parse(data=historical_bytes(root, relative).decode("utf-8"),
                         publicID=(Path(root) / relative).resolve().as_uri(),
                         format="turtle")

def verify_migration(root=ROOT):
    root = Path(root)
    entries = json.loads((root / REGISTRY).read_text(encoding="utf-8"))["entries"]
    if len({row["path"] for row in entries}) != len(entries):
        raise ValueError("Duplicate migration entries")
    for row in entries:
        for path, key in ((row["path"], "new_git_blob"), (row["historical"], "old_git_blob")):
            if git_blob((root / path).read_bytes()) != row[key]:
                raise ValueError("Unapproved migration bytes: " + path)
    return entries
