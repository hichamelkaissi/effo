"""Deliberately bounded positive RDF/RDFS test oracle; not OWL 2 DL.

This helper never validates empirical claims, global truth, real-world actions,
or new research merely because a structural join is available. Domain suites
must retain their own explicit contexts, sources, warrants and negative tests.
"""
from rdflib import Graph, URIRef
from rdflib.namespace import RDF, RDFS


def bounded_positive_closure(schema: Graph, data: Graph, *, max_passes: int = 12,
                             subproperties: bool = False) -> Graph:
    """Copy graphs and apply authored positive RDFS rules within a finite bound.

    Matching historical MEC/PET finite closure behaviour is intentional:
    subproperty propagation (where configured), domain, range for URIRef
    objects only, then subclass inheritance. This is neither complete RDFS
    semantics nor a proof of non-entailment under the open-world assumption.
    """
    if not isinstance(max_passes, int) or isinstance(max_passes, bool) or max_passes < 1:
        raise ValueError("max_passes must be a positive integer")
    result = schema + data
    for _ in range(max_passes):
        previous = len(result)
        if subproperties:
            for prop, _, superprop in list(result.triples((None, RDFS.subPropertyOf, None))):
                for subj, _, obj in list(result.triples((None, prop, None))):
                    result.add((subj, superprop, obj))
        for prop, _, domain in list(result.triples((None, RDFS.domain, None))):
            for subj in list(result.subjects(prop, None)):
                result.add((subj, RDF.type, domain))
        for prop, _, range_ in list(result.triples((None, RDFS.range, None))):
            for obj in list(result.objects(None, prop)):
                if isinstance(obj, URIRef):
                    result.add((obj, RDF.type, range_))
        for child, _, superclass in list(result.triples((None, RDFS.subClassOf, None))):
            for subj in list(result.subjects(RDF.type, child)):
                result.add((subj, RDF.type, superclass))
        if len(result) == previous:
            break
    return result
