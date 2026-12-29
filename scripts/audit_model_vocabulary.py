"""Repository-wide, read-only EFFO vocabulary inventory and alignment audit.

This script checks a deliberately small opt-in RDFS bridge, not all possible
semantic correspondences. The bridge is outside the version-locked OWL graph.
Use: python -m scripts.audit_model_vocabulary --check --json
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from scripts.ontology_consolidation_v1 import canonical_iri

from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
SH = Namespace("http://www.w3.org/ns/shacl#")
ALLOWED_RELATIONS = {
    "rdfs:subClassOf": RDFS.subClassOf,
    "rdfs:subPropertyOf": RDFS.subPropertyOf,
}
TYPES = {"class": OWL.Class, "object": OWL.ObjectProperty, "datatype": OWL.DatatypeProperty}


def load_ontology(root: Path = ROOT):
    """Read the actual repository's existing OWL files, without imports/network."""
    graph, owners = Graph(), {}
    files = sorted((root / "ontology").rglob("*.ttl"))
    for path in files:
        part = Graph().parse(path, format="turtle")
        graph += part
        for term in part.subjects(RDF.type, None):
            if str(term).startswith(str(E)):
                owners.setdefault(str(term), set()).add(path.relative_to(root).as_posix())
    return graph, owners, files


def sub_class_of(graph: Graph, source: URIRef, target: URIRef) -> bool:
    """Return whether source equals or is an RDFS subclass of target."""
    todo, visited = [source], set()
    while todo:
        node = todo.pop()
        if node == target:
            return True
        if node in visited:
            continue
        visited.add(node)
        todo.extend(graph.objects(node, RDFS.subClassOf))
    return False


def inventory_records(ontology: Graph, owners: dict):
    """Export every OWL class/property with its existing module and semantics."""
    records = []
    for kind, owl_type in TYPES.items():
        for term in set(ontology.subjects(RDF.type, owl_type)):
            if not str(term).startswith(str(E)):
                continue
            record = {
                "iri": str(term),
                "kind": kind,
                "modules": sorted(owners.get(str(term), [])),
                "parents": sorted(str(x) for x in ontology.objects(term, RDFS.subClassOf)),
                "domains": sorted(str(x) for x in ontology.objects(term, RDFS.domain)),
                "ranges": sorted(str(x) for x in ontology.objects(term, RDFS.range)),
            }
            records.append(record)
    return sorted(records, key=lambda item: item["iri"])


def validate(root: Path = ROOT):
    registry_path = root / "registry/governance/model-vocabulary-alignment.json"
    specification = json.loads(registry_path.read_text(encoding="utf-8"))
    if specification.get("schema_version") != 1:
        raise ValueError("Unsupported vocabulary-governance schema version")
    ontology, owners, files = load_ontology(root)
    bridge_path = root / specification["bridge_file"]
    if bridge_path.is_relative_to(root / "ontology") or bridge_path.is_relative_to(root / "constraints"):
        raise ValueError("Alignment bridge must be independent of the locked OWL and default SHACL graphs")
    bridge = Graph().parse(bridge_path, format="turtle")
    combined = ontology + bridge
    errors = []

    expected = set()
    for entry in specification["safe_alignments"]:
        source, target = E[entry["source"]], E[entry["target"]]
        relation = ALLOWED_RELATIONS.get(entry["relation"])
        if relation is None:
            errors.append(f"Unsupported mapping relation: {entry['relation']}")
            continue
        expected.add((source, relation, target))
        if not entry.get("question", "").strip() or not entry.get("rationale", "").strip():
            errors.append(f"Missing competency question/rationale: {entry['source']}")
        required_type = OWL.Class if relation == RDFS.subClassOf else OWL.ObjectProperty
        for term in (source, target):
            if (term, RDF.type, required_type) not in ontology:
                errors.append(f"Mapping term not declared with expected OWL type: {term}")
        if relation == RDFS.subPropertyOf:
            for feature in (RDFS.domain, RDFS.range):
                source_values = set(ontology.objects(source, feature))
                target_values = set(ontology.objects(target, feature))
                for child in source_values:
                    for parent in target_values:
                        if not sub_class_of(combined, child, parent):
                            errors.append(
                                f"Unsafe subproperty {entry['source']}: {feature.split('#')[-1]} "
                                f"{child} is not a subclass of {parent}"
                            )
    actual = set(bridge)
    if actual != expected:
        for triple in sorted(actual - expected, key=str):
            errors.append(f"Unreviewed bridge triple: {triple}")
        for triple in sorted(expected - actual, key=str):
            errors.append(f"Missing reviewed bridge triple: {triple}")

    prohibited = set()
    for entry in specification["prohibited_alignments"]:
        if entry["relation"] not in ALLOWED_RELATIONS:
            errors.append(f"Invalid prohibited-mapping relation: {entry['relation']}")
            continue
        triple = (E[entry["source"]], ALLOWED_RELATIONS[entry["relation"]], E[entry["target"]])
        prohibited.add(triple)
        if triple in bridge:
            errors.append(f"Unsafe mapping has been introduced: {entry['source']} -> {entry['target']}")
        if not entry.get("reason", "").strip():
            errors.append(f"Prohibited mapping needs an explanation: {entry['source']}")
        for term in (triple[0], triple[2]):
            if not any((term, RDF.type, kind) in ontology for kind in TYPES.values()):
                errors.append(f"Prohibited mapping references unknown term: {term}")

    review_terms = set()
    for entry in specification["review_candidates"]:
        name, reuse = entry["term"], entry["suggested_reuse"]
        if name in review_terms:
            errors.append(f"Duplicate review candidate: {name}")
        review_terms.add(name)
        # The review inventory names the historical terms. The successor
        # vocabulary may reuse an existing declared class for a retired term.
        for term in (canonical_iri(root, E[name]), canonical_iri(root, E[reuse])):
            if not any((term, RDF.type, kind) in ontology for kind in TYPES.values()):
                errors.append(f"Review candidate references undeclared term: {term}")
        if any(not entry.get(key, "").strip() for key in ("disposition", "question", "reason")):
            errors.append(f"Incomplete review candidate: {name}")

    # This tempting subproperty entails a contradiction under the frozen OWL
    # foundation: macroeconomicModelCaseFamily's subject is a ModelSpecification, while the
    # target's domain is ScientificModel; those two classes are disjoint.
    if (E.macroeconomicModelCaseFamily, RDFS.domain, E.MacroeconomicModelCase) not in ontology:
        errors.append("macroeconomicModelCaseFamily domain changed; revisit its non-mapping rationale")
    if (E.memberOfFamily, RDFS.domain, E.ScientificModel) not in ontology:
        errors.append("memberOfFamily domain changed; revisit its non-mapping rationale")
    if not sub_class_of(ontology, E.MacroeconomicModelCase, E.ModelSpecification):
        errors.append("Macro model not scoped to ModelSpecification")
    if (E.ScientificModel, OWL.disjointWith, E.ModelSpecification) not in ontology:
        errors.append("Disjoint model/model specification guard has changed")
    if (E.macroeconomicModelCaseFamily, RDFS.subPropertyOf, E.memberOfFamily) in combined:
        errors.append("The dangerous macroeconomicModelCaseFamily/memberOfFamily bridge is present")

    # The independent opt-in mapping does not expand historic imports.
    for path in files:
        part = Graph().parse(path, format="turtle")
        if any(bridge_path.as_uri() == str(o) for o in part.objects(None, OWL.imports)):
            errors.append(f"Unexpected OWL import of optional alignment: {path}")
    groups = Counter()
    declared = {name: 0 for name in TYPES}
    for term, kind in ontology.subject_objects(RDF.type):
        if not str(term).startswith(str(E)):
            continue
        for label, iri in TYPES.items():
            if kind == iri:
                declared[label] += 1
    for file in files:
        parts = file.relative_to(root).parts
        label = parts[1] if len(parts) > 1 else "other"
        groups[label] += 1
    summary = {
        "ontology_documents": len(files),
        "ontology_term_declarations": declared,
        "ontology_modules_by_layer": dict(sorted(groups.items())),
        "opt_in_alignment_axioms": len(expected),
        "reviewed_but_unmapped": len(specification["review_candidates"]),
        "explicitly_unsafe_mappings": len(prohibited),
        "reviewed_alignment_sources": sorted({entry["source"] for entry in specification["safe_alignments"]}),
        "errors": errors,
    }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Exit non-zero if the curated alignment is invalid")
    parser.add_argument("--json", action="store_true", help="Emit a JSON inventory and validation summary")
    parser.add_argument("--inventory-out", type=Path, help="Write a detailed JSON inventory of all declared OWL terms")
    args = parser.parse_args()
    summary = validate()
    if args.inventory_out is not None:
        graph, owners, _ = load_ontology()
        records = inventory_records(graph, owners)
        args.inventory_out.parent.mkdir(parents=True, exist_ok=True)
        args.inventory_out.write_text(json.dumps(records, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(summary, indent=2, sort_keys=True))
    else:
        print(
            f"EFFO: {summary['ontology_documents']} OWL documents, "
            f"{summary['ontology_term_declarations']}, "
            f"{summary['opt_in_alignment_axioms']} optional safe mappings; "
            f"{len(summary['errors'])} errors"
        )
        for error in summary["errors"]:
            print(f"ERROR: {error}")
    if args.check and summary["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
