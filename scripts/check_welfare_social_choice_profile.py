"""Verify EFFO Phase 3.6 welfare-social-choice closure against byte-pinned 3.5 profile.

Checks import graph and ontology identities; does NOT certify logical consistency,
mathematical proof, SHACL conformance or empirical adequacy.
"""
import hashlib
import json
from pathlib import Path
from rdflib import Graph, RDF, OWL, RDFS

ROOT = Path(__file__).resolve().parents[1]
PREVIOUS = ROOT / "docs/validation/general-equilibrium-profile-lock.json"
CURRENT = ROOT / "docs/validation/welfare-social-choice-profile-lock.json"

def check():
    previous = json.loads(PREVIOUS.read_text(encoding="utf-8"))
    profile = json.loads(CURRENT.read_text(encoding="utf-8"))
    modules = profile["modules"]
    root = profile["root"]
    if len(modules) != len(previous["modules"]) + 1 or any(
        modules.get(uri) != info for uri, info in previous["modules"].items()
    ):
        raise ValueError("Historical general equilibrium profile was changed")
    if root in previous["modules"] or root not in modules:
        raise ValueError("Welfare-social-choice root is missing or not new")
    if modules[root]["imports"] != [previous["root"]]:
        raise ValueError("Unexpected welfare-social-choice module imports")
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
    visit(root)
    if reached != set(modules):
        raise ValueError("Unreachable registered ontology modules")
    historical_terms = set()
    for uri, info in modules.items():
        path = ROOT / info["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256"]:
            raise ValueError("Byte pin mismatch: " + info["path"])
        graph = Graph().parse(path, format="turtle")
        ids = list(graph.subjects(RDF.type, OWL.Ontology))
        if len(ids) != 1 or str(ids[0]) != uri:
            raise ValueError("Ontology identity mismatch: " + uri)
        if {str(x) for x in graph.objects(ids[0], OWL.imports)} != set(info["imports"]):
            raise ValueError("OWL import mismatch: " + uri)
        if [str(x) for x in graph.objects(ids[0], OWL.versionIRI)] != [info["version"]]:
            raise ValueError("OWL version mismatch: " + uri)
        terms = {term for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
                 for term in graph.subjects(RDF.type, kind)}
        if uri != root:
            historical_terms.update(terms)
        else:
            new_terms = terms
            for term in terms:
                if not list(graph.objects(term, RDFS.label)) or not list(graph.objects(term, RDFS.comment)):
                    raise ValueError("Undocumented new ontology term: " + str(term))
    if historical_terms & new_terms:
        raise ValueError("New ontology terms reuse an existing canonical IRI")
    registry = json.loads((ROOT / "registry/domains/microeconomics/microeconomics-welfare-social-choice.json").read_text(encoding="utf-8"))
    if {t["iri"] for t in registry["terms"]} != {str(t) for t in new_terms}:
        raise ValueError("Welfare-social-choice registry differs from OWL minting inventory")
    if len(registry["terms"]) != registry["term_count"]:
        raise ValueError("Welfare-social-choice registry term count mismatch")
    print(f"PASS: {len(reached)} modules, {len(new_terms)} new welfare-social-choice terms, historical profile unchanged")
    return len(reached)

if __name__ == "__main__":
    check()
