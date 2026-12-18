"""IO1 semantic guardrails: portable tests, no network or special reasoner dependency."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, BNode

E = Namespace("https://w3id.org/effo/")
O = URIRef("https://w3id.org/effo/ontology/domains/industrial-organisation-foundations")
ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "ontology/domains/industrial-organisation/industrial-organisation-foundations.ttl"
CLASSES = {"IndustrialOrganisationInquiry", "MarketScopeAssessment", "CompetitiveConstraintAssessment", "IndustrialConductAccount"}
PROPS = {"industrialOrganisationInquiryModel", "industrialOrganisationInquiryScope", "industrialOrganisationInquiryConstraint", "industrialOrganisationInquiryAccount", "industrialOrganisationInquiryEvidence", "marketScopeAssessmentContext", "marketScopeAssessmentClaim", "competitiveConstraintAssessmentOn", "competitiveConstraintAssessmentClaim", "competitiveConstraintAssessmentModel", "industrialConductAccountAgent", "industrialConductAccountGame", "industrialConductAccountObservation"}

@pytest.fixture(scope="module")
def graph():
    return Graph().parse(SOURCE, format="turtle")

def test_module_identity_and_import(graph):
    assert (O, RDF.type, OWL.Ontology) in graph
    assert (O, OWL.imports, URIRef("https://w3id.org/effo/ontology/domains/game-theory")) in graph
    assert (O, OWL.versionIRI, URIRef("https://w3id.org/effo/ontology/domains/industrial-organisation-foundations/0.1.0-alpha.2")) in graph

@pytest.mark.parametrize("name", sorted(CLASSES))
def test_each_class_documented(graph, name):
    term = E[name]
    assert (term, RDF.type, OWL.Class) in graph
    assert any(graph.objects(term, RDFS.subClassOf))
    assert any(graph.objects(term, RDFS.label))
    assert any(graph.objects(term, RDFS.comment))

@pytest.mark.parametrize("name", sorted(PROPS))
def test_each_property_documented_and_typed(graph, name):
    term = E[name]
    assert (term, RDF.type, OWL.ObjectProperty) in graph
    assert len(list(graph.objects(term, RDFS.domain))) == 1
    assert len(list(graph.objects(term, RDFS.range))) == 1
    assert any(graph.objects(term, RDFS.label))
    assert any(graph.objects(term, RDFS.comment))

def test_no_unintended_signature_growth(graph):
    assert {str(s).split("/")[-1] for s in graph.subjects(RDF.type, OWL.Class) if str(s).startswith(str(E))} == CLASSES
    assert {str(s).split("/")[-1] for s in graph.subjects(RDF.type, OWL.ObjectProperty) if str(s).startswith(str(E))} == PROPS
    assert not list(graph.subjects(RDF.type, OWL.DatatypeProperty))

def test_absence_of_unwarranted_strong_axioms(graph):
    prohibited = (OWL.disjointWith, OWL.equivalentClass, OWL.sameAs, OWL.hasKey, OWL.propertyChainAxiom, OWL.inverseOf, OWL.oneOf)
    for predicate in prohibited:
        assert not list(graph.triples((None, predicate, None))), predicate
    assert not list(graph.subjects(RDF.type, OWL.FunctionalProperty))
    assert not list(graph.subjects(RDF.type, OWL.TransitiveProperty))
    assert not list(graph.subjects(RDF.type, OWL.Restriction))

def test_external_dependencies_are_existing_e_f_f_o_primitives(graph):
    expected = {E.ScientificInvestigation, E.InformationContent, E.EconomicMechanismRecord,
                E.ModelSpecification, E.EvidenceItem, E.Context, E.Proposition, E.Entity,
                E.EconomicAgent, E.GameSpecification, E.ObservedChoiceRecord}
    referenced = {o for p in (RDFS.subClassOf, RDFS.domain, RDFS.range) for _, _, o in graph.triples((None, p, None))
                  if str(o).startswith(str(E)) and str(o).split("/")[-1] not in CLASSES}
    assert referenced == expected

def test_two_competing_explanations_and_multiple_market_scopes(graph):
    """An unseen cross-side market: graph can express rival mechanisms and scope uncertainty."""
    kg = Graph()
    kg += graph
    ex = Namespace("urn:io1-example:")
    for t in (ex.new_market_inquiry, ex.scope_products, ex.scope_ecosystem):
        kg.add((t, RDF.type, E.IndustrialOrganisationInquiry if t == ex.new_market_inquiry else E.MarketScopeAssessment))
    kg.add((ex.new_market_inquiry, E.industrialOrganisationInquiryScope, ex.scope_products))
    kg.add((ex.new_market_inquiry, E.industrialOrganisationInquiryScope, ex.scope_ecosystem))
    for record in (ex.account_network_feedback, ex.account_quality_advantage):
        kg.add((record, RDF.type, E.IndustrialConductAccount))
        kg.add((ex.new_market_inquiry, E.industrialOrganisationInquiryAccount, record))
    assert len(list(kg.objects(ex.new_market_inquiry, E.industrialOrganisationInquiryScope))) == 2
    assert len(list(kg.objects(ex.new_market_inquiry, E.industrialOrganisationInquiryAccount))) == 2
    assert (ex.new_market_inquiry, E.industrialOrganisationInquiryAccount, ex.account_network_feedback) in kg
    assert (ex.new_market_inquiry, E.industrialOrganisationInquiryAccount, ex.account_quality_advantage) in kg

def test_observation_is_not_an_automatic_legal_or_causal_conclusion(graph):
    assert not any(str(p).endswith(("hasInfringement", "causesMarketPower", "isDominant")) for p in graph.predicates())

def test_regulatory_material_is_context_not_normative_automatic_axiom(graph):
    labels = [str(x).lower() for x in graph.objects(O, RDFS.comment)]
    assert any("infringement" in v and "not" in v for v in labels)

def test_repo_integration_resolves_external_class_references(graph):
    candidates = [
        ROOT / "ontology/foundations/entity.ttl",
        ROOT / "ontology/foundations/epistemology.ttl",
        ROOT / "ontology/foundations/context.ttl",
        ROOT / "ontology/core/agents.ttl",
        ROOT / "ontology/core/decisions.ttl",
        ROOT / "ontology/domains/game-theory/game-theory.ttl",
    ]
    for path in candidates:
        assert path.is_file(), f"Missing EFFO prerequisite: {path}"
    closure = Graph()
    for f in candidates:
        closure.parse(f, format="turtle")
    external = {o for p in (RDFS.subClassOf, RDFS.domain, RDFS.range)
                for _, _, o in graph.triples((None, p, None)) if str(o).startswith(str(E)) and (o, RDF.type, OWL.Class) not in graph}
    assert all((u, RDF.type, OWL.Class) in closure for u in external)
