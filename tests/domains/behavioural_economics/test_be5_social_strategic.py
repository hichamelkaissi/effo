from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

E = Namespace("https://w3id.org/effo/")
BASE = "https://w3id.org/effo/ontology/domains/"
ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / "ontology/domains/behavioural-economics"
F = FOLDER / "behavioural-economics-social-strategic.ttl"
PREV = ["behavioural-economics-foundations.ttl", "behavioural-economics-choice.ttl", "behavioural-economics-cognition-beliefs.ttl", "behavioural-economics-time-learning.ttl"]

@pytest.fixture(scope="module")
def g():
    graph = Graph()
    graph.parse(F, format="turtle")
    return graph

def test_source_exists():
    assert F.is_file()

@pytest.mark.parametrize("filename", PREV)
def test_previous_modules_present(filename):
    assert (FOLDER / filename).is_file(), f"Missing BE dependency: {filename}"

def test_owl_ontology_and_imports(g):
    subject = URIRef(BASE + "behavioural-economics-social-strategic")
    assert (subject, RDF.type, OWL.Ontology) in g
    assert (subject, OWL.imports, URIRef(BASE + "behavioural-economics-time-learning")) in g
    assert (subject, OWL.imports, URIRef(BASE + "game-theory")) in g

def test_class_and_property_counts(g):
    assert len(set(g.subjects(RDF.type, OWL.Class))) == 10
    assert len(set(g.subjects(RDF.type, OWL.ObjectProperty))) == 32
    assert len(set(g.subjects(RDF.type, OWL.DatatypeProperty))) == 0

@pytest.mark.parametrize("name,parent", [
    ("SocialPreferenceAccount","InformationContent"),
    ("SocialNormAccount","InformationContent"),
    ("ReciprocityAccount","BehaviouralExplanationRecord"),
    ("TrustInteractionAccount","BehaviouralExplanationRecord"),
    ("SocialIdentityAccount","InformationContent"),
    ("CollectiveActionAccount","BehaviouralExplanationRecord"),
    ("BehaviouralStrategicAccount","BehaviouralExplanationRecord"),
    ("SocialModelComparison","BehaviouralModelComparison"),
])
def test_parentage(g,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in g

@pytest.mark.parametrize("name,domain,range_", [
    ("socialPreferenceModel","SocialPreferenceAccount","ModelSpecification"),
    ("socialNormClaim","SocialNormAccount","Proposition"),
    ("reciprocitySituation","ReciprocityAccount","DecisionSituation"),
    ("trustBelief","TrustInteractionAccount","BeliefRecord"),
    ("strategicAccountGame","BehaviouralStrategicAccount","GameSpecification"),
    ("strategicAccountBelief","BehaviouralStrategicAccount","GameBeliefAttribution"),
    ("socialComparisonObservation","SocialModelComparison","SocialInteractionObservation"),
])
def test_property_contract(g,name,domain,range_):
    assert (E[name],RDF.type,OWL.ObjectProperty) in g
    assert (E[name],RDFS.domain,E[domain]) in g
    assert (E[name],RDFS.range,E[range_]) in g


def test_all_new_terms_annotated(g):
    terms = set(g.subjects(RDF.type,OWL.Class)) | set(g.subjects(RDF.type,OWL.ObjectProperty))
    assert all((s,RDFS.label,None) in g and (s,RDFS.comment,None) in g for s in terms)


def test_no_unwarranted_global_axioms(g):
    prohibited = {OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom, OWL.sameAs}
    assert not any(p in prohibited for _,p,_ in g)
    for property_ in set(g.subjects(RDF.type,OWL.ObjectProperty)):
        assert (property_, RDF.type, OWL.FunctionalProperty) not in g
        assert (property_, RDF.type, OWL.TransitiveProperty) not in g


def test_observation_explanation_separation(g):
    assert (E.SocialInteractionObservation, OWL.disjointWith,E.BehaviouralExplanationRecord) in g


def test_unseen_theories_as_data_not_new_schema(g):
    data=Graph()
    data.parse(F,format="turtle")
    a=E.unseenTheory2027
    b=E.unseenTheory2030
    obs=E.newInteraction
    for x in (a,b):
        data.add((x,RDF.type,E.BehaviouralStrategicAccount))
        data.add((x,E.strategicAccountClaim,E.newCandidateProposition))
    data.add((obs,RDF.type,E.SocialInteractionObservation))
    data.add((E.newComparison,RDF.type,E.SocialModelComparison))
    data.add((E.newComparison,E.socialComparisonAccount,a))
    data.add((E.newComparison,E.socialComparisonAccount,b))
    data.add((E.newComparison,E.socialComparisonObservation,obs))
    assert len(set(data.objects(E.newComparison,E.socialComparisonAccount))) == 2
    assert not list(data.triples((obs,RDF.type,E.TrustInteractionAccount)))
    assert not list(data.triples((obs,RDF.type,E.ReciprocityAccount)))


def test_existing_be_terms_not_redeclared(g):
    protected={"DecisionSituation","BeliefRecord","BehaviouralExplanationRecord","BehaviouralModelComparison","GameSpecification","GameBeliefAttribution","ModelSpecification","ObservedChoiceRecord"}
    assert not protected & {str(t).split("/")[-1] for t in g.subjects(RDF.type, OWL.Class)}


def test_registry_safe_turtle_roundtrip(g):
    copy=Graph(); copy.parse(data=g.serialize(format="turtle"),format="turtle")
    assert len(copy)==len(g)
