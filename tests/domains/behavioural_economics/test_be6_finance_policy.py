from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

E = Namespace("https://w3id.org/effo/")
BASE = "https://w3id.org/effo/ontology/domains/"
ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / "ontology/domains/behavioural-economics"
F = FOLDER / "behavioural-economics-finance-policy.ttl"
PREV = ["behavioural-economics-foundations.ttl", "behavioural-economics-choice.ttl", "behavioural-economics-cognition-beliefs.ttl", "behavioural-economics-time-learning.ttl", "behavioural-economics-social-strategic.ttl"]

@pytest.fixture(scope="module")
def g():
    return Graph().parse(F, format="turtle")

@pytest.fixture(scope="module")
def modules():
    graph = Graph()
    for item in PREV:
        assert (FOLDER/item).exists(), f"Missing BE prerequisite: {item}"
        graph.parse(FOLDER/item, format="turtle")
    graph.parse(F, format="turtle")
    return graph

def test_file_present():
    assert F.is_file()

@pytest.mark.parametrize("item", PREV)
def test_be_dependency_present(item):
    assert (FOLDER/item).is_file()

def test_ontology_identity(g):
    assert (URIRef(BASE+"behavioural-economics-finance-policy"), RDF.type, OWL.Ontology) in g

def test_versions(g):
    ontology=URIRef(BASE+"behavioural-economics-finance-policy")
    assert (ontology, OWL.versionIRI, URIRef(BASE+"behavioural-economics-finance-policy/0.1.0-alpha.2")) in g

@pytest.mark.parametrize("iri", [
    "behavioural-economics-social-strategic", "asset-pricing-payoffs", "corporate-finance-allocation", "banking-intermediation", "financial-institutions-regulation/institutional-functions"
])
def test_integration_imports(g,iri):
    assert (URIRef(BASE+"behavioural-economics-finance-policy"), OWL.imports, URIRef(BASE+iri)) in g

def test_fir_dependency_resolves_to_local_ontology(g):
    """Regression: BE6 must import FIR1 by its declared, not shortened, IRI."""
    canonical = URIRef(BASE + "financial-institutions-regulation/institutional-functions")
    target = ROOT / "ontology/domains/financial-institutions-regulation/institutional-functions.ttl"
    assert target.is_file(), f"Missing FIR1 source: {target}"
    firmodule = Graph().parse(target, format="turtle")
    assert (canonical, RDF.type, OWL.Ontology) in firmodule
    assert (URIRef(BASE + "behavioural-economics-finance-policy"), OWL.imports, canonical) in g
    assert (URIRef(BASE + "behavioural-economics-finance-policy"), OWL.imports,
            URIRef(BASE + "institutional-functions")) not in g


def test_declared_counts(g):
    assert len(set(g.subjects(RDF.type,OWL.Class)))==11
    assert len(set(g.subjects(RDF.type,OWL.ObjectProperty)))==38
    assert len(set(g.subjects(RDF.type,OWL.DatatypeProperty)))==0

@pytest.mark.parametrize("name,parent", [
    ("BehaviouralFinancialDecisionAccount","BehaviouralExplanationRecord"),
    ("BehaviouralMarketMechanismAccount","BehaviouralExplanationRecord"),
    ("InvestorBehaviourAccount","BehaviouralFinancialDecisionAccount"),
    ("HouseholdFinancialDecisionAccount","BehaviouralFinancialDecisionAccount"),
    ("OrganisationalDecisionAccount","BehaviouralFinancialDecisionAccount"),
    ("FinancialDecisionEnvironment","ChoiceEnvironmentSpecification"),
    ("InstitutionalBehaviourAccount","BehaviouralExplanationRecord"),
    ("BehaviouralInterventionSpecification","InformationContent"),
    ("InterventionEvaluationRecord","InformationContent"),
    ("ConsumerOutcomeAssessment","InformationContent"),
    ("FinancialBehaviourModelComparison","BehaviouralModelComparison"),
])
def test_parent(g,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in g

@pytest.mark.parametrize("name,domain,target", [
    ("financialDecisionObservation","BehaviouralFinancialDecisionAccount","ObservedChoiceRecord"),
    ("marketAccountAlternative","BehaviouralMarketMechanismAccount","EconomicMechanismRecord"),
    ("investorAccountDecision","InvestorBehaviourAccount","DecisionSituation"),
    ("householdAccountChoice","HouseholdFinancialDecisionAccount","DecisionSituation"),
    ("organisationalAccountModel","OrganisationalDecisionAccount","ModelSpecification"),
    ("financialEnvironmentPresentation","FinancialDecisionEnvironment","Proposition"),
    ("institutionalBehaviourRule","InstitutionalBehaviourAccount","InstitutionalRule"),
    ("interventionTargetSituation","BehaviouralInterventionSpecification","DecisionSituation"),
    ("interventionObjective","BehaviouralInterventionSpecification","Proposition"),
    ("evaluationIntervention","InterventionEvaluationRecord","BehaviouralInterventionSpecification"),
    ("evaluationComparator","InterventionEvaluationRecord","Proposition"),
    ("consumerOutcomeEvidence","ConsumerOutcomeAssessment","EvidenceItem"),
    ("regulatoryAssessmentRule","RegulatoryApplicabilityAssessment","InstitutionalRule"),
    ("financeComparisonAccount","FinancialBehaviourModelComparison","BehaviouralExplanationRecord"),
])
def test_property_signature(g,name,domain,target):
    if name == "regulatoryAssessmentRule":
        g = Graph().parse(ROOT / "ontology/core/rights-obligations.ttl", format="turtle")
    assert (E[name], RDF.type,OWL.ObjectProperty) in g
    assert (E[name],RDFS.domain,E[domain]) in g
    assert (E[name],RDFS.range,E[target]) in g

def test_class_terms_not_redeclared_from_be1_to_be5(modules,g):
    older=Graph()
    for filename in PREV: older.parse(FOLDER/filename,format="turtle")
    assert not (set(older.subjects(RDF.type, OWL.Class)) & set(g.subjects(RDF.type, OWL.Class)))
    assert not (set(older.subjects(RDF.type, OWL.ObjectProperty)) & set(g.subjects(RDF.type, OWL.ObjectProperty)))

def test_source_qualification(g):
    ontology=URIRef(BASE+"behavioural-economics-finance-policy")
    refs={str(v) for v in g.objects(ontology,RDFS.seeAlso)}
    assert any("fg22-5.pdf" in x for x in refs)
    assert any("oecd.org" in x for x in refs)

@pytest.mark.parametrize("predicate", ["financialDecisionClaim","marketAccountClaim","interventionObjective","interventionEvaluationClaim","consumerOutcomeClaim","regulatoryAssessmentClaim"])
def test_claims_remain_propositions(g,predicate):
    if predicate == "regulatoryAssessmentClaim":
        g = Graph().parse(ROOT / "ontology/core/rights-obligations.ttl", format="turtle")
    assert (E[predicate],RDFS.range,E.Proposition) in g

@pytest.mark.parametrize("not_inferred", ["RegulatoryViolation","ProvenMarketInefficiency","ConfirmedBehaviouralBias","InterventionSuccess","WelfareImprovement"])
def test_no_asserted_shortcuts(g,not_inferred):
    assert not list(g.triples((None,RDFS.subClassOf,E[not_inferred])))
    assert not list(g.triples((None,RDFS.range,E[not_inferred])))

def test_no_unconditional_reasoning_shortcuts(g):
    assert not list(g.triples((None,OWL.propertyChainAxiom,None)))
    assert not list(g.triples((None,OWL.equivalentClass,None)))
    assert not list(g.triples((None,OWL.hasValue,None)))

def test_disjoint_design_vs_observation(g):
    assert (E.BehaviouralInterventionSpecification,OWL.disjointWith,E.ObservedChoiceRecord) in g

def test_disjoint_evaluation_vs_intervention(g):
    assert (E.InterventionEvaluationRecord,OWL.disjointWith,E.BehaviouralInterventionSpecification) in g

def test_unseen_financial_theories_can_coexist(modules):
    ex=Namespace("https://example.org/be6-test/")
    instances=Graph()
    instances.add((ex.newExplanation,RDF.type,E.BehaviouralMarketMechanismAccount))
    instances.add((ex.otherExplanation,RDF.type,E.BehaviouralMarketMechanismAccount))
    instances.add((ex.newExplanation,E.marketAccountAlternative,ex.otherExplanation))
    instances.add((ex.newExplanation,E.marketAccountClaim,ex.claimA))
    instances.add((ex.otherExplanation,E.marketAccountClaim,ex.claimB))
    assert ex.claimA != ex.claimB
    assert (ex.newExplanation,E.marketAccountAlternative,ex.otherExplanation) in instances
    # Describing two candidate accounts never asserts the observed outcome or a winner.
    assert not list(instances.triples((ex.claimA,RDF.type,None)))
    assert not list(instances.triples((ex.claimB,RDF.type,None)))

def test_unknown_policy_intervention_stays_hypothesis(modules):
    ex=Namespace("https://example.org/be6-test/")
    instance=Graph()
    instance.add((ex.interventionX,RDF.type,E.BehaviouralInterventionSpecification))
    instance.add((ex.interventionX,E.interventionObjective,ex.objective))
    instance.add((ex.evaluationX,RDF.type,E.InterventionEvaluationRecord))
    instance.add((ex.evaluationX,E.evaluationIntervention,ex.interventionX))
    instance.add((ex.evaluationX,E.interventionEvaluationClaim,ex.resultClaim))
    assert (ex.evaluationX,E.interventionEvaluationClaim,ex.resultClaim) in instance
    assert not list(instance.triples((ex.interventionX,E.interventionEvaluationClaim,None)))
    assert not list(instance.triples((ex.resultClaim,RDF.type,None)))

def test_knowledge_graph_provenance_and_context(modules):
    ex=Namespace("https://example.org/be6-test/")
    kg=Graph()
    kg.add((ex.householdA,RDF.type,E.HouseholdFinancialDecisionAccount))
    kg.add((ex.householdA,E.financialDecisionSource,ex.reportVersion))
    kg.add((ex.householdA,E.financialDecisionClaim,ex.behaviourClaim))
    kg.add((ex.environmentA,RDF.type,E.FinancialDecisionEnvironment))
    kg.add((ex.environmentA,E.financialEnvironmentContext,ex.context2027))
    assert len(kg)==5
    assert (ex.householdA,E.financialDecisionSource,ex.reportVersion) in kg
    assert (ex.environmentA,E.financialEnvironmentContext,ex.context2027) in kg
