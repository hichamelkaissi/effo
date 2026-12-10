"""Per-process, content-addressed Turtle parse cache with isolated graph results.

This cache stores parsed RDF source only. It never caches test outcomes,
SHACL conformance decisions, OWL conclusions, or validation evidence.
"""
from functools import lru_cache
from pathlib import Path
from rdflib import BNode, Graph
import rdflib


@lru_cache(maxsize=128)
def _parse_template(source_bytes, base_iri):
    # The lexical literal policy matches scripts.validate_expressions.parse.
    # The cache key includes the entire source content and document base IRI;
    # changed bytes therefore invalidate a cached parse without timestamps.
    previous = rdflib.NORMALIZE_LITERALS
    try:
        rdflib.NORMALIZE_LITERALS = False
        graph = Graph().parse(data=source_bytes.decode('utf-8'),
                              format='turtle', publicID=base_iri)
    finally:
        rdflib.NORMALIZE_LITERALS = previous
    return tuple(graph), tuple(graph.namespaces())


def parse_turtle(path):
    """Return a new mutable graph; cached triples cannot be mutated by callers.

    Blank nodes are freshly allocated on every call, including cache hits.
    No persistent, cross-run or previously-passing validation evidence is used.
    """
    source = Path(path).resolve()
    triples, namespaces = _parse_template(source.read_bytes(), source.as_uri())
    result = Graph()
    bnodes = {}
    def independent(term):
        if isinstance(term, BNode):
            return bnodes.setdefault(term, BNode())
        return term
    for prefix, namespace in namespaces:
        result.bind(prefix, namespace, override=True, replace=True)
    for subject, predicate, obj in triples:
        result.add((independent(subject), independent(predicate), independent(obj)))
    return result


def cache_info():
    return _parse_template.cache_info()


def clear_cache():
    _parse_template.cache_clear()
