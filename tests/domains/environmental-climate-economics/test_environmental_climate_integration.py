"""Check that EC modules resolve against real imported declarations."""
from rdflib import Graph, RDF, OWL, URIRef

NS = 'https://w3id.org/effo/'
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
         OWL.AnnotationProperty, OWL.NamedIndividual)


def test_imported_vocabulary_is_declared_in_local_closure(ec_domain_closures):
    for path, closure in ec_domain_closures:
        module = Graph().parse(path, format='turtle')
        declared = {s for kind in KINDS for s in closure.subjects(RDF.type, kind)}
        # All named EFFO vocabulary references in the module's RDF, excluding
        # ontology and version identifiers, must resolve within its closure.
        referenced = {node for triple in module for node in triple
                      if isinstance(node, URIRef) and str(node).startswith(NS)
                      and not str(node).startswith(NS + 'ontology/')}
        assert referenced <= declared, (str(path), sorted(map(str, referenced - declared)))
