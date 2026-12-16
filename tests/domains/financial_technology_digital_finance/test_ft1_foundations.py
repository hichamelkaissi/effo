"""FT1 local RDF contracts: lightweight, strict and offline."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / "ontology/domains/financial-technology-digital-finance"
REGISTRY = ROOT / "registry/financial-technology-digital-finance-terms.json"
E = Namespace("https://w3id.org/effo/")
FOUND = URIRef("https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-foundations")
ENTRY = URIRef("https://w3id.org/effo/ontology/domains/financial-technology-digital-finance")

@pytest.fixture(scope="module")
def material():
    g = Graph()
    for p in [DOMAIN / "financial-technology-digital-finance-foundations.ttl", DOMAIN / "financial-technology-digital-finance.ttl"]:
        g.parse(p, format="turtle")
    r = json.loads(REGISTRY.read_text())
    r["classes"] = [x for x in r["classes"] if x.get("introduced_in", "FT1") == "FT1"]
    r["object_properties"] = [x for x in r["object_properties"] if x.get("introduced_in", "FT1") == "FT1"]
    return g, r

def test_ft1_parse_and_ontology_headers(material):
    g, _ = material
    assert (FOUND, RDF.type, OWL.Ontology) in g
    assert (ENTRY, RDF.type, OWL.Ontology) in g
    assert (ENTRY, OWL.imports, FOUND) in g
    assert (FOUND, OWL.imports, URIRef("https://w3id.org/effo/ontology/core/decisions")) in g
    assert (FOUND, OWL.imports, URIRef("https://w3id.org/effo/ontology/core/activities")) in g

def test_ft1_exact_term_inventory(material):
    g, r = material
    declared_classes = {str(s) for s in g.subjects(RDF.type, OWL.Class) if str(s).startswith(str(E))}
    declared_props = {str(s) for s in g.subjects(RDF.type, OWL.ObjectProperty) if str(s).startswith(str(E))}
    assert declared_classes == {x["iri"] for x in r["classes"]}
    assert declared_props == {x["iri"] for x in r["object_properties"]}
    assert len(declared_classes) == 20
    assert len(declared_props) == 15

def test_ft1_terms_documented_and_locally_typed(material):
    g, r = material
    for x in r["classes"]:
        u = URIRef(x["iri"])
        assert (u, RDFS.subClassOf, URIRef(x["parent"])) in g
        assert list(g.objects(u, RDFS.label)) and list(g.objects(u, RDFS.comment))
    for x in r["object_properties"]:
        u = URIRef(x["iri"])
        assert (u, RDFS.domain, URIRef(x["domain"])) in g
        assert (u, RDFS.range, URIRef(x["range"])) in g
        assert list(g.objects(u, RDFS.comment))

def test_ft1_no_inadvertent_logical_commitments(material):
    g, _ = material
    banned = {OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom,
              OWL.inverseOf, OWL.hasKey, OWL.sameAs, OWL.differentFrom}
    assert not [(s,p,o) for s,p,o in g if p in banned]
    assert not list(g.subjects(RDF.type, OWL.FunctionalProperty))
    assert not list(g.subjects(RDF.type, OWL.TransitiveProperty))

def test_ft1_information_and_actual_activity_not_collapsed(material):
    g, _ = material
    assert (E.DigitalFinancialServiceSpecification, RDFS.subClassOf, E.InformationContent) in g
    assert (E.DigitalFinancialServiceDelivery, RDFS.subClassOf, E.TechnologyMediatedFinancialProcess) in g
    assert (E.TechnologyMediatedFinancialProcess, RDFS.subClassOf, E.EconomicActivity) in g
    assert (E.FinancialTechnologyClaimAccount, RDFS.subClassOf, E.InformationContent) in g
    assert (E.DigitalFinancialRegulatoryPerimeterAssessment, RDFS.subClassOf, E.EvidenceAssessment) in g

def test_ft1_registry_names_unique(material):
    _, r = material
    terms = [x["iri"] for x in r["classes"] + r["object_properties"]]
    assert len(terms) == len(set(terms))
    assert not r["datatype_properties"]
