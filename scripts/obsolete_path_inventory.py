"""Find obsolete committed pytest reports without removing historical evidence.

This is a reference inventory, not a test of ontology correctness or proof
that all downstream consumers are known. A candidate with zero repository
references can be retired only by an explicit separately reviewed commit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

READABLE = frozenset({".py", ".json", ".md", ".yml", ".yaml", ".ttl", ".txt",
                      ".xml", ".java", ".toml", ".csv", ".tsv"})
CANDIDATE_GLOBS = ("pytest-alpha*.xml", "pytest-alpha*.txt",
                   "alpha*-local-environment.txt")


def inventory(root: Path) -> dict:
    root = root.resolve()
    base = root / "docs/validation"
    candidates = {
        p.resolve() for pattern in CANDIDATE_GLOBS for p in base.glob(pattern)
        if p.is_file()
    }
    source_files = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in READABLE:
            continue
        rel = path.relative_to(root)
        if any(name in rel.parts for name in (".git", ".pytest_cache", "__pycache__",
                                              "node_modules", "validation-results",
                                              ".mypy_cache")):
            continue
        if path.resolve() in candidates:
            continue
        # Historical archive provenance does not create a dependency of active
        # scripts/workflows; it is accounted for separately by Git history.
        if rel.parts[:3] == ("docs", "validation", "archive"):
            continue
        source_files.append(path)
    contents = []
    for p in source_files:
        try:
            contents.append((p.relative_to(root).as_posix(), p.read_text(encoding="utf-8")))
        except (UnicodeError, OSError):
            continue
    results = []
    for path in sorted(candidates):
        rel = path.relative_to(root).as_posix()
        name = path.name
        references = sorted(f for f, text in contents if rel in text or name in text)
        results.append({
            "path": rel, "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "active_source_references": references,
            "retirement_candidate": not references,
        })
    return {
        "status": "inventory_only_no_deletions",
        "candidates": results,
        "counts": {
            "candidate_reports": len(results),
            "unreferenced_reports": sum(x["retirement_candidate"] for x in results),
            "active_source_documents_scanned": len(contents),
        },
        "warning": "A zero-reference result excludes external users and archived audit chains; do not silently delete locked evidence or scientific benchmarking inputs.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    text = json.dumps(inventory(args.root), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
