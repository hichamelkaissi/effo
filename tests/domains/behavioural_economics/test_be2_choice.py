"""BE2: theory-neutral decision representations and unseen-case safeguards."""
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

E = Namespace("https://w3id.org/effo/")
ROOT = Path(__file__).resolve().parents[3]
BE1 = ROOT / "ontology/domains/behavioural-economics/behavioural-economics-foundations.ttl"
BE2 = ROOT / "ontology/domains/behavioural-economics/behavioural-economics-choice.ttl"

@pytest.fixture(scope="module")
def graph():
    g = Graph()
    g.parse(BE1, format="turtle")
    g.parse(BE2, format="turtle")
    return g

CLASSES = {
    "BehaviouralChoiceTheorySpecification": "ModelSpecification",
    "ChoiceEvaluationSpecification": "InformationContent",
    "ReferencePointSpecification": "InformationContent",
    "ReferenceDependentEvaluation": "ChoiceEvaluationSpecification",
    "ProbabilityTransformationSpecification": "InformationContent",
    "ChoiceFrameSpecification": "ChoiceEnvironmentSpecification",
    "ChoicePredictionRecord": "InformationContent",
    "ChoiceTheoryComparison": "BehaviouralModelComparison",
}

PROPERTIES = {
    "evaluationTheory": ("ChoiceEvaluationSpecification", "ModelSpecification"),
    "evaluationSituation": ("ChoiceEvaluationSpecification", "DecisionSituation"),
    "evaluatedAlternative": ("ChoiceEvaluationSpecification", "DecisionAlternative"),
    "evaluationClaim": ("ChoiceEvaluationSpecification", "Proposition"),
    "evaluationReferencePoint": ("ReferenceDependentEvaluation", "ReferencePointSpecification"),
    "referencePointContext": ("ReferencePointSpecification", "Context"),
    "referencePointClaim": ("ReferencePointSpecification", "Proposition"),
    "theoryProbabilityTransformation": ("BehaviouralChoiceTheorySpecification", "ProbabilityTransformationSpecification"),
    "probabilityTransformationFunction": ("ProbabilityTransformationSpecification", "MathematicalFunction"),
    "probabilityTransformationClaim": ("ProbabilityTransformationSpecification", "Proposition"),
    "frameAlternative": ("ChoiceFrameSpecification", "DecisionAlternative"),
    "frameDescription": ("ChoiceFrameSpecification", "Proposition"),
    "predictionTheory": ("ChoicePredictionRecord", "ModelSpecification"),
    "predictionSituation": ("ChoicePredictionRecord", "DecisionSituation"),
    "predictionAlternative": ("ChoicePredictionRecord", "DecisionAlternative"),
    "predictionPremise": ("ChoicePredictionRecord", "Proposition"),
    "predictionClaim": ("ChoicePredictionRecord", "Proposition"),
    "predictionFrame": ("ChoicePredictionRecord", "ChoiceFrameSpecification"),
    "comparedPrediction": ("ChoiceTheoryComparison", "ChoicePredictionRecord"),
}

def test_sources_exist():
    assert BE1.is_file() and BE2.is_file()

def test_document_identity_and_import(graph):
    ont = URIRef("https://w3id.org/effo/ontology/domains/behavioural-economics-choice")
    assert (ont, RDF.type, OWL.Ontology) in graph
    assert (ont, OWL.imports, URIRef("https://w3id.org/effo/ontology/domains/behavioural-economics-foundations")) in graph
    assert (ont, OWL.versionIRI, URIRef(str(ont) + "/0.1.0-alpha.1")) in graph

@pytest.mark.parametrize("name,parent", sorted(CLASSES.items()))
def test_class_hierarchy(graph, name, parent):
    assert (E[name], RDF.type, OWL.Class) in graph
    assert (E[name], RDFS.subClassOf, E[parent]) in graph

@pytest.mark.parametrize("name,pair", sorted(PROPERTIES.items()))
def test_properties(graph, name, pair):
    assert (E[name], RDF.type, OWL.ObjectProperty) in graph
    assert (E[name], RDFS.domain, E[pair[0]]) in graph
    assert (E[name], RDFS.range, E[pair[1]]) in graph

@pytest.mark.parametrize("name", sorted(CLASSES.keys()) + sorted(PROPERTIES.keys()))
def test_annotations_present(graph, name):
    assert any(graph.objects(E[name], RDFS.label))

@pytest.mark.parametrize("name", sorted(CLASSES.keys()))
def test_all_classes_documented(graph, name):
    assert any(graph.objects(E[name], RDFS.comment))

def test_only_expected_disjointness(graph):
    assert (E.ChoicePredictionRecord, OWL.disjointWith, E.ObservedChoiceRecord) in graph
    disjoint = list(graph.triples((None, OWL.disjointWith, None)))
    # BE1 has no disjointness statements; new extension adds just one.
    assert disjoint == [(E.ChoicePredictionRecord, OWL.disjointWith, E.ObservedChoiceRecord)]

def test_no_global_identity_or_causal_shortcuts(graph):
    dangerous = {OWL.equivalentClass, OWL.sameAs, OWL.propertyChainAxiom,
                 OWL.FunctionalProperty, OWL.InverseFunctionalProperty, OWL.hasKey}
    assert not any(p in dangerous for _, p, _ in graph)
    assert not any(o in {OWL.FunctionalProperty, OWL.InverseFunctionalProperty} for _, _, o in graph.triples((None, RDF.type, None)))

def test_unseen_model_and_disagreement_are_data_not_truth(graph):
    a = Namespace("urn:be2:unseen:")
    d = Graph()
    d += graph
    for t in [
        (a.newModel, RDF.type, E.BehaviouralChoiceTheorySpecification),
        (a.newCountermodel, RDF.type, E.BehaviouralChoiceTheorySpecification),
        (a.pred1, RDF.type, E.ChoicePredictionRecord),
        (a.pred2, RDF.type, E.ChoicePredictionRecord),
        (a.pred1, E.predictionTheory, a.newModel),
        (a.pred2, E.predictionTheory, a.newCountermodel),
        (a.pred1, E.predictionAlternative, a.optionA),
        (a.pred2, E.predictionAlternative, a.optionB),
        (a.comparison, E.comparedPrediction, a.pred1),
        (a.comparison, E.comparedPrediction, a.pred2),
        (a.observation, RDF.type, E.ObservedChoiceRecord),
    ]:
        d.add(t)
    assert len(list(d.objects(a.comparison, E.comparedPrediction))) == 2
    assert (a.pred1, RDF.type, E.ObservedChoiceRecord) not in d
    assert (a.pred2, RDF.type, E.ObservedChoiceRecord) not in d
    assert (a.observation, RDF.type, E.ChoicePredictionRecord) not in d
    assert (a.optionA, OWL.sameAs, a.optionB) not in d

def test_reference_dependence_does_not_force_loss_aversion(graph):
    a = Namespace("urn:be2:novel:")
    d = Graph()
    d += graph
    d.add((a.evaluation, RDF.type, E.ReferenceDependentEvaluation))
    d.add((a.evaluation, E.evaluationReferencePoint, a.referent))
    d.add((a.referent, RDF.type, E.ReferencePointSpecification))
    assert (a.evaluation, RDF.type, E.ObservedChoiceRecord) not in d
    assert (a.evaluation, RDF.type, E.CausalMechanismHypothesis) not in d

def test_no_import_of_remote_unresolved_ontology(graph):
    imports = set(graph.objects(None, OWL.imports))
    assert imports == {
        URIRef("https://w3id.org/effo/ontology/core/decisions"),
        URIRef("https://w3id.org/effo/ontology/domains/behavioural-economics-foundations"),
    }

def test_cross_module_superclass_paths(graph):
    # RDF property paths exercise actual ontology structures rather than
    # checking individual declarations only.
    for child, ancestor in [
        (E.ChoiceFrameSpecification, E.InformationContent),
        (E.ChoiceTheoryComparison, E.InformationContent),
        (E.ReferenceDependentEvaluation, E.InformationContent),
    ]:
        assert bool(graph.query(
            "ASK { ?child rdfs:subClassOf+ ?ancestor }",
            initBindings={"child": child, "ancestor": ancestor},
            initNs={"rdfs": RDFS},
        ))


def test_unknown_competing_theories_can_share_choice_context(graph):
    a = Namespace("urn:be2:future-paper:")
    d = Graph()
    d += graph
    for triple in [
        (a.proposedTheoryA, RDF.type, E.BehaviouralChoiceTheorySpecification),
        (a.proposedTheoryB, RDF.type, E.BehaviouralChoiceTheorySpecification),
        (a.predictionA, E.predictionTheory, a.proposedTheoryA),
        (a.predictionB, E.predictionTheory, a.proposedTheoryB),
        (a.predictionA, E.predictionSituation, a.choice),
        (a.predictionB, E.predictionSituation, a.choice),
        (a.predictionA, E.predictionAlternative, a.alternative1),
        (a.predictionB, E.predictionAlternative, a.alternative2),
        (a.predictionA, E.predictionPremise, a.disputedPremise),
        (a.study, E.comparedPrediction, a.predictionA),
        (a.study, E.comparedPrediction, a.predictionB),
    ]:
        d.add(triple)
    assert len(set(d.objects(a.study, E.comparedPrediction))) == 2
    assert len(set(d.objects(None, E.predictionSituation))) == 1
    assert not list(d.objects(a.disputedPremise, E.reviewStatus))
    assert (a.alternative1, OWL.sameAs, a.alternative2) not in d


def test_frame_does_not_entail_regulatory_finding(graph):
    a = Namespace("urn:be2:consumer:")
    d = Graph()
    d += graph
    d.add((a.frame, RDF.type, E.ChoiceFrameSpecification))
    d.add((a.frame, E.frameDescription, a.description))
    assert not list(d.objects(a.frame, E.mechanismClaim))
    assert not list(d.objects(a.frame, E.mechanismEvidence))
    assert not list(d.objects(a.frame, E.reviewStatus))
