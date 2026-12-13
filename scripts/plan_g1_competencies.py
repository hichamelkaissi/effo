"""G1: strictly offline, opt-in OWL 2 DL / HermiT proof-typing competency manifest.

This checks only OWL type entailments and epistemic non-entailments. The
Python conditional reasoner and its snapshot comparison are tested separately.
No unqualified economic conclusion is ever asserted or checked as entailed.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

from scripts.inspect_ontology_modules import inventory, plan

E = Namespace('https://w3id.org/effo/')
ROOT = 'https://w3id.org/effo/ontology/extensions/scoped-conditional-inference'
# subject, property, object, domain, range, domain-superclass, forbidden class
LINKS = (
    ('result','resultAppliedRule','rule','ScientificResult','ScopedInferenceRule','InformationContent','Occurrence'),
    ('result','resultPremise','premise','ScientificResult','Proposition','InformationContent','AssertionAct'),
    ('result','resultDependency','parent','ScientificResult','ScientificResult','InformationContent','Occurrence'),
    ('result','resultApplication','application','ScientificResult','ModelApplication','InformationContent','AssertionAct'),
)


def prepare(repo: Path) -> list[dict]:
    repo = repo.resolve()
    modules = inventory(repo)
    closure = plan(modules, [ROOT])
    graph = Graph()
    for item in closure:
        path = (repo / item['path']).resolve()
        if not path.is_relative_to((repo / 'ontology').resolve()):
            raise ValueError('Import closure outside production ontology')
        graph.parse(path, format='turtle')
    if (E.ScopedInferenceRule, RDFS.subClassOf, E.InformationContent) not in graph:
        raise ValueError('Scoped rule must remain informational')
    for _, property_name, _, domain, range_, parent, forbidden in LINKS:
        for name in (domain, range_, parent, forbidden):
            if (E[name], RDF.type, OWL.Class) not in graph:
                raise ValueError(f'Undeclared class in G1 plan: {name}')
        for triple in ((E[property_name], RDF.type, OWL.ObjectProperty),
                       (E[property_name], RDFS.domain, E[domain]),
                       (E[property_name], RDFS.range, E[range_])):
            if triple not in graph:
                raise ValueError(f'Missing G1 OWL contract: {triple}')
        if E[parent] not in graph.transitive_objects(E[domain], RDFS.subClassOf):
            raise ValueError(f'Missing superclass {domain} -> {parent}')
        if forbidden == domain:
            raise ValueError('Epistemic non-entailment test is vacuous')
    return closure


def manifest(closure: list[dict]) -> str:
    rows = [('case', 'g1-optional-proof-owl')]
    rows.extend(('module', item['iri'], item['path']) for item in closure)
    rows.append(('root', ROOT))
    rows.extend(('link', *link, 'false') for link in LINKS)
    if any('\t' in field or '\n' in field or '\r' in field
           for row in rows for field in row):
        raise ValueError('Unsafe TSV field')
    return ''.join('\t'.join(row) + '\n' for row in rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists() and any(output.iterdir()):
        parser.error('Output directory must be empty or new')
    closure = prepare(args.repo)
    output.mkdir(parents=True, exist_ok=True)
    (output/'g1-optional-proof-owl.tsv').write_text(manifest(closure), encoding='utf-8')
    print(f'PASS: G1 prepared {len(closure)} local modules and {len(LINKS)} independent HermiT inference contracts')


if __name__ == '__main__':
    main()
