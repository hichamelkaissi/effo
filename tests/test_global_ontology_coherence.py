"""Repository-wide exact-IRI audit and regressions for formerly colliding property domains.

These checks assert bounded RDFS consequences. They do not claim that absence
from a finite graph disproves a real-world event or establishes OWL 2 DL non-entailment.
Independent OWL acceptance remains the responsibility of the existing CI job.
"""
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

from scripts.check_ontology_coherence import audit

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
CORE_MECHANISMS = "ontology/core/decisions.ttl"
MARKET = "ontology/domains/market-microstructure/market-mechanisms.ttl"
CORE_RISK = "ontology/core/financial-instruments.ttl"
RISK = "ontology/domains/risk-management/risk-situations.ttl"


def _load(path):
    return Graph().parse(ROOT / path, format="turtle")


@pytest.fixture(scope="module")
def schema():
    graph = Graph()
    for path in (CORE_MECHANISMS, MARKET, CORE_RISK, RISK):
        graph += _load(path)
    return graph


def test_no_accidental_redeclarations_across_all_ontology_modules():
    result = audit(ROOT)
    assert result["ontology_files"] > 200
    assert result["duplicate_term_declarations"] == []
    assert result["property_kind_conflicts"] == []


def test_duplicate_declaration_checker_rejects_same_iri_twice(tmp_path):
    a = tmp_path / "ontology" / "core"
    b = tmp_path / "ontology" / "domains"
    a.mkdir(parents=True)
    b.mkdir(parents=True)
    term = """@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
e:Shared a owl:ObjectProperty .
"""
    (a / "first.ttl").write_text(term, encoding="utf-8")
    (b / "second.ttl").write_text(term, encoding="utf-8")
    found = audit(tmp_path)["duplicate_term_declarations"]
    assert found == [{"iri": str(E.Shared), "kind": "object_property",
                      "modules": ["ontology/core/first.ttl", "ontology/domains/second.ttl"]}]


@pytest.mark.parametrize("property_name,expected_domain,not_expected,expected_range", [
    ("mechanismContext", "EconomicMechanismRecord", "MarketMechanismSpecification", "Context"),
    ("marketMechanismContext", "MarketMechanismSpecification", "EconomicMechanismRecord", "Context"),
    ("riskOutcome", "FinancialRiskEstimate", "RiskSituationSpecification", "Proposition"),
    ("riskSituationOutcome", "RiskSituationSpecification", "FinancialRiskEstimate", "Proposition"),
    ("riskHorizon", "FinancialRiskEstimate", "RiskSituationSpecification", "TemporalContext"),
    ("riskSituationHorizon", "RiskSituationSpecification", "FinancialRiskEstimate", "TemporalContext"),
])
def test_each_contextual_property_has_exactly_one_intended_domain_and_range(
    schema, property_name, expected_domain, not_expected, expected_range
):
    prop = E[property_name]
    assert (prop, RDF.type, OWL.ObjectProperty) in schema
    assert set(schema.objects(prop, RDFS.domain)) == {E[expected_domain]}
    assert set(schema.objects(prop, RDFS.range)) == {E[expected_range]}
    assert (prop, RDFS.domain, E[not_expected]) not in schema
    assert not list(schema.objects(prop, OWL.equivalentProperty))


@pytest.mark.parametrize("a,b", [
    ("mechanismContext", "marketMechanismContext"),
    ("riskOutcome", "riskSituationOutcome"),
    ("riskHorizon", "riskSituationHorizon"),
])
def test_no_unsafe_property_equivalence_or_subproperty_bridge(schema, a, b):
    for left, right in ((E[a], E[b]), (E[b], E[a])):
        assert (left, RDFS.subPropertyOf, right) not in schema
        assert (left, OWL.equivalentProperty, right) not in schema
        assert (left, OWL.sameAs, right) not in schema


def _bounded_rdfs_type_closure(schema: Graph, prop: URIRef):
    """Use positive RDFS domain/range and subclass rules only."""
    subject, obj = URIRef("urn:effo:audit:subject"), URIRef("urn:effo:audit:object")
    inferred = set()
    for domain in schema.objects(prop, RDFS.domain):
        inferred.add((subject, domain))
    for range_ in schema.objects(prop, RDFS.range):
        inferred.add((obj, range_))
    pending = list(inferred)
    while pending:
        node, cls = pending.pop()
        for superclass in schema.objects(cls, RDFS.subClassOf):
            triple = (node, superclass)
            if triple not in inferred:
                inferred.add(triple)
                pending.append(triple)
    return subject, obj, inferred


@pytest.mark.parametrize("property_name,expected,excluded,range_name", [
    ("mechanismContext", "EconomicMechanismRecord", "MarketMechanismSpecification", "Context"),
    ("marketMechanismContext", "MarketMechanismSpecification", "EconomicMechanismRecord", "Context"),
    ("riskOutcome", "FinancialRiskEstimate", "RiskSituationSpecification", "Proposition"),
    ("riskSituationOutcome", "RiskSituationSpecification", "FinancialRiskEstimate", "Proposition"),
    ("riskHorizon", "FinancialRiskEstimate", "RiskSituationSpecification", "TemporalContext"),
    ("riskSituationHorizon", "RiskSituationSpecification", "FinancialRiskEstimate", "TemporalContext"),
])
def test_positive_rdfs_inference_without_cross_domain_misclassification(
    schema, property_name, expected, excluded, range_name
):
    subject, obj, types = _bounded_rdfs_type_closure(schema, E[property_name])
    assert (subject, E[expected]) in types
    assert (subject, E[excluded]) not in types
    assert (obj, E[range_name]) in types
    assert (subject, E.PaymentActivity) not in types
    assert (subject, E.SettlementActivity) not in types


def test_mixed_market_microstructure_fixture_preserves_two_mechanism_senses():
    data = _load("tests/fixtures/domains/market-microstructure/mm6_financial.ttl")
    F = Namespace("urn:effo:mm6:financial:")
    assert (F.mechanismLit, E.marketMechanismContext, F.contextLit) in data
    assert (F.mechanismDealer, E.marketMechanismContext, F.contextDealer) in data
    assert (F.pricingTheory, E.mechanismContext, F.contextLit) in data
    assert (F.pricingTheory, E.marketMechanismContext, F.contextLit) not in data

def test_unseen_market_fixture_uses_scoped_market_mechanism_context():
    data = _load("tests/fixtures/domains/market-microstructure/mm6_unseen.ttl")
    U = Namespace("urn:effo:mm6:unseen:")
    assert (U.mechanismA, E.marketMechanismContext, U.contextA) in data
    assert (U.mechanismB, E.marketMechanismContext, U.contextB) in data
    assert (U.mechanismA, E.mechanismContext, U.contextA) not in data
    assert (U.mechanismB, E.mechanismContext, U.contextB) not in data
