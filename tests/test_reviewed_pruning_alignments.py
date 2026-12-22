"""Cross-domain retrieval for carefully reviewed class alignments."""
from rdflib import Namespace, RDF, RDFS, URIRef

from scripts.effo_migrate import catalog, read_schema

E = Namespace("https://w3id.org/effo/")


def test_reviewed_class_alignments_support_general_queries_without_reverse_inference():
    graph = read_schema([catalog()["entry_points"]["lean"]], "lean")
    pairs = (
        (E.GameInformationStructure, E.InformationStructureSpecification),
        (E.DigitalFinanceResearchClaimAccount, E.AssertionRecord),
        (E.FinancialMathematicalClaimAttribution, E.AssertionRecord),
        (E.ProductionTechnologyDescription, E.ProductionTechnologySpecification),
    )
    for specific, general in pairs:
        assert general in set(graph.transitive_objects(specific, RDFS.subClassOf))
        assert specific not in set(graph.transitive_objects(general, RDFS.subClassOf))
    # The linkage is independent of the name of any future example.
    observed = URIRef("urn:effo:test:unseen-structure")
    graph.add((observed, RDF.type, E.GameInformationStructure))
    inferred_types = {parent for kind in graph.objects(observed, RDF.type)
                      for parent in graph.transitive_objects(kind, RDFS.subClassOf)}
    assert E.InformationStructureSpecification in inferred_types


def test_scoped_premises_are_queryable_without_reverse_inference():
    graph = read_schema([catalog()["entry_points"]["lean"]], "lean")
    for predicate in (E.applicationPremise, E.conditionalCompositionStepPremise):
        assert E.statesPremise in set(graph.transitive_objects(predicate, RDFS.subPropertyOf))
        assert predicate not in set(graph.transitive_objects(E.statesPremise, RDFS.subPropertyOf))
        assert (predicate, RDFS.range, E.Proposition) in graph
