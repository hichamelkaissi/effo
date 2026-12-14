"""LE2 semantic integrity and scoped competency tests; run with pytest."""
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL
import pytest

E=Namespace("https://w3id.org/effo/")
BASE=Path(__file__).resolve().parents[1]/"ontology/domains/labour-economics"
MODULES=["labour-economics-supply","labour-economics-demand","labour-economics-wages","labour-economics-human-capital","labour-economics-le2"]

@pytest.fixture(scope="module")
def graph():
    g=Graph()
    for name in MODULES:g.parse(BASE/(name+".ttl"),format="turtle")
    return g

def test_turtle_modules_have_unique_ontology_and_version(graph):
    for name in MODULES:
        ontology=E
        uri=__import__("rdflib").URIRef("https://w3id.org/effo/ontology/domains/"+name)
        assert (uri,RDF.type,OWL.Ontology) in graph
        assert len(list(graph.objects(uri,OWL.versionIRI)))==1

def test_all_new_classes_annotated_and_reuse_existing_superclasses(graph):
    names=[s for s in graph.subjects(RDF.type,OWL.Class) if str(s).startswith(str(E))]
    assert len(names)>=20
    for cls in names:
        assert list(graph.objects(cls,RDFS.subClassOf))
        assert list(graph.objects(cls,RDFS.label))
        assert list(graph.objects(cls,RDFS.comment))

def test_properties_are_scoped_and_annotated(graph):
    props=list(graph.subjects(RDF.type,OWL.ObjectProperty))
    assert len(props)>=35
    for prop in props:
        assert list(graph.objects(prop,RDFS.domain))
        assert list(graph.objects(prop,RDFS.range))
        assert list(graph.objects(prop,RDFS.comment))

def test_models_do_not_imply_realised_work(graph):
    for name in ["LabourWageSpecification","LabourDemandDecision","LabourParticipationDecision","HumanCapitalInvestmentDescription"]:
        assert (E[name],OWL.disjointWith,E.LabourWorkActivity) in graph

def test_supply_and_demand_have_independent_conditional_claims(graph):
    assert (E.supplyResponseClaim,RDFS.range,E.Proposition) in graph
    assert (E.demandResponseClaim,RDFS.range,E.Proposition) in graph
    assert (E.labourDemandDecisionModel,RDFS.range,E.ModelSpecification) in graph

def test_no_universal_direction_or_functionality(graph):
    assert not list(graph.subjects(RDF.type,OWL.FunctionalProperty))
    assert not list(graph.subjects(RDF.type,OWL.InverseFunctionalProperty))
    assert not list(graph.subjects(RDF.type,OWL.Restriction))

def test_composition_imports_all_four_le2_modules_and_le1(graph):
    uri=__import__("rdflib").URIRef("https://w3id.org/effo/ontology/domains/labour-economics-le2")
    imports={str(x).rsplit("/",1)[-1] for x in graph.objects(uri,OWL.imports)}
    assert imports=={"labour-economics", "labour-economics-supply", "labour-economics-demand", "labour-economics-wages", "labour-economics-human-capital"}

def test_epistemic_separation_of_wage_and_payment(graph):
    assert (E.wageSpecificationEngagement,RDFS.range,E.LabourEngagement) in graph
    assert (E.labourPayObservationClaim,RDFS.range,E.Proposition) in graph
    assert (E.wageSpecificationClaim,RDFS.range,E.Proposition) in graph
    assert (E.humanCapitalReturnClaim,RDFS.range,E.Proposition) in graph
