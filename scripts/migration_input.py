"""Parse RDF in a dedicated migration worker and pass lexical terms as JSON."""
import json
import sys
from decimal import Decimal
from pathlib import Path

import rdflib
from rdflib import BNode, Dataset, Literal, URIRef, XSD
from rdflib.plugins.parsers import notation3

NUMERIC_TYPES = {int: XSD.integer, Decimal: XSD.decimal, type(notation3.sfloat("0e0")): XSD.double}


def preserve_numeric_tokens():
    """Keep the lexical forms of numbers recognised by the pinned RDFLib parser."""
    original = notation3.SinkParser.nodeOrLiteral

    def node_or_literal(parser, source, start, values):
        start = parser.skipSpace(source, start)
        if start < 0:
            return -1
        end = original(parser, source, start, values)
        if end > start and values:
            datatype = NUMERIC_TYPES.get(type(values[-1]))
            if datatype is not None:
                values[-1] = Literal(source[start:end], datatype=datatype, normalize=False)
        return end

    notation3.SinkParser.nodeOrLiteral = node_or_literal


def encode_term(term):
    if isinstance(term, Literal):
        return ["literal", str(term), term.language, str(term.datatype) if term.datatype else None]
    if isinstance(term, BNode):
        return ["blank", str(term)]
    if isinstance(term, URIRef):
        return ["iri", str(term)]
    raise TypeError(f"Unsupported RDF term type: {type(term)}")


def decode_term(encoded):
    kind, value, *details = encoded
    if kind == "literal":
        language, datatype = details
        return Literal(value, lang=language, datatype=URIRef(datatype) if datatype else None, normalize=False)
    if kind == "blank":
        return BNode(value)
    if kind == "iri":
        return URIRef(value)
    raise ValueError(f"Invalid migration term kind: {kind}")


def main():
    path, format_name = sys.argv[1:]
    rdflib.NORMALIZE_LITERALS = False
    dataset = Dataset()
    if format_name in {"turtle", "trig"}:
        preserve_numeric_tokens()
    graph = dataset.default_context if format_name in {"turtle", "nt"} else dataset
    graph.parse(Path(path), format=format_name)
    for subject, predicate, obj, graph_id in dataset.quads():
        print(json.dumps([encode_term(term) for term in
                          (subject, predicate, obj, graph_id if graph_id is not None else dataset.default_context.identifier)]))


if __name__ == "__main__":
    main()
