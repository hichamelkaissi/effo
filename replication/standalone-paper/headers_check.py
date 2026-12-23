"""Compare the modular EFFO graph and the tagged import-free distribution."""
from pathlib import Path
import sys

from rdflib import Graph
from rdflib.compare import isomorphic
from rdflib.namespace import OWL, RDF

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
from scripts.inspect_ontology_modules import inventory, plan

closure = plan(inventory(root), ["urn:effo:general-consolidation:complete"])
modules = Graph()
for module in closure:
    # Parse each source separately so its blank nodes stay document-local.
    modules += Graph().parse(root / module["path"], format="turtle")
distribution = Graph().parse(root / "effo-complete.ttl", format="turtle")

def without_ontology_headers(graph):
    ontologies = set(graph.subjects(RDF.type, OWL.Ontology))
    body = Graph()
    for subject, predicate, obj in graph:
        if subject not in ontologies and predicate != OWL.imports:
            body.add((subject, predicate, obj))
    return body

module_body = without_ontology_headers(modules)
distribution_body = without_ontology_headers(distribution)
assert len(closure) == 372
assert (len(modules), len(distribution)) == (14797, 12107)
assert len(module_body) == len(distribution_body) == 12104
assert isomorphic(module_body, distribution_body)
print("372 source modules: 14,797 = 12,104 content + 2,693 header triples")
print("Single-file release: 12,107 = 12,104 content + 3 header triples")
print("Ontology bodies are isomorphic")

# An external specification cited by a module header is a separate finding
# from reuse of an IRI in an axiom or vocabulary declaration.
from rdflib import URIRef
from rdflib.namespace import RDFS
def names_external_vocab(term):
    if not isinstance(term, URIRef):
        return False
    normal = str(term).lower()
    return any(text in normal for text in ("w3.org/ns/prov", "/prov-o", "/sepio", "/fibo"))
for graph, expected_count in ((modules,4),(distribution,0)):
    hits = [(s,p,o) for s,p,o in graph if any(names_external_vocab(term) for term in (s,p,o))]
    assert len(hits) == expected_count
    assert all(p == RDFS.seeAlso and str(o) == "https://www.w3.org/TR/prov-o/" for s,p,o in hits)
print("External vocabulary references: four module-header citations to PROV-O; no term mappings to PROV-O, SEPIO or FIBO.")
