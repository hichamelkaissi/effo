"""Read-only pytest and GitHub Actions inventory for test consolidation.

This tool produces *candidates for inspection*, never deletion or certification.
Names and duplicate ASTs are heuristics, not proof of identical semantics.
"""
from __future__ import annotations

import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import re


GROUP_MARKERS = {
    "ontology_foundations": "effo_ontology",
    "domain_competencies": "effo_domains",
    "symbolic_reasoning": "effo_reasoning",
    "epistemic_reasoning": "effo_epistemology",
    "interoperability_integration": "effo_integration",
    "validation_infrastructure": "effo_validation",
    "cross_cutting_or_unclassified": "effo_crosscutting",
}

TEST_REFERENCE = re.compile(r"tests/(?:domains/[A-Za-z0-9_-]+/)?test_[A-Za-z0-9_.*?\[\]-]+\.py")


def group_for(path: Path) -> str:
    name = path.name
    if "domains" in path.parts:
        return "domain_competencies"
    if name in ("test_ontology_schema_contracts.py", "test_bounded_rdfs_shared.py"):
        return "ontology_foundations"
    if any(s in name for s in ("ci_", "parallel_runner", "validation", "unified_evidence", "rdf_graph_cache")):
        return "validation_infrastructure"
    if name.startswith(("test_g1_", "test_g2_", "test_g3_", "test_g4_", "test_g5_", "test_g6_", "test_g7_", "test_g8_", "test_g9_", "test_g10_")):
        return "symbolic_reasoning"
    if name.startswith(("test_rr", "test_epistemic", "test_guardian")):
        return "epistemic_reasoning"
    if name.startswith(("test_ief", "test_domain", "test_monetary", "test_public", "test_asset", "test_banking", "test_derivatives", "test_financial", "test_risk", "test_market", "test_machine", "test_fixed", "test_corporate", "test_accounting", "test_econometrics", "test_labour", "test_statistical")):
        return "domain_competencies"
    if any(s in name for s in ("interop", "cross_domain", "kg_", "integration", "revision")):
        return "interoperability_integration"
    if name.startswith(("test_core_", "test_foundation", "test_ontology", "test_semantics", "test_context", "test_causality", "test_temporal", "test_provenance")):
        return "ontology_foundations"
    return "cross_cutting_or_unclassified"


def _case_fingerprint(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    duplicate = copy.deepcopy(node)
    duplicate.name = "test_normalised"
    payload = ast.dump(duplicate, annotate_fields=True, include_attributes=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()



def script_reference_inventory(root: Path) -> dict:
    """Conservative static view of live script references, never deletion proof.

    Source scanning catches imports and explicit -m/file invocations, but cannot
    see external CLIs, generated strings, dynamic loading or user workflows.
    """
    script_paths = sorted((root / "scripts").glob("*.py"))
    # A live script can be called from nested tooling or repository-level
    # configuration, not just tests and GitHub Actions. Exclude only generated
    # or version-control trees; never treat this scan as proof of dead code.
    excluded = {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist"}
    sources = sorted(
        path for path in root.rglob("*")
        if path.is_file()
        and path.suffix in {".py", ".yml", ".yaml"}
        and not any(part in excluded for part in path.relative_to(root).parts)
        and "docs/validation/archive/" not in path.relative_to(root).as_posix()
    )
    refs = {}
    for path in sources:
        relative = path.relative_to(root).as_posix()
        refs[relative] = path.read_text(encoding="utf-8")
    # Parse Python imports as syntax as well as text: multiline
    # "from scripts import (...)" is valid but the line-based regex misses it.
    # Retain literal scanning for workflow commands and dynamic references.
    imported_modules = {}
    for source, content in refs.items():
        modules = set()
        if source.endswith(".py"):
            try:
                tree = ast.parse(content, filename=source)
            except SyntaxError:
                tree = None  # Keep conservative literal scanning.
            if tree is not None:
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        modules.update(alias.name.split(".")[1] for alias in node.names
                                       if alias.name.startswith("scripts.")
                                       and len(alias.name.split(".")) > 1)
                    elif isinstance(node, ast.ImportFrom):
                        if node.level == 0 and node.module == "scripts":
                            modules.update(alias.name for alias in node.names)
                        elif node.level == 0 and node.module and node.module.startswith("scripts."):
                            modules.add(node.module.split(".")[1])
        imported_modules[source] = modules

    usage = {}
    for path in script_paths:
        name = path.stem
        file_form = re.compile(r"(?<![A-Za-z0-9_])scripts/" + re.escape(name) + r"\.py(?![A-Za-z0-9_])")
        module_form = re.compile(r"(?<![A-Za-z0-9_])scripts\." + re.escape(name) + r"(?![A-Za-z0-9_])")
        from_form = re.compile(r"\bfrom\s+scripts\s+import\s+(?:[^\n#]*\b)" + re.escape(name) + r"\b")
        matches = [
            source for source, content in refs.items()
            if source != path.relative_to(root).as_posix()
            and (name in imported_modules[source]
                 or file_form.search(content) or module_form.search(content) or from_form.search(content))
        ]
        usage[path.relative_to(root).as_posix()] = matches
    return {
        "references": usage,
        "unreferenced_candidates": sorted(p for p, sources in usage.items() if not sources),
        "warning": "Candidate means no literal local reference found, not dead code. Preserve external CLIs, dynamic imports, registries and semantic entry points.",
    }


def build_inventory(root: Path) -> dict:
    root = root.resolve()
    test_paths = sorted((root / "tests").rglob("test_*.py"))
    groups: dict[str, list[str]] = {}
    duplicate_bodies: dict[str, list[str]] = {}
    records = []
    for path in test_paths:
        relative = path.relative_to(root).as_posix()
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=relative)
        tests = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")]
        group = group_for(path)
        groups.setdefault(group, []).append(relative)
        for node in tests:
            duplicate_bodies.setdefault(_case_fingerprint(node), []).append(f"{relative}::{node.name}")
        records.append({"path": relative, "group": group, "test_functions": len(tests), "sha256": hashlib.sha256(source.encode("utf-8")).hexdigest()})
    workflow_references = {}
    workflow_dir = root / ".github" / "workflows"
    workflow_paths = sorted((*workflow_dir.glob("*.yml"), *workflow_dir.glob("*.yaml")))
    for path in workflow_paths:
        relative = path.relative_to(root).as_posix()
        references = sorted(set(TEST_REFERENCE.findall(path.read_text(encoding="utf-8"))))
        workflow_references[relative] = references
    return {
        "schema_version": 1,
        "scope": "static_inventory_not_test_execution",
        "counts": {
            "test_files": len(test_paths),
            "test_function_definitions": sum(r["test_functions"] for r in records),
            "workflow_files": len(workflow_references),
            "duplicate_body_candidate_groups": sum(len(v) > 1 for v in duplicate_bodies.values()),
        },
        "functional_groups": {k: sorted(v) for k, v in sorted(groups.items())},
        "files": records,
        "duplicate_body_candidates": sorted((sorted(v) for v in duplicate_bodies.values() if len(v) > 1), key=lambda v: (-len(v), v)),
        "explicit_workflow_test_references": workflow_references,
        "root_level_dormant_yaml": sorted(p.name for p in root.glob("*.yml")),
        "script_reference_inventory": script_reference_inventory(root),
        "warning": "Never delete a test solely because its AST, name or workflow references appear duplicated. Existing pytest discovery and semantic contracts remain authoritative.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.dumps(build_inventory(args.root), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
