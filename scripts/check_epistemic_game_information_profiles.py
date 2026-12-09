"""Validate two additive Phase 3.8 profiles without relaxing historical byte pins."""
from pathlib import Path
from hashlib import sha256
import json
from rdflib import Graph, RDF, OWL, RDFS

ROOT = Path(__file__).resolve().parents[1]
STEPS = (
    ("game-theory-profile-lock.json", "epistemic-game-theory-profile-lock.json", "registry/domains/game-theory/epistemic-game-theory.json"),
    ("epistemic-game-theory-profile-lock.json", "game-information-structures-profile-lock.json", "registry/domains/game-theory/game-information-structures.json"),
)

def check():
    result = []
    for previous_name, current_name, registry_name in STEPS:
        previous = json.loads((ROOT / "docs/validation" / previous_name).read_text())
        current = json.loads((ROOT / "docs/validation" / current_name).read_text())
        before, after = previous["modules"], current["modules"]
        if len(after) != len(before) + 1 or any(after.get(uri) != entry for uri, entry in before.items()):
            raise ValueError("Historical profile was modified")
        root = current["root"]
        if root in before or root not in after or after[root]["imports"] != [previous["root"]]:
            raise ValueError("Unexpected new root or imported profile")
        reached = set()
        visiting = set()
        def walk(uri):
            if uri in visiting:
                raise ValueError("Cyclic imports")
            if uri in reached:
                return
            if uri not in after:
                raise ValueError("Unregistered import: " + uri)
            visiting.add(uri)
            for dependency in after[uri]["imports"]:
                walk(dependency)
            visiting.remove(uri)
            reached.add(uri)
        walk(root)
        if reached != set(after):
            raise ValueError("Unreachable module")
        historical = set()
        new_terms = set()
        for uri, item in after.items():
            path = ROOT / item["path"]
            if sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError("Module hash mismatch: " + item["path"])
            graph = Graph().parse(path, format="turtle")
            ontologies = list(graph.subjects(RDF.type, OWL.Ontology))
            if len(ontologies) != 1 or str(ontologies[0]) != uri:
                raise ValueError("Incorrect ontology identity: " + uri)
            if {str(x) for x in graph.objects(ontologies[0], OWL.imports)} != set(item["imports"]):
                raise ValueError("Incorrect imports: " + uri)
            if [str(x) for x in graph.objects(ontologies[0], OWL.versionIRI)] != [item["version"]]:
                raise ValueError("Incorrect version: " + uri)
            terms = {str(t) for k in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty) for t in graph.subjects(RDF.type, k)}
            if uri == root:
                new_terms = terms
                if any(not graph.value(t, RDFS.label) or not graph.value(t, RDFS.comment)
                       for k in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty) for t in graph.subjects(RDF.type, k)):
                    raise ValueError("Term without label/comment")
            else:
                historical.update(terms)
        if historical.intersection(new_terms):
            raise ValueError("Reused IRI from historical ontology")
        registry = json.loads((ROOT / registry_name).read_text())
        if registry["term_count"] != len(new_terms) or {term["iri"] for term in registry["terms"]} != new_terms:
            raise ValueError("Registry and ontology do not agree")
        result.append((len(reached), len(new_terms)))
    print("PASS phase 3.8 profiles", result)
    return result

if __name__ == "__main__":
    check()
