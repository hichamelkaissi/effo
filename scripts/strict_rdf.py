"""Bounded, offline N-Triples ingestion without global literal normalisation.

The parser hook is tied to RDFLib 7.5.0; ordinary Turtle and datasets are
not accepted by this entry point. No source lexical spelling beyond RDF
literal lexical forms is promised.
"""
from io import BytesIO
import re
from rdflib import Graph, Literal, URIRef
import rdflib
from rdflib.plugins.parsers import ntriples as nt
from scripts.validate_expressions import iri


def _decode(text, *, literal):
    # Validate escape syntax before RDFLib's permissive decoder sees it.
    pattern = r"\\(?:[tbnrf\"'\\]|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8})" if literal else r"\\(?:u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8})"
    remainder = re.sub(pattern, '', text)
    if '\\' in remainder or any(ord(c) < 32 for c in remainder):
        raise ValueError('Invalid RDF escape or control character')
    decoded = nt.unquote(text)
    if any(0xD800 <= ord(c) <= 0xDFFF for c in decoded):
        raise ValueError('Invalid Unicode surrogate')
    return decoded


class _LexicalParser(nt.W3CNTriplesParser):
    def uriref(self):
        if not self.peek('<'):
            return False
        value = URIRef(_decode(self.eat(nt.r_uriref).group(1), literal=False))
        if not iri(value):
            raise ValueError('Invalid absolute IRI')
        return value

    def literal(self):
        if not self.peek('"'):
            return False
        lexical, lang, datatype = self.eat(nt.r_literal).groups()
        value = _decode(lexical, literal=True)
        dtype = URIRef(_decode(datatype, literal=False)) if datatype else None
        if dtype is not None and not iri(dtype):
            raise ValueError('Invalid datatype IRI')
        return Literal(value, lang=lang or None, datatype=dtype, normalize=False)


def ingest_ntriples(data: bytes) -> Graph:
    """Parse UTF-8 N-Triples bytes; return a fresh graph, never fetch URLs."""
    if rdflib.__version__ != '7.5.0':
        raise RuntimeError('Strict RDF parser requires RDFLib 7.5.0')
    if not isinstance(data, bytes):
        raise TypeError('Expected UTF-8 N-Triples bytes')
    # Reject malformed UTF-8 before constructing a graph.
    data.decode('utf-8', errors='strict')
    g = Graph()
    _LexicalParser(nt.NTGraphSink(g)).parse(BytesIO(data))
    for s, p, o in g:
        for term in (s, p, o):
            if isinstance(term, URIRef) and not iri(term):
                raise ValueError('Invalid absolute IRI')
            if isinstance(term, Literal) and any(0xD800 <= ord(c) <= 0xDFFF for c in str(term)):
                raise ValueError('Invalid Unicode surrogate')
    return g
