"""Check evidence generalisation without establishing transfer or truth."""
from pathlib import Path

from owlrl import DeductiveClosure, RDFS_Semantics
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
EXAMPLE = Namespace('https://example.org/evidence-generalisation/')
ONTOLOGY = 'https://w3id.org/effo/ontology/domains/financial-mathematics-'
CASES = (
    ('stochastic-calculus-dynamics', E.financialDynamicGeneralisationAssessmentEvidence),
    ('arbitrage-martingales-pricing', E.financialPricingGeneralisationAssessmentEvidence),
    ('fixed-income-term-structures', E.financialRateGeneralisationAssessmentEvidence),
)


def import_closure(root_iri):
    """Resolve real local imports so missing ontology dependencies fail the test."""
    modules = {}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        module = Graph().parse(path, format='turtle')
        for identifier in module.subjects(RDF.type, OWL.Ontology):
            assert identifier not in modules
            modules[identifier] = module
    pending, visited, closure = [URIRef(root_iri)], set(), Graph()
    while pending:
        identifier = pending.pop()
        if identifier in visited:
            continue
        assert identifier in modules, f'Missing local import: {identifier}'
        visited.add(identifier)
        module = modules[identifier]
        closure += module
        pending.extend(module.objects(identifier, OWL.imports))
    return closure


def test_context_transfer_evidence_generalises_without_factual_conclusions():
    # All three modules have an import chain ending in the fixed-income module.
    graph = import_closure(ONTOLOGY + 'fixed-income-term-structures')
    for _, property_iri in CASES:
        assert (property_iri, RDFS.subPropertyOf, E.hasEvidence) in graph
    assert (E.ContextTransferAssessment, RDFS.subClassOf, E.EvidenceAssessment) in graph
    assert (E.hasEvidence, RDFS.domain, E.EvidenceAssessment) in graph
    assert (E.hasEvidence, RDFS.range, E.EvidenceItem) in graph

    for index, (_, property_iri) in enumerate(CASES):
        assessment, evidence = EXAMPLE[f'assessment{index}'], EXAMPLE[f'evidence{index}']
        graph.add((assessment, property_iri, evidence))
        graph.add((assessment, E.transferBridgePremise, EXAMPLE.unverifiedPremise))
        graph.add((assessment, E.transferEvaluationClaim, EXAMPLE.claim))
    graph.add((EXAMPLE.genericAssessment, E.hasEvidence, EXAMPLE.genericEvidence))
    graph.add((EXAMPLE.genericAssessment, RDF.type, E.ContextTransferAssessment))

    DeductiveClosure(RDFS_Semantics).expand(graph)
    for index, (_, property_iri) in enumerate(CASES):
        assessment, evidence = EXAMPLE[f'assessment{index}'], EXAMPLE[f'evidence{index}']
        assert (assessment, E.hasEvidence, evidence) in graph
        assert (assessment, RDF.type, E.ContextTransferAssessment) in graph
        assert (assessment, RDF.type, E.EvidenceAssessment) in graph
        assert (evidence, RDF.type, E.EvidenceItem) in graph
        assert (EXAMPLE.genericAssessment, property_iri, EXAMPLE.genericEvidence) not in graph
        assert not list(graph.objects(assessment, E.premiseApplicabilityStatus))
        assert not list(graph.objects(assessment, E.assumptionDisposition))
    # Neither a claim nor a bridge premise asserts the content it describes.
    assert (EXAMPLE.sourceContext, OWL.sameAs, EXAMPLE.targetContext) not in graph
    assert (EXAMPLE.sourceContext, EXAMPLE.transfersTo, EXAMPLE.targetContext) not in graph
    assert (EXAMPLE.unverifiedPremise, RDF.type, E.AssumptionAssessment) not in graph
