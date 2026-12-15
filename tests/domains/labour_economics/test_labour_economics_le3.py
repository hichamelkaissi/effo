"""LE3 focused OWL vocabulary and structural reasoning contracts.
These checks are not a substitute for full EFFO import-closure / HermiT CI.
"""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

E = Namespace("https://w3id.org/effo/")
BASE = Path(__file__).resolve().parents[3] / "ontology" / "domains" / "labour-economics"
NAMES = ["labour-economics-search", "labour-economics-matching", "labour-economics-unemployment", "labour-economics-contracts", "labour-economics-bargaining", "labour-economics-le3"]

@pytest.fixture(scope="module")
def graphs():
    answer = {}
    for name in NAMES:
        g = Graph()
        g.parse(BASE / (name + ".ttl"), format="turtle")
        answer[name] = g
    return answer

def test_all_modules_parse_and_declared(graphs):
    for name, graph in graphs.items():
        iri = URIRef("https://w3id.org/effo/ontology/domains/" + name)
        assert (iri, RDF.type, OWL.Ontology) in graph
        assert any(graph.objects(iri, OWL.versionIRI))

def test_le3_composes_exact_existing_le2_and_new_modules(graphs):
    g = graphs['labour-economics-le3']
    iri = URIRef('https://w3id.org/effo/ontology/domains/labour-economics-le3')
    expected = {'labour-economics-le2'} | set(NAMES[:-1])
    assert {str(x).rsplit('/', 1)[-1] for x in g.objects(iri, OWL.imports)} == expected

def test_classes_and_properties_documented(graphs):
    for name in NAMES[:-1]:
        g = graphs[name]
        for kind in (OWL.Class, OWL.ObjectProperty):
            terms = list(g.subjects(RDF.type, kind))
            assert len(terms) >= 6
            assert all((term, RDFS.label, None) in g and (term, RDFS.comment, None) in g for term in terms)

def test_grounded_types_reuse_le1_or_effo_core(graphs):
    for name in NAMES[:-1]:
        g = graphs[name]
        for item in g.subjects(RDF.type, OWL.Class):
            assert any(g.objects(item, RDFS.subClassOf))
        for item in g.subjects(RDF.type, OWL.ObjectProperty):
            assert any(g.objects(item, RDFS.domain))
            assert any(g.objects(item, RDFS.range))

def test_structural_inference_property_chain(graphs):
    g = graphs['labour-economics-search']
    chain = g.value(E.searchMarket, OWL.propertyChainAxiom)
    assert chain is not None
    assert list(__import__('rdflib').collection.Collection(g, chain)) == [E.searchOpportunity, E.opportunityMarket]
    assert (E.searchMarket, RDFS.domain, E.LabourSearchEpisode) in g
    assert (E.searchMarket, RDFS.range, E.LabourMarketSetting) in g

def test_prospective_matching_does_not_imply_employment(graphs):
    g = graphs['labour-economics-matching']
    assert (E.LabourMatchCandidate, OWL.disjointWith, E.LabourEngagement) in g
    assert (E.LabourMatchingOutcomeRecord, OWL.disjointWith, E.LabourWorkActivity) in g
    assert (E.LabourMatchCandidate, RDFS.subClassOf, E.InformationContent) in g

def test_search_and_offer_not_realised_work(graphs):
    g = graphs['labour-economics-search']
    assert (E.JobOfferDescription, OWL.disjointWith, E.LabourWorkActivity) in g
    assert (E.LabourSearchOutcomeRecord, OWL.disjointWith, E.LabourWorkActivity) in g
    assert (E.searchOpportunity, RDFS.range, E.LabourOpportunity) in g

def test_unemployment_preserves_scheme_dependency(graphs):
    g = graphs['labour-economics-unemployment']
    assert (E.UnemploymentStatusAssessment, RDFS.subClassOf, E.LabourStatusObservation) in g
    assert (E.unemploymentStatusScheme, RDFS.range, E.LabourStatusClassification) in g
    assert not list(g.subjects(OWL.equivalentClass, E.UnemploymentStatusAssessment))

def test_contract_predictions_not_activities(graphs):
    g = graphs['labour-economics-contracts']
    assert (E.LabourContractDescription, OWL.disjointWith, E.LabourWorkActivity) in g
    assert (E.contractPerformanceEvidence, RDFS.range, E.EvidenceItem) in g
    assert (E.LabourContractDescription, RDFS.subClassOf, E.InformationContent) in g

def test_bargaining_multi_party_and_conditional(graphs):
    g = graphs['labour-economics-bargaining']
    assert (E.bargainingParticipant, RDFS.range, E.EconomicAgent) in g
    assert (E.bargainingModelClaim, RDFS.range, E.Proposition) in g
    assert (E.LabourBargainingModel, OWL.disjointWith, E.LabourWorkActivity) in g
    assert not list(g.objects(E.bargainingParticipant, RDF.type)) == [OWL.FunctionalProperty]

def test_no_accidental_universal_economic_assertions(graphs):
    for name in NAMES[:-1]:
        g=graphs[name]
        for bad in (OWL.FunctionalProperty, OWL.InverseFunctionalProperty, OWL.SymmetricProperty, OWL.TransitiveProperty):
            assert not list(g.subjects(RDF.type, bad))
        assert not list(g.subjects(RDF.type, OWL.AllDisjointClasses))
