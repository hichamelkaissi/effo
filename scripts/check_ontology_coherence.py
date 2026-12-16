"""Offline, read-only cross-module OWL vocabulary coherence audit.

Duplicate OWL declarations are dangerous even when each file is individually
valid: repeated rdfs:domain statements INTERSECT during RDFS/OWL inference.
Use alongside, not instead of, the repository's HermiT and SHACL checks.

Usage: python -m scripts.check_ontology_coherence --check --json
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
KINDS = {
    "class": OWL.Class,
    "object_property": OWL.ObjectProperty,
    "datatype_property": OWL.DatatypeProperty,
}
PROPERTY_KINDS = {"object_property", "datatype_property"}


def audit(root: Path = ROOT) -> dict:
    root = Path(root).resolve()
    declarations = defaultdict(set)
    kind_by_iri = defaultdict(set)
    property_domains = defaultdict(set)
    property_ranges = defaultdict(set)
    labels = defaultdict(set)
    paths = sorted((root / "ontology").rglob("*.ttl"))
    for path in paths:
        graph = Graph().parse(path, format="turtle")
        relative = path.relative_to(root).as_posix()
        for kind, rdf_kind in KINDS.items():
            for term in set(graph.subjects(RDF.type, rdf_kind)):
                iri = str(term)
                if not iri.startswith(str(E)):
                    continue
                declarations[(iri, kind)].add(relative)
                kind_by_iri[iri].add(kind)
                for label in graph.objects(term, RDFS.label):
                    labels[str(label).strip().casefold()].add(iri)
                if kind in PROPERTY_KINDS:
                    property_domains[iri].update(str(o) for o in graph.objects(term, RDFS.domain))
                    property_ranges[iri].update(str(o) for o in graph.objects(term, RDFS.range))
    duplicates = [
        {"iri": iri, "kind": kind, "modules": sorted(modules)}
        for (iri, kind), modules in declarations.items() if len(modules) > 1
    ]
    type_conflicts = [
        {"iri": iri, "kinds": sorted(kinds)}
        for iri, kinds in kind_by_iri.items()
        if {"object_property", "datatype_property"} <= kinds
    ]
    multiple_domains = [
        {"iri": iri, "domains": sorted(domains)}
        for iri, domains in property_domains.items() if len(domains) > 1
    ]
    # Equal domain/range signatures identify potential review candidates, NOT synonyms.
    # Semantically distinct roles (e.g. transferFrom / transferTo) routinely share
    # both endpoints. Do not infer equivalence, inverse properties or redundancy.
    signatures = defaultdict(set)
    for iri, kinds in kind_by_iri.items():
        if len(kinds) != 1 or not (kinds & PROPERTY_KINDS):
            continue
        domains, ranges = property_domains[iri], property_ranges[iri]
        if len(domains) != 1 or len(ranges) != 1:
            continue
        signature = (next(iter(kinds)), next(iter(domains)), next(iter(ranges)))
        signatures[signature].add(iri)
    shared_signatures = [
        {"kind": kind, "domain": domain, "range": range, "iris": sorted(iris)}
        for (kind, domain, range), iris in signatures.items() if len(iris) > 1
    ]
    shared_labels = [
        {"label": label, "iris": sorted(iris)}
        for label, iris in labels.items() if label and len(iris) > 1
    ]
    return {
        "ontology_files": len(paths),
        "unique_declared_terms": len(kind_by_iri),
        "duplicate_term_declarations": sorted(duplicates, key=lambda x: (x["iri"], x["kind"])),
        "property_kind_conflicts": sorted(type_conflicts, key=lambda x: x["iri"]),
        "multiple_property_domains_review": sorted(multiple_domains, key=lambda x: x["iri"]),
        "shared_labels_review": sorted(shared_labels, key=lambda x: x["label"]),
        "same_signature_review": sorted(shared_signatures, key=lambda x: (x["kind"], x["domain"], x["range"])),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true", help="Nonzero status on accidental duplicate definitions")
    parser.add_argument("--check-labels", action="store_true", help="Nonzero status on any shared case-folded rdfs:label between distinct declared terms")
    parser.add_argument("--json", action="store_true", help="Print machine-readable diagnostic report")
    args = parser.parse_args()
    result = audit(args.root)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Ontology files: {result['ontology_files']}; unique declared terms: {result['unique_declared_terms']}")
        for kind in ("duplicate_term_declarations", "property_kind_conflicts", "multiple_property_domains_review", "shared_labels_review", "same_signature_review"):
            print(f"{kind}: {len(result[kind])}")
    duplicate_failure = args.check and bool(
        result["duplicate_term_declarations"] or result["property_kind_conflicts"]
    )
    label_failure = args.check_labels and bool(result["shared_labels_review"])
    return int(duplicate_failure or label_failure)


if __name__ == "__main__":
    raise SystemExit(main())
