"""AFI1 self-contained unit tests: import-graph presence is checked structurally;
semantic tests use a minimal synthetic foundation, not a claim of complete closure."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

E = Namespace("https://w3id.org/effo/")
ONTO = URIRef("https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-foundations")
ROOT = Path(__file__).resolve().parents[3]
TTL = ROOT / "ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-foundations.ttl"
REGISTER = ROOT / "docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json"


def load():
    g = Graph()
    g.parse(TTL, format="turtle")
    return g


def test_afi1_ontology_metadata_and_imports():
    g = load()
    assert (ONTO, RDF.type, OWL.Ontology) in g
    assert (ONTO, OWL.versionIRI, migrated_version(ROOT, str(ONTO) + "/0.1.0-alpha.1")) in g
    assert (ONTO, OWL.imports, URIRef("https://w3id.org/effo/ontology/core/decisions")) in g
    assert (ONTO, OWL.imports, URIRef("https://w3id.org/effo/ontology/core/financial-instruments")) in g


def test_afi1_vocabulary_register_exactly_matches_file():
    g = load()
    m = json.loads(REGISTER.read_text())
    # Backward-compatible phase-local assertion under the cumulative AFI register.
    if "phase_history" in m:
        phase = m["phase_history"]["AFI1"]
        m = {"new_classes": phase["classes"],
             "new_object_properties": phase["object_properties"],
             "new_datatype_properties": phase["datatype_properties"]}
    for typ, key in ((OWL.Class, "new_classes"), (OWL.ObjectProperty, "new_object_properties"), (OWL.DatatypeProperty, "new_datatype_properties")):
        observed = sorted(str(s).removeprefix(str(E)) for s in g.subjects(RDF.type, typ) if str(s).startswith(str(E)))
        assert observed == m[key], (key, observed, m[key])


def test_afi1_property_domains_ranges_and_annotations():
    g = load()
    m = json.loads(REGISTER.read_text())
    # Backward-compatible phase-local assertion under the cumulative AFI register.
    if "phase_history" in m:
        phase = m["phase_history"]["AFI1"]
        m = {"new_classes": phase["classes"],
             "new_object_properties": phase["object_properties"],
             "new_datatype_properties": phase["datatype_properties"]}
    for name in m["new_classes"]:
        s=E[name]
        assert any(g.objects(s, RDFS.subClassOf)), name
        assert any(g.objects(s, RDFS.comment)), name
    for name in m["new_object_properties"]:
        s=E[name]
        assert len(list(g.objects(s,RDFS.domain))) == 1, name
        assert len(list(g.objects(s,RDFS.range))) == 1, name
        assert any(g.objects(s,RDFS.comment)), name


def test_afi1_assessment_is_not_a_world_level_insurance_contract():
    g = load()
    assert (E.InsuranceArrangementAccount, RDFS.subClassOf, E.InformationContent) in g
    assert (E.InsuranceRiskTransferAssessment, RDFS.subClassOf, E.EvidenceAssessment) in g
    assert (E.InsuranceCoverageSpecification, RDFS.subClassOf, E.InformationContent) in g
    assert (E.ActuarialValuationAssessment, RDFS.subClassOf, E.EvidenceAssessment) in g
    assert not list(g.triples((E.InsuranceArrangementAccount, OWL.equivalentClass, None)))


def test_afi1_open_world_multiple_models_no_forced_endorsement():
    g = load()
    assert (E.actuarialModelAccountAssumptions, RDFS.domain, E.ActuarialModelAccount) in g
    assert (E.actuarialAssumptionSetProposition, RDFS.range, E.Proposition) in g
    assert (E.insuranceRiskTransferAssessmentClaim, RDFS.range, E.Proposition) in g
    assert not list(g.triples((E.insuranceRiskTransferAssessmentClaim, RDF.type, OWL.FunctionalProperty)))


def test_afi1_rdf_roundtrip_and_no_replacement_of_core():
    g = load()
    h = Graph().parse(data=g.serialize(format="turtle"), format="turtle")
    assert len(h)==len(g)
    assert not list(g.triples((E.FinancialInstrument, RDF.type, OWL.Class)))
