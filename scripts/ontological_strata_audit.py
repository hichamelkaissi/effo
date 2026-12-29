"""Read-only EFFO class-ancestry census: descriptions vs other kinds of being.

Loads ontology TBoxes, never knowledge-graph fixtures or SHACL data. Does not
judge epistemic truth, detect empirical existence, or constitute an OWL reasoner.
Data is used descriptively: no threshold for 'too much InformationContent'.
"""
from __future__ import annotations
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    'information_content': E.InformationContent,
    'occurrence': E.Occurrence,
    'relation': E.RelationOccurrence,
    'persistent_entity': E.PersistentEntity,
    'abstract_object': E.AbstractObject,
    'entity': E.Entity,
}


def census(root: Path = ROOT) -> dict:
    root = Path(root)
    paths = sorted((root / 'ontology').rglob('*.ttl'))
    if not paths:
        raise ValueError('Missing ontology Turtle sources; run at repository root')
    schema = Graph()
    owners: dict[str, str] = {}
    by_module: dict[str, int] = {}
    for path in paths:
        g = Graph().parse(path, format='turtle')
        logical = path.relative_to(root).as_posix()
        named = set(g.subjects(RDF.type, OWL.Class))
        by_module[logical] = len(named)
        for term in named:
            owners.setdefault(str(term), logical)
        schema += g

    declared = set(schema.subjects(RDF.type, OWL.Class))
    parent = defaultdict(set)
    for child, _, ancestor in schema.triples((None, RDFS.subClassOf, None)):
        parent[child].add(ancestor)
    cache = {}
    def ancestors(node, trail=frozenset()):
        if node in cache:
            return cache[node]
        if node in trail:
            return set()
        out = set(parent[node])
        for p in parent[node]:
            out.update(ancestors(p, trail | {node}))
        cache[node] = out
        return out

    kind_counts = Counter()
    mixed = []
    ief = []
    for term in declared:
        supers = ancestors(term) | {term}
        types = [name for name, rootclass in TARGETS.items() if rootclass in supers]
        for typ in types:
            kind_counts[typ] += 1
        if E.InformationContent in supers and E.Occurrence in supers:
            mixed.append(str(term))
        origin = owners.get(str(term), '')
        if '/international-economics-finance/' in origin:
            ief.append(str(term))

    return {
        'status': 'descriptive_inventory_only',
        'module_count': len(paths),
        'declared_classes': len(declared),
        'ancestry_counts_nonexclusive': dict(sorted(kind_counts.items())),
        'ief_declared_class_count': len(ief),
        'ief_information_content_count': sum(E.InformationContent in (ancestors(t) | {t}) for t in declared
                                            if str(t) in set(ief)),
        'information_content_and_occurrence': sorted(mixed),
        'top_modules_by_declared_classes': sorted(by_module.items(), key=lambda p: (-p[1], p[0]))[:20],
        'science_validation': 'not_assessed',
        'owl_2_dl_consistency': 'not_assessed',
        'warning': 'Class counts overlap by ancestry. No threshold or subclass ancestry determines scientific truth or suitability.'
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--output', type=Path)
    args = p.parse_args()
    result = census(args.root)
    txt = json.dumps(result, indent=2, sort_keys=True)+'\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(txt, encoding='utf-8')
    print(txt)


if __name__ == '__main__':
    main()
