"""Read-only, offline EFFO repository-wide structural evaluation baseline.

This tool provides an evidence inventory, NOT certification of economic truth,
logical completeness, generalisation, or epistemic warrant. It does not import
remote ontologies, change RDF, materialise deductions, or promote records to facts.

Usage: python -m scripts.evaluation_baseline --root . --output validation-results/effo-evaluation-baseline.json
Optional: --strict raises on RDF parse errors, duplicate ontology IRIs, or
          imports unresolved within the local ontology inventory.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

AXIOM_PREDICATES = {
    "subclass": RDFS.subClassOf,
    "subproperty": RDFS.subPropertyOf,
    "equivalent_class": OWL.equivalentClass,
    "equivalent_property": OWL.equivalentProperty,
    "disjoint": OWL.disjointWith,
    "inverse": OWL.inverseOf,
    "property_chain": OWL.propertyChainAxiom,
    "some_values": OWL.someValuesFrom,
    "all_values": OWL.allValuesFrom,
    "min_cardinality": OWL.minCardinality,
    "max_cardinality": OWL.maxCardinality,
    "qualified_cardinality": OWL.qualifiedCardinality,
    "domain": RDFS.domain,
    "range": RDFS.range,
}
SHACL_PROPERTIES = {
    "node_shapes": (RDF.type, SH.NodeShape),
    "warning_shapes": (SH.severity, SH.Warning),
    "violation_shapes": (SH.severity, SH.Violation),
}


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def _counts(g: Graph) -> dict[str, int]:
    return {name: sum(1 for _ in g.triples((None, predicate, None)))
            for name, predicate in AXIOM_PREDICATES.items()}


def _file_tests(path: Path) -> dict[str, object]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    functions = []
    # Nested functions not counted as independently collected tests.
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            functions.append(node.name)
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            functions.extend(f"{node.name}.{member.name}" for member in node.body
                             if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef))
                             and member.name.startswith("test_"))
    return {"static_test_functions": len(functions), "test_names": functions,
            "sha256": _digest(path)}


def assess(root: Path) -> dict[str, object]:
    root = root.resolve()
    if not (root / "ontology").is_dir():
        raise ValueError("Missing ontology/ directory: expected EFFO repository root")
    inventory, ontology_iris = [], defaultdict(list)
    term_owners, label_owners = defaultdict(set), defaultdict(set)
    failures = []
    totals = Counter()
    for p in sorted((root / "ontology").rglob("*.ttl")):
        rel = _rel(root, p)
        try:
            g = Graph().parse(p, format="turtle")
        except Exception as ex:
            failures.append({"file": rel, "kind": "ontology_parse", "error": str(ex)})
            continue
        ids = sorted(str(i) for i in g.subjects(RDF.type, OWL.Ontology) if isinstance(i, URIRef))
        if len(ids) != 1:
            failures.append({"file": rel, "kind": "ontology_identity", "count": len(ids)})
        for ident in ids:
            ontology_iris[ident].append(rel)
        imports = sorted({str(x) for ident in ids for x in g.objects(URIRef(ident), OWL.imports)})
        kinds = {"classes": OWL.Class, "object_properties": OWL.ObjectProperty,
                 "datatype_properties": OWL.DatatypeProperty}
        terms = {}
        for category, kind in kinds.items():
            values = {x for x in g.subjects(RDF.type, kind) if isinstance(x, URIRef)}
            terms[category] = len(values)
            for x in values:
                term_owners[str(x)].add(rel)
                for lab in g.objects(x, RDFS.label):
                    label_owners[(lab.language or "", " ".join(str(lab).casefold().split()))].add(str(x))
        axioms = _counts(g)
        totals.update(axioms)
        row = {"path": rel, "sha256": _digest(p), "ontology_iris": ids,
               "imports": imports, "triples": len(g), "terms": terms, "axioms": axioms}
        inventory.append(row)
    known = set(ontology_iris)
    unresolved = sorted({(row["path"], imp) for row in inventory
                         for imp in row["imports"] if imp not in known})
    duplicates = {k: sorted(v) for k, v in sorted(ontology_iris.items()) if len(v) > 1}
    repeated = {k: sorted(v) for k, v in sorted(term_owners.items()) if len(v) > 1}
    shared_labels = [{"language": key[0], "label": key[1], "terms": sorted(vals)}
                     for key, vals in sorted(label_owners.items()) if len(vals) > 1]
    shapes = []
    shacl_counts = Counter()
    for p in sorted((root / "constraints").rglob("*.ttl")):
        rel = _rel(root, p)
        try:
            g = Graph().parse(p, format="turtle")
        except Exception as ex:
            failures.append({"file": rel, "kind": "constraint_parse", "error": str(ex)})
            continue
        row = {"path": rel, "sha256": _digest(p), "triples": len(g),
               "node_shapes": sum(1 for _ in g.subjects(RDF.type, SH.NodeShape)),
               "warning_declarations": sum(1 for _ in g.subjects(SH.severity, SH.Warning)),
               "violation_declarations": sum(1 for _ in g.subjects(SH.severity, SH.Violation)),
               "sparql_selects": sum(1 for _ in g.triples((None, SH.select, None))),
               "closed_declarations": sum(1 for _ in g.triples((None, SH.closed, None))),
               "min_count_declarations": sum(1 for _ in g.triples((None, SH.minCount, None))),
               "max_count_declarations": sum(1 for _ in g.triples((None, SH.maxCount, None)))}
        shacl_counts.update({k: v for k, v in row.items() if k not in ("path", "sha256")})
        shapes.append(row)
    py_tests, n_functions = [], 0
    for p in sorted((root / "tests").rglob("test_*.py")):
        try:
            row = _file_tests(p)
            n_functions += row["static_test_functions"]
            py_tests.append({"path": _rel(root, p), **row})
        except (SyntaxError, UnicodeDecodeError) as ex:
            failures.append({"file": _rel(root, p), "kind": "test_parse", "error": str(ex)})
    artefacts = sorted(_rel(root, p) for p in (root / "tests" / "fixtures").rglob("*") if p.is_file()) if (root / "tests" / "fixtures").exists() else []
    mappings = sorted(_rel(root, p) for p in (root / "mappings").rglob("*.ttl")) if (root / "mappings").exists() else []
    workflows = sorted(_rel(root, p) for p in (root / ".github" / "workflows").rglob("*.yml")) if (root / ".github" / "workflows").exists() else []
    return {
        "schema_version": 1, "kind": "static_repository_inventory_not_research_validation",
        "scope": "Offline structural and syntactic inventory; no inference engine or external datasets executed",
        "summary": {"ontology_files_parsed": len(inventory), "constraint_files_parsed": len(shapes),
                    "test_files_parsed": len(py_tests), "static_test_functions": n_functions,
                    "fixture_files": len(artefacts), "mapping_files": len(mappings),
                    "workflow_files": len(workflows),
                    "ontology_classes_declared": sum(x["terms"]["classes"] for x in inventory),
                    "ontology_object_properties_declared": sum(x["terms"]["object_properties"] for x in inventory),
                    "ontology_datatype_properties_declared": sum(x["terms"]["datatype_properties"] for x in inventory),
                    "ontology_axiom_counts": dict(sorted(totals.items())),
                    "constraint_counts": dict(sorted(shacl_counts.items())),
                    "unresolved_imports": len(unresolved), "duplicate_ontology_iris": len(duplicates),
                    "repeated_term_declarations": len(repeated), "ambiguous_labels": len(shared_labels),
                    "parse_or_identity_issues": len(failures)},
        "findings": {"unresolved_imports": [{"file": f, "import_iri": iri} for f, iri in unresolved],
                     "duplicate_ontology_iris": duplicates, "repeated_term_declarations": repeated,
                     "shared_labels": shared_labels, "parse_or_identity_issues": failures},
        "ontology": inventory, "constraints": shapes, "test_inventory": py_tests,
        "fixture_paths": artefacts, "mapping_paths": mappings, "workflow_paths": workflows,
        "interpretation": {
            "duplicate_labels": "Review prompts; may represent intentional synonyms or distinct senses",
            "subclass_counts": "Not a measure of non-trivial reasoning quality",
            "unresolved_imports": "Must be reviewed against the local intended closure; not automatically an invalid ontology",
            "test_functions": "Static counts do not measure parametrised cases, execution or independence",
            "benchmark_status": "unassessed: independently selected held-out research and FIBO tasks have not been run",
            "epistemic_status": "unassessed: correct inference does not certify empirical justification or knowledge"}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--strict", action="store_true", help="Return non-zero on invalid inventory and unresolved imports")
    args = parser.parse_args()
    result = assess(args.root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    summary = result["summary"]
    print(json.dumps(summary, indent=2, sort_keys=True))
    if args.strict and (summary["unresolved_imports"] or summary["duplicate_ontology_iris"] or summary["parse_or_identity_issues"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
