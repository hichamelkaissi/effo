"""Repository-wide ontology redundancy inventory; read-only, not an OWL minimiser."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from rdflib import Graph, URIRef, BNode
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
NS = "https://w3id.org/effo/"
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual)
HIERARCHIES = (RDFS.subClassOf, RDFS.subPropertyOf)
ANNOTATIONS = {RDFS.label, RDFS.comment, RDFS.isDefinedBy, RDFS.seeAlso}
META = {OWL.Ontology, *KINDS, OWL.AnnotationProperty, RDFS.Datatype}


def normal(text):
    return " ".join(re.findall(r"[\w]+", str(text).casefold()))


def walk(start, edges, skip=None):
    seen, pending = set(), [start]
    while pending:
        node = pending.pop()
        if node in seen:
            continue
        seen.add(node)
        pending.extend(n for n in edges.get(node, ()) if (node, n) != skip)
    return seen


def groups(index):
    return [{"key": list(key), "iris": sorted(map(str, members))}
            for key, members in sorted(index.items(), key=lambda x: str(x[0]))
            if len(members) > 1]


def audit(root=ROOT):
    root = Path(root)
    docs, owners, declarations = {}, defaultdict(set), defaultdict(set)
    for path in sorted((root / "ontology").rglob("*.ttl")):
        name = path.relative_to(root).as_posix()
        g = Graph().parse(path, format="turtle")
        docs[name] = g
        for onto in g.subjects(RDF.type, OWL.Ontology):
            owners[onto].add(name)
            for version in g.objects(onto, OWL.versionIRI):
                owners[version].add(name)
        for kind in KINDS:
            for term in g.subjects(RDF.type, kind):
                if isinstance(term, URIRef) and str(term).startswith(NS):
                    declarations[(kind, term)].add(name)
    if not docs:
        raise ValueError("No ontology documents")
    imports = defaultdict(set)
    for name, graph in docs.items():
        for target in graph.objects(None, OWL.imports):
            if len(owners[target]) != 1:
                raise ValueError(f"Unresolved or ambiguous import: {name}: {target}")
            imports[name].update(owners[target])
    union = Graph()
    triples = defaultdict(set)
    for name, graph in docs.items():
        union += graph
        for s, p, o in graph:
            if isinstance(s, BNode) or isinstance(o, BNode) or p in ANNOTATIONS or p in (OWL.imports, OWL.versionIRI):
                continue
            if p == RDF.type and o in META:
                continue
            triples[(s,p,o)].add(name)
    labels, definitions, signatures = defaultdict(set), defaultdict(set), defaultdict(set)
    inventory = []
    for (kind, term), modules in sorted(declarations.items(), key=lambda x: tuple(map(str,x[0]))):
        label = sorted({normal(x) for x in union.objects(term, RDFS.label)} - {""})
        definition = sorted({normal(x) for x in union.objects(term, RDFS.comment)} - {""})
        for item in label:
            labels[(str(kind),item)].add(term)
        for item in definition:
            definitions[(str(kind),item)].add(term)
        if kind == OWL.Class:
            predicates = (RDFS.subClassOf, OWL.equivalentClass, OWL.disjointWith)
        elif kind in (OWL.ObjectProperty, OWL.DatatypeProperty):
            predicates = (RDFS.domain, RDFS.range, RDFS.subPropertyOf,
                          OWL.equivalentProperty, OWL.inverseOf, RDF.type)
        else:
            predicates = (RDF.type,)
        # Named signatures are deliberately only a candidate screen.
        signature = tuple(sorted(str(p) + "=" + str(o) for p in predicates
                                 for o in union.objects(term,p)
                                 if isinstance(o,URIRef) and o not in META))
        if signature:
            signatures[(str(kind), *signature)].add(term)
        inventory.append({"iri": str(term), "kind": str(kind), "modules": sorted(modules),
                          "labels": label, "definitions": definition, "named_signature": signature})
    redundant, equivalent, explicit_identity = [], [], []
    # Evaluate each document's real closure, not an artificial global import.
    for name, graph in docs.items():
        closure = walk(name, imports)
        scoped = Graph()
        for dependency in sorted(closure):
            scoped += docs[dependency]
        for hierarchy, eq in ((RDFS.subClassOf, OWL.equivalentClass),
                              (RDFS.subPropertyOf, OWL.equivalentProperty)):
            edges = defaultdict(set)
            for a,b in scoped.subject_objects(hierarchy):
                if isinstance(a,URIRef) and isinstance(b,URIRef):
                    edges[a].add(b)
            for a,b in scoped.subject_objects(eq):
                if isinstance(a,URIRef) and isinstance(b,URIRef):
                    edges[a].add(b)
                    edges[b].add(a)
            for a,b in graph.subject_objects(hierarchy):
                if not isinstance(a,URIRef) or not isinstance(b,URIRef):
                    continue
                # Removing this edge from the named graph is conservative:
                # duplicate assertions of it elsewhere do not count as a path.
                if a == b or b in walk(a, edges, (a,b)):
                    redundant.append({"module":name,"predicate":str(hierarchy),
                                      "subject":str(a),"object":str(b)})
            local = {t for (kind,t), modules in declarations.items() if name in modules and
                     (kind == OWL.Class if hierarchy == RDFS.subClassOf else
                      kind in (OWL.ObjectProperty, OWL.DatatypeProperty))}
            for a in sorted(local,key=str):
                peers = {b for b in walk(a,edges) if b != a and str(b).startswith(NS)
                         and a in walk(b,edges)}
                if peers:
                    equivalent.append({"module":name,"predicate":str(eq),
                                       "term":str(a),"peers":sorted(map(str,peers))})
        for a,b in graph.subject_objects(OWL.sameAs):
            explicit_identity.append({"module":name,"subject":str(a),"object":str(b)})
    return {
        "scope": "all ontology documents; named-fragment redundancy and candidate inventory",
        "ontology_files": len(docs),
        "counts": {str(k):sum(1 for kind,_ in declarations if kind==k) for k in KINDS},
        "inventory": inventory,
        "same_kind_label_candidates": groups(labels),
        "same_kind_definition_candidates": groups(definitions),
        "same_named_signature_candidates": groups(signatures),
        "repeated_named_logical_triples": [
            {"triple":list(map(str,t)),"modules":sorted(m)}
            for t,m in sorted(triples.items(),key=lambda x:tuple(map(str,x[0]))) if len(m)>1],
        "redundant_named_hierarchy_edges": sorted(redundant,key=str),
        "mutual_named_subsumption": sorted(equivalent,key=str),
        "explicit_identity_assertions": sorted(explicit_identity,key=str),
        "limitations": [
            "Shared signatures, labels and definitions are candidates, not equivalence proofs.",
            "Named hierarchy redundancy is not complete OWL axiom minimisation.",
            "Anonymous restrictions, inferred individual identity and equivalence beyond named paths require separate OWL reasoning.",
            "RDF set parsing does not retain repeated identical statements within a file.",
            "Optional mappings outside ontology/ are not included in default closure.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps(audit(args.root), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
