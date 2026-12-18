"""Exact, versioned migration of approved release assets; no broad hash exemption."""
import hashlib
import json
from pathlib import Path

REGISTRY = "registry/governance/ontology-consolidation-v1.json"

def historical_bytes(root: Path, relative: str) -> bytes:
    """Return the prior byte-pinned release only for explicitly migrated assets.

    The live asset must match its separately pinned post-migration Git blob.
    Any other change fails closed. Non-migrated files retain the original check.
    """
    manifest = root / REGISTRY
    live = (root / relative).read_bytes()
    if not manifest.is_file():
        return live
    entries = json.loads(manifest.read_text(encoding="utf-8"))["entries"]
    matches = [entry for entry in entries if entry["path"] == relative]
    if not matches:
        return live
    if len(matches) != 1:
        raise ValueError("Ambiguous approved migration: " + relative)
    row = matches[0]
    def blob(raw):
        return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    historical = (root / row["historical"]).read_bytes()
    if blob(historical) != row["old_git_blob"] or blob(live) != row["new_git_blob"]:
        raise ValueError("Unapproved migration bytes: " + relative)
    return historical
