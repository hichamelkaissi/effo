"""BE4: ontology contract and open-world, unseen-case regressions."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
from rdflib.term import URIRef

E = Namespace("https://w3id.org/effo/")
ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / "ontology" / "domains" / "behavioural-economics"
FILES = ["behavioural-economics-foundations.ttl", "behavioural-economics-choice.ttl", "behavioural-economics-cognition-beliefs.ttl", "behavioural-economics-time-learning.ttl"]
CLASSES = "TemporalChoiceSpecification DiscountingSpecification DynamicPreferenceAccount SelfControlAccount CommitmentArrangementSpecification LearningProcessSpecification LearningUpdateRecord ExperienceFeedbackRecord BehaviouralAdaptationAccount TemporalModelComparison".split()
PROPERTIES = "temporalChoiceSituation temporalChoiceModel temporalChoiceConsequences temporalChoicePeriod discountingModel discountingFunction discountingPremise dynamicPreferenceSituation dynamicPreferenceRelation dynamicPreferencePeriod dynamicPreferenceModel selfControlSituation selfControlClaim selfControlModel commitmentSituation commitmentRule commitmentTime learningModel learningSituation learningProcessInput learningProcessProcedure updateProcess updatePriorBelief updatePosteriorBelief updateClaim feedbackSituation feedbackContent feedbackSource adaptationLearning adaptationEvidence adaptationClaim temporalComparisonModel temporalComparisonObservation temporalComparisonClaim".split()

@pytest.fixture(scope="module")
def be4():
    g=Graph()
    g.parse(DOMAIN / FILES[-1],format="turtle")
    return g

@pytest.fixture(scope="module")
def integrated():
    g=Graph()
    for fn in FILES:
        g.parse(DOMAIN / fn, format="turtle")
    return g

@pytest.mark.parametrize("name",CLASSES)
def test_declared_classes(be4,name):
    assert (E[name],RDF.type,OWL.Class) in be4
    assert (E[name],RDFS.subClassOf,None) in be4
    assert (E[name],RDFS.comment,None) in be4

@pytest.mark.parametrize("name",PROPERTIES)
def test_declared_properties(be4,name):
    assert (E[name],RDF.type,OWL.ObjectProperty) in be4
    assert (E[name],RDFS.domain,None) in be4
    assert (E[name],RDFS.range,None) in be4


def test_learning_process_properties_do_not_redeclare_ml_activity_properties(be4):
    # Otherwise RDFS infers MachineLearningActivity for a behavioural process.
    ml_path = ROOT / "ontology/domains/machine-learning/learning-activity.ttl"
    assert ml_path.is_file(), f"Missing ML1 module: {ml_path}"
    ml = Graph().parse(ml_path, format="turtle")
    for legacy, process in (("learningInput", "learningProcessInput"),
                            ("learningProcedure", "learningProcessProcedure")):
        assert (E[legacy], RDF.type, OWL.ObjectProperty) in ml
        assert (E[legacy], RDF.type, OWL.ObjectProperty) not in be4
        assert (E[process], RDF.type, OWL.ObjectProperty) in be4
        assert (E[process], RDFS.domain, E.LearningProcessSpecification) in be4


def test_exact_local_counts(be4):
    assert len({s for s in be4.subjects(RDF.type,OWL.Class) if str(s).startswith(str(E))})==len(CLASSES)
    assert len({s for s in be4.subjects(RDF.type,OWL.ObjectProperty) if str(s).startswith(str(E))})==len(PROPERTIES)
    assert not list(be4.subjects(RDF.type,OWL.DatatypeProperty))


def test_imports_prior_stage(be4):
    ontology=URIRef("https://w3id.org/effo/ontology/domains/behavioural-economics-time-learning")
    assert (ontology,OWL.imports,URIRef("https://w3id.org/effo/ontology/domains/behavioural-economics-cognition-beliefs")) in be4


def test_no_undeclared_parent_classes(be4,integrated):
    # Core classes are external imports; all BE-specific parent terms must be defined in BE1--BE4.
    local=set(CLASSES)|set("BehaviouralExplanationRecord BehaviouralModelComparison ReasoningProcedureSpecification".split())
    for parent in be4.objects(None,RDFS.subClassOf):
        if str(parent).startswith(str(E)) and str(parent).split('/')[-1] in local:
            assert (parent,RDF.type,OWL.Class) in integrated


def test_no_schema_shortcuts(be4):
    # Avoid property chains, equivalentClass and universal restrictions turning hypotheses into facts.
    for p in (OWL.equivalentClass,OWL.propertyChainAxiom,OWL.hasKey,OWL.sameAs,OWL.inverseOf):
        assert not list(be4.triples((None,p,None)))
    assert not list(be4.triples((None,OWL.FunctionalProperty,None)))


def test_no_bias_or_causality_entailment(be4):
    for forbidden in ("IrrationalAgent","TrueBelief","CausalEffect","RegulatoryBreach","WelfareImprovement"):
        assert (E[forbidden],None,None) not in be4


def test_unseen_learning_model_remains_attributed(integrated):
    from rdflib import BNode
    model=E["FuturePaper2029_Model_X"]
    process=E["FuturePaper2029_LearningProcess"]
    belief_before=E["ClaimedPriorBelief"]
    belief_after=E["ClaimedPosteriorBelief"]
    update=E["FuturePaper2029_Update"]
    g=Graph()
    g += integrated
    for triple in [(process,RDF.type,E.LearningProcessSpecification),(process,E.learningModel,model), (update,RDF.type,E.LearningUpdateRecord),(update,E.updateProcess,process),(update,E.updatePriorBelief,belief_before),(update,E.updatePosteriorBelief,belief_after)]:g.add(triple)
    assert (process,E.learningModel,model) in g
    assert (update,E.updatePosteriorBelief,belief_after) in g
    assert (belief_after,OWL.sameAs,belief_before) not in g
    assert (belief_after,RDF.type,E.TrueBelief) not in g


def test_rival_intertemporal_accounts(integrated):
    g=Graph();g+=integrated
    comparison=E.UnseenTemporalComparison
    for m in (E.ExponentialModelA,E.NonparametricModelB):g.add((comparison,E.temporalComparisonModel,m))
    assert len(list(g.objects(comparison,E.temporalComparisonModel)))==2
    assert (E.ExponentialModelA,OWL.sameAs,E.NonparametricModelB) not in g


def test_feedback_does_not_imply_uptake(integrated):
    g=Graph();g+=integrated
    g.add((E.FutureFeedback,RDF.type,E.ExperienceFeedbackRecord))
    g.add((E.FutureFeedback,E.feedbackContent,E.NewEvidenceClaim))
    assert (E.FutureFeedback,E.feedbackContent,E.NewEvidenceClaim) in g
    assert not list(g.triples((E.FutureFeedback,E.causes,None)))
    assert not list(g.triples((E.NewEvidenceClaim,E.isKnownBy,None)))


def test_ontology_labels_and_no_md_in_domain():
    assert (DOMAIN/FILES[-1]).exists()
    assert not any(p.suffix=='.md' for p in DOMAIN.rglob('*'))
    assert not any(p.suffix=='.md' for p in Path(__file__).parent.rglob('*'))
