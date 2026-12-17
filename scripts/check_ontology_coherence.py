"""Offline, read-only cross-module OWL vocabulary coherence audit.

Duplicate OWL declarations are dangerous even when each file is individually
valid: repeated rdfs:domain statements INTERSECT during RDFS/OWL inference.
Use alongside, not instead of, the repository's HermiT and SHACL checks.

Usage: python -m scripts.check_ontology_coherence --check --json
"""
from __future__ import annotations

import argparse
import json
import hashlib
from collections import defaultdict
from pathlib import Path

from rdflib import Graph, Namespace, URIRef, BNode
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
KINDS = {
    "class": OWL.Class,
    "object_property": OWL.ObjectProperty,
    "datatype_property": OWL.DatatypeProperty,
    "annotation_property": OWL.AnnotationProperty,
    "datatype": RDFS.Datatype,
    "individual": OWL.NamedIndividual,
}
PROPERTY_KINDS = {"object_property", "datatype_property", "annotation_property"}
LOGICAL_PROPERTIES = PROPERTY_KINDS - {"annotation_property"}


def reachable(start, edges):
    seen, pending = set(), [start]
    while pending:
        node = pending.pop()
        if node not in seen:
            seen.add(node)
            pending.extend(edges.get(node, ()))
    return seen


def cycles(edges):
    """Mutually reachable named entities; not a complete OWL equivalence check."""
    remaining = set(edges)
    result = []
    while remaining:
        node = min(remaining)
        group = {other for other in reachable(node, edges)
                 if node in reachable(other, edges)}
        remaining -= group
        if len(group) > 1 or node in edges.get(node, ()):
            result.append(sorted(group))
    return sorted(result)


def local(term):
    return isinstance(term, URIRef) and str(term).startswith(str(E))


def signature_value(graph, term):
    # Canonicalise a blank-node expression independently of parser-assigned IDs.
    if not isinstance(term, BNode):
        return str(term)
    from rdflib.compare import to_isomorphic
    sub = Graph()
    anchor = URIRef("urn:effo:audit:expression")
    sub.add((anchor, RDF.value, term))
    todo, seen = [term], set()
    while todo:
        node = todo.pop()
        if node in seen:
            continue
        seen.add(node)
        for triple in graph.triples((node, None, None)):
            sub.add(triple)
            if isinstance(triple[2], BNode):
                todo.append(triple[2])
    return "anonymous-expression:" + str(to_isomorphic(sub).graph_digest())


def audit(root: Path = ROOT) -> dict:
    root = Path(root).resolve()
    declarations = defaultdict(set)
    kind_by_iri = defaultdict(set)
    property_domains = defaultdict(set)
    labels = defaultdict(set)
    label_details = defaultdict(set)
    property_ranges = defaultdict(set)
    graphs, ontology_ids, versions = {}, defaultdict(set), defaultdict(set)
    class_edges, property_edges = defaultdict(set), defaultdict(set)
    definitions = defaultdict(set)
    paths = sorted((root / "ontology").rglob("*.ttl"))
    for path in paths:
        graph = Graph().parse(path, format="turtle")
        relative = path.relative_to(root).as_posix()
        graphs[relative] = graph
        for identifier in graph.subjects(RDF.type, OWL.Ontology):
            ontology_ids[str(identifier)].add(relative)
            for version in graph.objects(identifier, OWL.versionIRI):
                versions[str(version)].add(relative)
        for predicate, edges in ((RDFS.subClassOf, class_edges), (RDFS.subPropertyOf, property_edges)):
            for child, parent in graph.subject_objects(predicate):
                if local(child) and isinstance(parent, URIRef):
                    edges[str(child)].add(str(parent))
        for kind, rdf_kind in KINDS.items():
            for term in set(graph.subjects(RDF.type, rdf_kind)):
                iri = str(term)
                if not iri.startswith(str(E)):
                    continue
                declarations[(iri, kind)].add(relative)
                kind_by_iri[iri].add(kind)
                for label in graph.objects(term, RDFS.label):
                    normal = str(label).strip().casefold()
                    language = (getattr(label, "language", None) or "").lower()
                    labels[(normal, language)].add(iri)
                    label_details[iri].add((str(label), language))
                definitions[iri].update(str(c) for c in graph.objects(term, RDFS.comment))
    # Collect signatures from all axioms, not only the declaring document.
    for graph in graphs.values():
        for predicate, target in ((RDFS.domain, property_domains), (RDFS.range, property_ranges)):
            for term, value in graph.subject_objects(predicate):
                if kind_by_iri.get(str(term), set()) & LOGICAL_PROPERTIES:
                    target[str(term)].add(signature_value(graph, value))
    duplicates = [
        {"iri": iri, "kind": kind, "modules": sorted(modules)}
        for (iri, kind), modules in declarations.items() if len(modules) > 1
    ]
    type_conflicts = [
        {"iri": iri, "kinds": sorted(kinds)}
        for iri, kinds in kind_by_iri.items()
        if len(PROPERTY_KINDS & kinds) > 1
    ]
    datatype_conflicts = [
        {"iri": iri, "kinds": sorted(kinds)} for iri, kinds in kind_by_iri.items()
        if {"class", "datatype"} <= kinds
    ]
    multiple_domains = [
        {"iri": iri, "domains": sorted(domains)}
        for iri, domains in property_domains.items() if len(domains) > 1
    ]
    shared_labels = [
        {"label": label, "language": language, "iris": sorted(iris)}
        for (label, language), iris in labels.items() if label and len(iris) > 1
    ]
    multiple_ranges = [{"iri": iri, "ranges": sorted(values)}
                       for iri, values in property_ranges.items() if len(values) > 1]
    inherited = []
    for iri in sorted(kind_by_iri):
        if not kind_by_iri[iri] & LOGICAL_PROPERTIES:
            continue
        parents = reachable(iri, property_edges)
        domains = set().union(*(property_domains.get(p, set()) for p in parents))
        ranges = set().union(*(property_ranges.get(p, set()) for p in parents))
        if (len(domains) > 1 and domains != property_domains.get(iri, set()) or
                len(ranges) > 1 and ranges != property_ranges.get(iri, set())):
            inherited.append({"iri": iri, "domains": sorted(domains), "ranges": sorted(ranges)})
    # Per-document import closure. Only explicit, unambiguous logical positions
    # are checked here; OWLAPI remains responsible for the full OWL signature.
    ids = {**ontology_ids, **versions}
    imports = defaultdict(set)
    unresolved = []
    for path, graph in graphs.items():
        for target in graph.objects(None, OWL.imports):
            owners = ids.get(str(target), set())
            if len(owners) == 1:
                imports[path].update(owners)
            else:
                unresolved.append({"module": path, "import": str(target)})
    missing = set()
    for path, graph in graphs.items():
        closure = reachable(path, imports)
        def require(term, kinds):
            if local(term) and not any(declarations.get((str(term), kind), set()) & closure for kind in kinds):
                missing.add((path, str(term), "|".join(sorted(kinds))))
        for predicate in (RDFS.subClassOf, OWL.equivalentClass, OWL.disjointWith):
            for s, o in graph.subject_objects(predicate):
                require(s, {"class"})
                require(o, {"class"})
        for s, o in graph.subject_objects(RDFS.subPropertyOf):
            require(s, PROPERTY_KINDS)
            require(o, PROPERTY_KINDS)
        for s, o in graph.subject_objects(OWL.inverseOf):
            require(s, {"object_property"})
            require(o, {"object_property"})
        for o in graph.objects(None, OWL.onProperty):
            require(o, LOGICAL_PROPERTIES)
        for s, o in graph.subject_objects(RDFS.domain):
            require(s, PROPERTY_KINDS)
            if kind_by_iri.get(str(s), set()) & LOGICAL_PROPERTIES:
                require(o, {"class"})
        for s, o in graph.subject_objects(RDFS.range):
            require(s, PROPERTY_KINDS)
            if "object_property" in kind_by_iri.get(str(s), set()):
                require(o, {"class"})
            if "datatype_property" in kind_by_iri.get(str(s), set()):
                require(o, {"datatype"})
    # Preserve the exact historical version. Its standalone closure remains
    # incomplete; only these three documented findings are grandfathered,
    # and only if the domain-neutral replacement entry point supplies them.
    legacy = "ontology/extensions/epistemology/epistemic-evaluation.ttl"
    profile = "ontology/profiles/effo-epistemic-evaluation-context.ttl"
    historical = set()
    if legacy in graphs and profile in graphs:
        expected_hash = "83805ef8501390414cc529874bb3dc3a32073988b6520a46428003b241373c0b"
        profile_closure = reachable(profile, imports)
        expected = {(legacy, str(E[name]), "class") for name in
                    ("EvidenceItem", "ModelSpecification", "SourceVersion")}
        if (hashlib.sha256((root / legacy).read_bytes()).hexdigest() == expected_hash
                and legacy in profile_closure
                and all(declarations.get((iri, kind), set()) & profile_closure
                        for _, iri, kind in expected)):
            historical = missing & expected
    return {
        "ontology_files": len(paths),
        "unique_declared_terms": len(kind_by_iri),
        "entity_kind_counts": {k: sum(k in v for v in kind_by_iri.values()) for k in KINDS},
        "class_datatype_conflicts": sorted(datatype_conflicts, key=lambda x: x["iri"]),
        "multiple_property_ranges_review": sorted(multiple_ranges, key=lambda x: x["iri"]),
        "inherited_property_signatures_review": inherited,
        "named_class_cycles_review": cycles(class_edges),
        "named_property_cycles_review": cycles(property_edges),
        "unresolved_imports": sorted(unresolved, key=lambda x: (x["module"], x["import"])),
        "closure_declaration_review": [{"module": p, "iri": i, "expected_kind": k} for p, i, k in sorted(missing - historical)],
        "historical_closure_exceptions": [{"module": p, "iri": i, "expected_kind": k, "replacement_profile": profile} for p, i, k in sorted(historical)],
        "ontology_identifiers": [{"iri": i, "modules": sorted(v)} for i, v in sorted(ontology_ids.items())],
        "version_identifiers": [{"iri": i, "modules": sorted(v)} for i, v in sorted(versions.items())],
        "label_inventory": [{"iri": i, "kinds": sorted(kind_by_iri[i]), "labels": [{"text": s, "language": l} for s,l in sorted(label_details[i])], "definitions": sorted(definitions[i]), "modules": sorted(set().union(*(declarations[(i,k)] for k in kind_by_iri[i]))), "domains": sorted(property_domains[i]), "ranges": sorted(property_ranges[i])} for i in sorted(kind_by_iri)],
        "duplicate_term_declarations": sorted(duplicates, key=lambda x: (x["iri"], x["kind"])),
        "property_kind_conflicts": sorted(type_conflicts, key=lambda x: x["iri"]),
        "multiple_property_domains_review": sorted(multiple_domains, key=lambda x: x["iri"]),
        "shared_labels_review": sorted(shared_labels, key=lambda x: (x["label"], x["language"])),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true", help="Nonzero status on structural errors including bounded import-closure declarations")
    parser.add_argument("--json", action="store_true", help="Print machine-readable diagnostic report")
    args = parser.parse_args()
    result = audit(args.root)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Ontology files: {result['ontology_files']}; unique declared terms: {result['unique_declared_terms']}")
        for kind in ("duplicate_term_declarations", "property_kind_conflicts", "class_datatype_conflicts",
                     "multiple_property_domains_review", "multiple_property_ranges_review",
                     "inherited_property_signatures_review", "named_class_cycles_review",
                     "named_property_cycles_review", "closure_declaration_review", "historical_closure_exceptions", "unresolved_imports",
                     "shared_labels_review"):
            print(f"{kind}: {len(result[kind])}")
    return int(bool(args.check and (
        result["duplicate_term_declarations"] or result["property_kind_conflicts"]
        or result["class_datatype_conflicts"] or result["unresolved_imports"]
        or result["closure_declaration_review"]
    )))


if __name__ == "__main__":
    raise SystemExit(main())
