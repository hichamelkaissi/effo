"""Common structural requirements for independently reviewed assessments."""
from rdflib import Namespace, RDF, URIRef

E = Namespace("https://w3id.org/effo/")
KINDS = {E.ExtractionConfidence, E.SourceReliability, E.StatisticalUncertainty,
         E.ModelUncertainty, E.EpistemicEvaluation}


def metadata(graph, node):
    assessors = set(graph.objects(node, E.assessor))
    kinds = set(graph.objects(node, E.assessmentKind))
    methods = set(graph.objects(node, E.assessmentMethod))
    evidence = set(graph.objects(node, E.hasEvidence))
    if (len(assessors) != 1 or not all(isinstance(value, URIRef) for value in assessors)
            or len(kinds) != 1 or not kinds <= KINDS
            or len(methods) != 1 or not evidence
            or any(not isinstance(m, URIRef) or (m, RDF.type, E.AssessmentMethod) not in graph for m in methods)
            or any(not isinstance(v, URIRef) or (v, RDF.type, E.EvidenceItem) not in graph for v in evidence)):
        return None
    return {node, *assessors, *methods, *evidence}
