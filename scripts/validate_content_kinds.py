"""Curated explicit content classification, not natural-language interpretation."""
from rdflib import RDF
if __package__:
    from .validate_expressions import E, require, one, iri
else:
    from validate_expressions import E, require, one, iri
KINDS={E.DescriptiveContent,E.PositiveTheoreticalContent,E.NormativeContent,E.MethodologicalContent}

def validate(g):
    for n in set(g.subjects(E.contentKind,None)) | set(g.subjects(E.conditionalObjective,None)):
        require(iri(n) and (n,RDF.type,E.Proposition) in g,'Classification needs named proposition')
        k=one(g,n,E.contentKind)
        require(k in KINDS,'Unrecognised content kind')
        for objective in g.objects(n,E.conditionalObjective):
            require(k==E.NormativeContent and iri(objective) and objective!=n and (objective,RDF.type,E.Proposition) in g,'Invalid conditional objective')
        if k==E.NormativeContent:
            require(not any((r,E.scientificRole,E.ObservationRole) in g for r in g.subjects(E.roleContent,n)),'Recommendation itself is not an observation')
