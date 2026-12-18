"""IO6: conditional competition-policy KG and non-entailment acceptance tests."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

E = Namespace('https://w3id.org/effo/')
BASE = Path(__file__).resolve().parents[3]
MOD = BASE / 'ontology/domains/industrial-organisation/industrial-organisation-competition-policy.ttl'
PREV = BASE / 'ontology/domains/industrial-organisation/industrial-organisation-vertical-platforms.ttl'

@pytest.fixture(scope='module')
def graph():
    return Graph().parse(MOD, format='turtle')

@pytest.fixture(scope='module')
def full_graph():
    g = Graph()
    for f in sorted((BASE/'ontology/domains/industrial-organisation').glob('*.ttl')):
        g.parse(f, format='turtle')
    return g

CLASSES = ('CompetitionPolicyInquiry','MergerTransactionSpecification','MergerEffectsAssessment',
 'CompetitionTheoryOfHarm','MergerEfficiencyAccount','CompetitionRemedySpecification',
 'RemedyEffectivenessAssessment','CompetitionRegulatoryAssessment',
 'CompetitionPolicyCounterfactual','RegulatoryRuleApplicabilityAssessment')
PROPS = ('competitionPolicyInquiryModel','competitionPolicyInquiryMarket','competitionPolicyInquiryEvidence','competitionPolicyInquiryTheory','competitionPolicyInquiryClaim',
 'mergerTransactionSpecificationParty','mergerTransactionSpecificationContext','mergerTransactionSpecificationClaim','mergerEffectsAssessmentAssessmentTransaction',
 'mergerEffectsAssessmentAssessmentMarket','mergerEffectsAssessmentAssessmentModel','mergerEffectsAssessmentAssessmentTheory',
 'mergerEffectsAssessmentAssessmentClaim','competitionTheoryOfHarmModel','competitionTheoryOfHarmConstraint','competitionTheoryOfHarmClaim','competitionTheoryOfHarmEvidence',
 'mergerEfficiencyAccountTransaction','mergerEfficiencyAccountClaim','mergerEfficiencyAccountEvidence','competitionRemedySpecificationAddresses',
 'competitionRemedySpecificationTransaction','competitionRemedySpecificationClaim','competitionRemedySpecificationEvaluation','remedyEffectivenessAssessmentEvaluationClaim',
 'remedyEffectivenessAssessmentEvaluationEvidence','competitionRegulatoryAssessmentInquiry','competitionRegulatoryAssessmentRuleAssessment',
 'competitionRegulatoryAssessmentConclusion','competitionRegulatoryAssessmentEvidence','competitionPolicyCounterfactualModel',
 'competitionPolicyCounterfactualClaim','competitionPolicyCounterfactualMarket','regulatoryRuleApplicabilityAssessmentLegalText',
 'regulatoryRuleApplicabilityAssessmentJurisdiction','regulatoryRuleApplicabilityAssessmentValidity','regulatoryRuleApplicabilityAssessmentClaim')

@pytest.mark.parametrize('name',CLASSES)
def test_class_registered_and_documented(graph,name):
    assert (E[name],RDF.type,OWL.Class) in graph
    assert list(graph.objects(E[name],RDFS.subClassOf))
    assert list(graph.objects(E[name],RDFS.label))
    assert list(graph.objects(E[name],RDFS.comment))

@pytest.mark.parametrize('name',PROPS)
def test_property_registered_and_documented(graph,name):
    assert (E[name],RDF.type,OWL.ObjectProperty) in graph
    assert len(list(graph.objects(E[name],RDFS.domain)))==1
    assert len(list(graph.objects(E[name],RDFS.range)))==1
    assert list(graph.objects(E[name],RDFS.label))
    assert list(graph.objects(E[name],RDFS.comment))


def test_exact_new_inventory(graph):
    assert {str(x).split('/')[-1] for x in graph.subjects(RDF.type,OWL.Class)}==set(CLASSES)
    assert {str(x).split('/')[-1] for x in graph.subjects(RDF.type,OWL.ObjectProperty)}==set(PROPS)
    assert not list(graph.subjects(RDF.type,OWL.DatatypeProperty))


def test_single_previous_import(graph):
    ontology=URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-competition-policy')
    assert set(graph.objects(ontology,OWL.imports))=={
      URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-vertical-platforms')}
    assert PREV.is_file()


def test_no_global_mandates_or_claim_promotion(graph):
    for forbidden in [OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom,
                      OWL.hasKey, OWL.sameAs, OWL.differentFrom]:
        assert not list(graph.triples((None,forbidden,None)))
    for pred in [OWL.FunctionalProperty, OWL.InverseFunctionalProperty,
                 OWL.TransitiveProperty, OWL.SymmetricProperty]:
        assert not list(graph.subjects(RDF.type,pred))
    # A regulatory assertion must not be globally typed as a legal finding.
    assert (E.CompetitionRegulatoryAssessment,RDFS.subClassOf,E.LegalEnforceabilityAssessment) not in graph


def test_harm_is_a_theory_not_a_fact(graph):
    assert (E.CompetitionTheoryOfHarm,RDFS.subClassOf,E.IndustrialConductAccount) in graph
    assert (E.MergerEfficiencyAccount,RDFS.subClassOf,E.IndustrialConductAccount) in graph
    assert (E.CompetitionPolicyInquiry,RDFS.subClassOf,E.IndustrialOrganisationInquiry) in graph


def test_upstream_terms_are_reused(full_graph):
    for name in ('IndustrialOrganisationInquiry','IndustrialConductAccount',
                 'MarketScopeAssessment','CompetitiveConstraintAssessment'):
        assert (E[name],RDF.type,OWL.Class) in full_graph


def test_rule_scope_time_and_jurisdiction_are_separable(graph):
    for prop,ran in [('regulatoryRuleApplicabilityAssessmentLegalText','LegalRuleText'),
                     ('regulatoryRuleApplicabilityAssessmentJurisdiction','Jurisdiction'),
                     ('regulatoryRuleApplicabilityAssessmentValidity','TemporalContext')]:
        assert (E[prop],RDFS.range,E[ran]) in graph
    assert (E.competitionRegulatoryAssessmentRuleAssessment,RDFS.range,E.RegulatoryRuleApplicabilityAssessment) in graph


def test_unfamiliar_merger_can_support_competing_theories_and_remedies(full_graph):
    q=Graph()
    new=Namespace('https://example.org/io6-unseen/')
    q.add((new.deal,RDF.type,E.MergerTransactionSpecification))
    q.add((new.inquiry,RDF.type,E.CompetitionPolicyInquiry))
    q.add((new.inquiry,E.competitionPolicyInquiryTheory,new.hypothesisA))
    q.add((new.inquiry,E.competitionPolicyInquiryTheory,new.hypothesisB))
    q.add((new.hypothesisA,RDF.type,E.CompetitionTheoryOfHarm))
    q.add((new.hypothesisB,RDF.type,E.CompetitionTheoryOfHarm))
    q.add((new.remedy1,RDF.type,E.CompetitionRemedySpecification))
    q.add((new.remedy2,RDF.type,E.CompetitionRemedySpecification))
    q.add((new.remedy1,E.competitionRemedySpecificationAddresses,new.hypothesisA))
    q.add((new.remedy2,E.competitionRemedySpecificationAddresses,new.hypothesisB))
    q.add((new.deal,E.mergerTransactionSpecificationParty,new.platform))
    q.add((new.inquiry,E.competitionPolicyInquiryMarket,new.marketScopeA))
    q.add((new.inquiry,E.competitionPolicyInquiryMarket,new.marketScopeB))
    assert len(set(q.objects(new.inquiry,E.competitionPolicyInquiryTheory)))==2
    assert len(set(q.objects(new.inquiry,E.competitionPolicyInquiryMarket)))==2
    assert len(set(q.subjects(E.competitionRemedySpecificationAddresses,None)))==2
    assert not list(q.triples((new.platform,RDF.type,E.Firm)))
    assert not list(q.triples((new.deal,RDF.type,E.LegalRule)))
    assert not list(q.triples((new.hypothesisA,OWL.sameAs,new.hypothesisB)))


def test_competing_eu_uk_legal_versions_can_coexist():
    g=Graph(); x=Namespace('https://example.org/io6-versions/')
    for rule,jur,time in ((x.UKRule,x.UK,x.September2026),(x.EURule,x.EU,x.January2027)):
        assessment=URIRef(str(rule)+'-assessment')
        g.add((assessment,RDF.type,E.RegulatoryRuleApplicabilityAssessment))
        g.add((assessment,E.regulatoryRuleApplicabilityAssessmentLegalText,rule))
        g.add((assessment,E.regulatoryRuleApplicabilityAssessmentJurisdiction,jur))
        g.add((assessment,E.regulatoryRuleApplicabilityAssessmentValidity,time))
    assert len(list(g.subjects(RDF.type,E.RegulatoryRuleApplicabilityAssessment)))==2
    assert len(set(g.objects(None,E.regulatoryRuleApplicabilityAssessmentJurisdiction)))==2
    assert not list(g.triples((None,E.competitionRegulatoryAssessmentConclusion,None)))


def test_independent_harm_efficiency_remedy_outcomes():
    g=Graph(); x=Namespace('https://example.org/io6-outcomes/')
    for term,typ in [(x.harm,E.CompetitionTheoryOfHarm),(x.efficiency,E.MergerEfficiencyAccount),
                     (x.remedy,E.CompetitionRemedySpecification),
                     (x.evaluation,E.RemedyEffectivenessAssessment)]:
        g.add((term,RDF.type,typ))
    g.add((x.remedy,E.competitionRemedySpecificationAddresses,x.harm))
    g.add((x.remedy,E.competitionRemedySpecificationEvaluation,x.evaluation))
    g.add((x.efficiency,E.mergerEfficiencyAccountClaim,x.unverifiedBenefit))
    assert (x.harm,RDF.type,E.CompetitionTheoryOfHarm) in g
    assert (x.efficiency,E.mergerEfficiencyAccountClaim,x.unverifiedBenefit) in g
    assert not list(g.triples((x.remedy,E.competitionRegulatoryAssessmentConclusion,None)))
    assert not list(g.triples((x.evaluation,E.assessmentConclusion,None)))
