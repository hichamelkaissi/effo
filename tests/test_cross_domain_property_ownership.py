"""Prevent cross-domain property ownership collisions and unintended domain typing."""
from pathlib import Path
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")

def test_repaired_property_domains_are_distinct():
    graph = Graph()
    for path in (ROOT / "ontology").rglob("*.ttl"):
        graph.parse(path, format="turtle")
    pairs = [
        ("mechanismContext", "EconomicMechanismRecord"),
        ("marketMechanismContext", "MarketMechanismSpecification"),
        ("riskHorizon", "FinancialRiskEstimate"),
        ("riskOutcome", "FinancialRiskEstimate"),
        ("riskSituationHorizon", "RiskSituationSpecification"),
        ("riskSituationOutcome", "RiskSituationSpecification"),
    ]
    for prop, domain in pairs:
        assert (E[prop], RDF.type, OWL.ObjectProperty) in graph
        assert set(graph.objects(E[prop], RDFS.domain)) == {E[domain]}
