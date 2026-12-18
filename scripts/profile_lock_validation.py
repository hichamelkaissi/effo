"""Shared fail-closed validator for additive, byte-pinned ontology profiles.

This verifies registered module identity, OWL import closure, exact historical
source bytes, documentation and term-registry agreement. It does not prove OWL
satisfiability, economic validity or empirical truth.
"""
import hashlib
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph

from rdflib import Graph, OWL, RDF, RDFS


def check_extension_profile(
    root: Path,
    previous_lock: str,
    current_lock: str,
    registry_path: str,
    *,
    previous_name: str,
    domain_name: str,
    print_name: str,
) -> int:
    """Verify exactly one new, documented, non-colliding module."""
    previous = json.loads((root / previous_lock).read_text(encoding="utf-8"))
    profile = json.loads((root / current_lock).read_text(encoding="utf-8"))
    modules = profile["modules"]
    new_root = profile["root"]
    if len(modules) != len(previous["modules"]) + 1 or any(
        modules.get(uri) != info for uri, info in previous["modules"].items()
    ):
        raise ValueError(f"Historical {previous_name} profile was changed")
    if new_root in previous["modules"] or new_root not in modules:
        raise ValueError(f"{domain_name} root is missing or not new")
    if modules[new_root]["imports"] != [previous["root"]]:
        raise ValueError(f"Unexpected {domain_name.lower()} module imports")

    reached, visiting = set(), set()

    def visit(uri):
        if uri in visiting:
            raise ValueError("Cyclic OWL imports: " + uri)
        if uri in reached:
            return
        if uri not in modules:
            raise ValueError("Unregistered OWL import: " + uri)
        visiting.add(uri)
        for dependency in modules[uri]["imports"]:
            visit(dependency)
        visiting.remove(uri)
        reached.add(uri)

    visit(new_root)
    if reached != set(modules):
        raise ValueError("Unreachable registered ontology modules")

    historical_terms = set()
    new_terms = set()
    for uri, info in modules.items():
        path = root / info["path"]
        if hashlib.sha256(historical_bytes(root, info["path"])).hexdigest() != info["sha256"]:
            raise ValueError("Byte pin mismatch: " + info["path"])
        graph = historical_graph(root, info["path"])
        identities = list(graph.subjects(RDF.type, OWL.Ontology))
        if len(identities) != 1 or str(identities[0]) != uri:
            raise ValueError("Ontology identity mismatch: " + uri)
        if {str(x) for x in graph.objects(identities[0], OWL.imports)} != set(info["imports"]):
            raise ValueError("OWL import mismatch: " + uri)
        if [str(x) for x in graph.objects(identities[0], OWL.versionIRI)] != [info["version"]]:
            raise ValueError("OWL version mismatch: " + uri)
        terms = {
            term
            for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
            for term in graph.subjects(RDF.type, kind)
        }
        if uri != new_root:
            historical_terms.update(terms)
        else:
            new_terms = terms
            for term in terms:
                if not list(graph.objects(term, RDFS.label)) or not list(graph.objects(term, RDFS.comment)):
                    raise ValueError("Undocumented new ontology term: " + str(term))

    if historical_terms & new_terms:
        raise ValueError("New ontology terms reuse an existing canonical IRI")
    registry = json.loads(historical_bytes(root, registry_path).decode("utf-8"))
    if {term["iri"] for term in registry["terms"]} != {str(term) for term in new_terms}:
        raise ValueError(f"{print_name} registry differs from OWL minting inventory")
    if len(registry["terms"]) != registry["term_count"]:
        raise ValueError(f"{print_name} registry term count mismatch")
    print(
        f"PASS: {len(reached)} modules, {len(new_terms)} new {domain_name.lower()} terms, "
        "historical profile unchanged"
    )
    return len(reached)


def check_macroeconomic_extension(
    root: Path,
    previous_name: str,
    current_name: str,
    expected_modules: int,
) -> tuple[int, int]:
    """Preserve macroeconomic cardinality gates around the common OWL verifier."""
    current_lock = f"docs/validation/{current_name}-profile-lock.json"
    registry_path = f"registry/domains/macroeconomics/{current_name}.json"
    current = json.loads((root / current_lock).read_text(encoding="utf-8"))
    if len(current["modules"]) != expected_modules:
        raise ValueError(f"Expected {expected_modules} registered modules for {current_name}")
    # Historical macro profile checks require a sufficiently complete repository,
    # not merely a self-consistent locked subset.
    if len(list((root / "ontology").rglob("*.ttl"))) < expected_modules:
        raise ValueError(f"Ontology tree has fewer than {expected_modules} Turtle modules")
    modules = check_extension_profile(
        root,
        f"docs/validation/{previous_name}-profile-lock.json",
        current_lock,
        registry_path,
        previous_name=previous_name,
        domain_name=current_name,
        print_name=current_name,
    )
    term_count = json.loads((root / registry_path).read_text(encoding="utf-8"))["term_count"]
    if current["term_count"] != term_count:
        raise ValueError(f"Profile and registry term-count mismatch: {current_name}")
    return modules, term_count
