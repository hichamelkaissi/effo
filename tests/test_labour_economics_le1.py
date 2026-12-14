"""LE1 bounded semantic tests: RDF syntax, non-collision and conservative entailments."""
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL

E = Namespace("https://w3id.org/effo/")
BASE = Path(__file__).resolve().parents[1] / "ontology/domains/labour-economics"
FILES = ("labour-economics-foundations.ttl", "labour-economics-theories.ttl", "labour-economics.ttl")

def graph(name):
    g = Graph()
    g.parse(BASE / name, format="turtle")
    return g

def test_le1_modules_parse_and_have_versioned_entry_points():
    for filename in FILES:
        g = graph(filename)
        assert len(g) >= (5 if filename == "labour-economics.ttl" else 20)
        assert any(g.triples((None, RDF.type, OWL.Ontology)))
        assert any(g.triples((None, OWL.versionIRI, None)))

def test_le1_role_types_are_individuals_not_person_subclasses():
    g = graph(FILES[0])
    for role in (E.LabourProviderRole, E.LabourRecipientRole, E.LabourIntermediaryRole):
        assert (role, RDF.type, OWL.NamedIndividual) in g
        assert (role, RDF.type, E.EconomicRoleType) in g
        assert (role, RDFS.subClassOf, E.Person) not in g

def test_le1_work_is_broader_than_paid_employment():
    g = graph(FILES[0])
    for kind in (E.OwnUseWorkActivity, E.VolunteerWorkActivity, E.UnpaidTraineeWorkActivity):
        assert (kind, RDFS.subClassOf, E.LabourWorkActivity) in g
    assert (E.LabourWorkActivity, RDFS.subClassOf, E.EconomicActivity) in g
    assert (E.LabourWorkActivity, RDFS.subClassOf, E.EmploymentEngagement) not in g

def test_le1_statistical_status_is_separate_from_real_world_work():
    g = graph(FILES[0])
    assert (E.LabourStatusObservation, RDFS.subClassOf, E.InformationContent) in g
    assert (E.labourStatusScheme, RDFS.range, E.LabourStatusClassification) in g
    assert (E.labourStatusClaim, RDFS.range, E.Proposition) in g

def test_le1_model_claims_do_not_automatically_imply_realised_employment():
    g = graph(FILES[1])
    for spec in (E.LabourSupplySpecification, E.LabourDemandSpecification, E.LabourMatchingSpecification):
        assert (spec, RDFS.subClassOf, E.InformationContent) in g
        assert (spec, RDFS.subClassOf, E.EmploymentEngagement) not in g
    assert (E.LabourTheoryApplication, OWL.disjointWith, E.LabourWorkActivity) in g

def test_le1_composition_import_chain_is_explicit():
    f,t,p = (graph(x) for x in FILES)
    assert (E.LabourWorkActivity, RDF.type, OWL.Class) in f
    assert (E.LabourSupplySpecification, RDF.type, OWL.Class) in t
    assert any(str(obj).endswith('labour-economics-theories') for obj in p.objects(None, OWL.imports))

def test_le1_no_universal_competitive_or_monopsony_axiom():
    g = graph(FILES[0]) + graph(FILES[1])
    for subj in (E.LabourMarketSetting, E.LabourSupplySpecification, E.LabourDemandSpecification):
        assert not list(g.objects(subj, OWL.equivalentClass))
        assert not list(g.objects(subj, OWL.disjointUnionOf))
