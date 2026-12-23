"""Summarise explicit statements in the EFFO 1.1.0 standalone distribution."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF, RDFS

RELEASE_SHA256 = "b008d84596a8b339b6911c20014118cb5f2b90d9749cb82261c27c901dff3781"


def summarise(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != RELEASE_SHA256:
        raise ValueError("The input differs from the tagged EFFO 1.1.0 release.")
    graph = Graph().parse(path, format="turtle")

    def named(kind):
        return {s for s in graph.subjects(RDF.type, kind) if isinstance(s, URIRef)}

    classes = named(OWL.Class)
    links = {(s, o) for s, o in graph.subject_objects(RDFS.subClassOf)
             if s in classes and o in classes}
    disjoint = {frozenset((s, o)) for s, o in graph.subject_objects(OWL.disjointWith)
                if s in classes and o in classes}
    root = path.resolve().parent
    sys.path.insert(0, str(root))
    from scripts.inspect_ontology_modules import inventory, plan
    modules = plan(inventory(root), ["urn:effo:general-consolidation:complete"])
    domain_paths = [Path(m["path"]) for m in modules if m["path"].startswith("ontology/domains/")]
    return dict(modules_in_closure=len(modules), domain_files=len(domain_paths),
                domain_directories=len({p.parts[2] for p in domain_paths}), release_sha256=digest, triples=len(graph), named_classes=len(classes),
                named_object_properties=len(named(OWL.ObjectProperty)),
                named_datatype_properties=len(named(OWL.DatatypeProperty)),
                named_class_subclass_links=len(links),
                classes_with_a_named_declared_parent=len({s for s, o in links}),
                expressly_disjoint_named_class_pairs=len(disjoint),
                explicitly_typed_restriction_nodes=len(set(graph.subjects(RDF.type, OWL.Restriction))),
                equivalent_class_statements=len(list(graph.subject_objects(OWL.equivalentClass))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ttl", type=Path, help="Released effo-complete.ttl")
    print(json.dumps(summarise(parser.parse_args().ttl), indent=2))
