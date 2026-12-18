"""Resolve EC competencies against the actual local EFFO import closure.

A bare add-on ZIP cannot run upstream-dependent competencies. Such tests are
explicitly skipped only outside a checkout; an incomplete checkout fails.
No remote resolution, mock schema, naming blacklist or fixed term count.
"""
from functools import lru_cache
from pathlib import Path

import pytest
from rdflib import Graph, OWL, RDF, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/environmental-climate-economics'
NS = 'https://w3id.org/effo/'
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
         OWL.AnnotationProperty, OWL.NamedIndividual)


@lru_cache(maxsize=1)
def ontology_index():
    index = {}
    for path in sorted((ROOT / 'ontology').rglob('*.ttl')):
        graph = Graph().parse(path, format='turtle')
        for head in graph.subjects(RDF.type, OWL.Ontology):
            if head in index:
                raise ValueError(f'Duplicate ontology identifier: {head}')
            index[head] = (path, graph)
    return index


def local_closure(module):
    index = ontology_index()
    roots = [head for head, (path, _) in index.items() if path == module]
    if len(roots) != 1:
        raise ValueError(f'Expected one ontology identifier in {module}')
    seen, pending, union = set(), roots, Graph()
    while pending:
        head = pending.pop()
        if head in seen:
            continue
        if head not in index:
            raise ValueError(f'Unresolved local import: {head}')
        path, graph = index[head]
        seen.add(head)
        # Only ontology imports determine the closure; no indiscriminate union.
        union += graph
        pending.extend(graph.objects(head, OWL.imports))
    return union


def require_checkout():
    if not (ROOT / 'ontology/core/decisions.ttl').is_file():
        if (ROOT / '.git').exists() or (ROOT / 'ontology/effo.ttl').exists():
            pytest.fail('EFFO checkout is missing its core decisions ontology')
        pytest.skip('Requires the complete EFFO checkout, not just the add-on ZIP')


@pytest.fixture
def ec_schema(request):
    require_checkout()
    return local_closure(request.module.MODULE)


@pytest.fixture
def ec_domain_closures():
    require_checkout()
    return [(path, local_closure(path)) for path in sorted(DOMAIN.glob('*.ttl'))]
