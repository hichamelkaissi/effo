"""Lossless RDF 1.1 graph export using the N-Triples subset of Turtle.

This is an export policy, not a repair of RDFLib's general Turtle parser.
Lexical information already lost on ingestion cannot be recovered here.
"""
from rdflib import Graph
from scripts.strict_rdf import ingest_ntriples
from rdflib.compare import isomorphic


def export_turtle(graph: Graph) -> str:
    """Return valid Turtle with explicitly quoted typed literals."""
    if type(graph) is not Graph:
        raise TypeError('Expected an RDF graph, not a dataset or graph subclass')
    data = graph.serialize(format='nt')
    recovered = ingest_ntriples(data.encode("utf-8"))
    if not isomorphic(graph, recovered):
        raise ValueError('Export failed RDF graph fidelity check')
    return data
