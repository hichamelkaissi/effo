"""DE7: versioned schema, real RDFS entailment, adversarial and KG competency checks."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / 'ontology/domains/development-economics'
MODULE = DIR / 'development-economics-finance-trade-technology-sustainability.ttl'
PREVIOUS = [DIR / p for p in ['development-economics-foundations.ttl', 'development-economics-poverty-inequality.ttl', 'development-economics-theories-structural-change.ttl', 'development-economics-human-capital-health-demography.ttl', 'development-economics-rural-urban-migration.ttl', 'development-economics-institutions-history-geography.ttl']]
ONT = URIRef('https://w3id.org/effo/ontology/domains/development-economics-finance-trade-technology-sustainability')
UP = URIRef('https://w3id.org/effo/ontology/domains/development-economics-institutions-history-geography')
CLASSES = {'DevelopmentFinancingAssessment': 'DevelopmentDiagnosticAssessment', 'DevelopmentExternalExchangeAccount': 'DevelopmentSituationAccount', 'DevelopmentAssistanceAccount': 'InformationContent', 'DevelopmentTechnologyDiffusionAccount': 'DevelopmentPathwaySpecification', 'DevelopmentEnvironmentalConstraintAssessment': 'DevelopmentConstraintAssessment', 'DevelopmentSustainabilityTradeoffAssessment': 'DevelopmentOutcomeAssessment', 'DevelopmentExternalVulnerabilityAssessment': 'DevelopmentDiagnosticAssessment', 'DevelopmentExternalMechanismComparison': 'DevelopmentMechanismComparison'}
PROPERTIES = {'developmentFinancingAssessmentFinanceSubject': ('DevelopmentFinancingAssessment', 'Entity'), 'developmentFinancingAssessmentFinanceArrangement': ('DevelopmentFinancingAssessment', 'InternationalFundingArrangementDescription'), 'developmentFinancingAssessmentFinanceFiscalAccount': ('DevelopmentFinancingAssessment', 'PublicFinanceArrangementSpecification'), 'developmentFinancingAssessmentFinanceSupport': ('DevelopmentFinancingAssessment', 'ContingentFinancialSupportSpecification'), 'developmentFinancingAssessmentFinanceMeasurement': ('DevelopmentFinancingAssessment', 'EconomicMeasurementRecord'), 'developmentFinancingAssessmentFinanceConstraint': ('DevelopmentFinancingAssessment', 'DevelopmentConstraintAssessment'), 'developmentFinancingAssessmentFinanceClaim': ('DevelopmentFinancingAssessment', 'Proposition'), 'developmentFinancingAssessmentFinanceContext': ('DevelopmentFinancingAssessment', 'Context'), 'developmentExternalExchangeAccountStructure': ('DevelopmentExternalExchangeAccount', 'ProductionStructureDescription'), 'developmentExternalExchangeAccountComparison': ('DevelopmentExternalExchangeAccount', 'TradeProductionComparison'), 'developmentExternalExchangeAccountParticipant': ('DevelopmentExternalExchangeAccount', 'Entity'), 'developmentExternalExchangeAccountClaim': ('DevelopmentExternalExchangeAccount', 'Proposition'), 'developmentExternalExchangeAccountContext': ('DevelopmentExternalExchangeAccount', 'Context'), 'developmentAssistanceAccountProvider': ('DevelopmentAssistanceAccount', 'Entity'), 'developmentAssistanceAccountRecipient': ('DevelopmentAssistanceAccount', 'Entity'), 'developmentAssistanceAccountFinancing': ('DevelopmentAssistanceAccount', 'InformationContent'), 'developmentAssistanceAccountEligibilityRule': ('DevelopmentAssistanceAccount', 'InstitutionalRule'), 'developmentAssistanceAccountMeasure': ('DevelopmentAssistanceAccount', 'EconomicMeasurementRecord'), 'developmentAssistanceAccountClaim': ('DevelopmentAssistanceAccount', 'Proposition'), 'developmentAssistanceAccountSource': ('DevelopmentAssistanceAccount', 'SourceVersion'), 'developmentAssistanceAccountContext': ('DevelopmentAssistanceAccount', 'Context'), 'developmentTechnologyDiffusionAccountTechnology': ('DevelopmentTechnologyDiffusionAccount', 'InformationContent'), 'developmentTechnologyDiffusionAccountAdoption': ('DevelopmentTechnologyDiffusionAccount', 'TechnologyAdoptionAccount'), 'developmentTechnologyDiffusionAccountStructure': ('DevelopmentTechnologyDiffusionAccount', 'ProductionStructureDescription'), 'developmentTechnologyDiffusionAccountMechanism': ('DevelopmentTechnologyDiffusionAccount', 'EconomicMechanismRecord'), 'developmentTechnologyDiffusionAccountClaim': ('DevelopmentTechnologyDiffusionAccount', 'Proposition'), 'developmentTechnologyDiffusionAccountContext': ('DevelopmentTechnologyDiffusionAccount', 'Context'), 'developmentEnvironmentalConstraintAssessmentEnvironmentCondition': ('DevelopmentEnvironmentalConstraintAssessment', 'DevelopmentGeographicConditionAccount'), 'developmentEnvironmentalConstraintAssessmentEnvironmentExposure': ('DevelopmentEnvironmentalConstraintAssessment', 'Entity'), 'developmentEnvironmentalConstraintAssessmentEnvironmentMeasurement': ('DevelopmentEnvironmentalConstraintAssessment', 'EconomicMeasurementRecord'), 'developmentEnvironmentalConstraintAssessmentEnvironmentMechanism': ('DevelopmentEnvironmentalConstraintAssessment', 'EconomicMechanismRecord'), 'developmentEnvironmentalConstraintAssessmentEnvironmentClaim': ('DevelopmentEnvironmentalConstraintAssessment', 'Proposition'), 'developmentEnvironmentalConstraintAssessmentEnvironmentContext': ('DevelopmentEnvironmentalConstraintAssessment', 'Context'), 'developmentSustainabilityTradeoffAssessmentAlternative': ('DevelopmentSustainabilityTradeoffAssessment', 'InformationContent'), 'developmentSustainabilityTradeoffAssessmentCriterion': ('DevelopmentSustainabilityTradeoffAssessment', 'InformationContent'), 'developmentSustainabilityTradeoffAssessmentOutcome': ('DevelopmentSustainabilityTradeoffAssessment', 'DevelopmentOutcomeAssessment'), 'developmentSustainabilityTradeoffAssessmentClaim': ('DevelopmentSustainabilityTradeoffAssessment', 'Proposition'), 'developmentSustainabilityTradeoffAssessmentContext': ('DevelopmentSustainabilityTradeoffAssessment', 'Context'), 'developmentExternalVulnerabilityAssessmentAccount': ('DevelopmentExternalVulnerabilityAssessment', 'InformationContent'), 'developmentExternalVulnerabilityAssessmentEvidence': ('DevelopmentExternalVulnerabilityAssessment', 'EvidenceItem'), 'developmentExternalVulnerabilityAssessmentModel': ('DevelopmentExternalVulnerabilityAssessment', 'ModelSpecification'), 'developmentExternalVulnerabilityAssessmentClaim': ('DevelopmentExternalVulnerabilityAssessment', 'Proposition'), 'developmentExternalVulnerabilityAssessmentContext': ('DevelopmentExternalVulnerabilityAssessment', 'Context'), 'developmentExternalMechanismComparisonCandidate': ('DevelopmentExternalMechanismComparison', 'InformationContent'), 'developmentExternalMechanismComparisonEvidence': ('DevelopmentExternalMechanismComparison', 'EvidenceItem'), 'developmentExternalMechanismComparisonContext': ('DevelopmentExternalMechanismComparison', 'Context'), 'developmentExternalMechanismComparisonClaim': ('DevelopmentExternalMechanismComparison', 'Proposition')}

@pytest.fixture(scope='module')
def graph():
    assert MODULE.is_file()
    return Graph().parse(MODULE, format='turtle')

@pytest.fixture(scope='module')
def previous():
    return [Graph().parse(p, format='turtle') for p in PREVIOUS]

def signature(g, kind):
    return {subject for subject in g.subjects(RDF.type, kind) if str(subject).startswith(str(E))}

def rdfs_step(g):
    """Minimal, explicit RDFS domain/range/subclass materialisation for positive tests.
    Not an OWL reasoner and not a validation of empirical propositions.
    """
    closure = Graph(); closure += g
    while True:
        additions = set()
        for prop, _, cls in closure.triples((None, RDFS.domain, None)):
            for subject, _, _ in closure.triples((None, prop, None)):
                additions.add((subject, RDF.type, cls))
        for prop, _, cls in closure.triples((None, RDFS.range, None)):
            for _, _, obj in closure.triples((None, prop, None)):
                if isinstance(obj, URIRef): additions.add((obj, RDF.type, cls))
        for subject, _, cls in closure.triples((None, RDF.type, None)):
            for superclass in closure.objects(cls, RDFS.subClassOf):
                additions.add((subject, RDF.type, superclass))
        missing = additions.difference(closure)
        if not missing: break
        for triple in missing: closure.add(triple)
    return closure

def test_ontology_identity_version_import(graph, previous):
    assert (ONT, RDF.type, OWL.Ontology) in graph
    assert (ONT, OWL.versionIRI, migrated_version(ROOT, str(ONT)+'/0.1.0-alpha.1')) in graph
    assert (ONT, OWL.imports, UP) in graph
    assert (UP, RDF.type, OWL.Ontology) in previous[-1]
    assert list(graph.subjects(RDF.type, OWL.Ontology)) == [ONT]

@pytest.mark.parametrize('name,parent', sorted(CLASSES.items()))
def test_class_contract(graph, name, parent):
    term = E[name]
    assert (term, RDF.type, OWL.Class) in graph
    assert list(graph.objects(term, RDFS.subClassOf)) == [E[parent]]
    assert len(list(graph.objects(term, RDFS.label))) == 1
    assert len(list(graph.objects(term, RDFS.comment))) == 1

@pytest.mark.parametrize('name,pair', sorted(PROPERTIES.items()))
def test_property_contract(graph, name, pair):
    term = E[name]
    assert (term, RDF.type, OWL.ObjectProperty) in graph
    assert list(graph.objects(term, RDFS.domain)) == [E[pair[0]]]
    assert list(graph.objects(term, RDFS.range)) == [E[pair[1]]]
    assert len(list(graph.objects(term, RDFS.label))) == 1
    assert len(list(graph.objects(term, RDFS.comment))) == 1

def test_signature_exact_and_no_previous_redeclarations(graph, previous):
    assert signature(graph, OWL.Class) == {E[x] for x in CLASSES}
    assert signature(graph, OWL.ObjectProperty) == {E[x] for x in PROPERTIES}
    assert signature(graph, OWL.DatatypeProperty) == set()
    for old in previous:
        for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
            assert not signature(graph,kind) & signature(old,kind)

def test_all_de_class_references_resolve_locally(graph, previous):
    union = Graph()
    for old in previous: union += old
    refs = {E[p] for p in CLASSES.values()} | {E[k] for pair in PROPERTIES.values() for k in pair}
    for ref in refs - signature(graph,OWL.Class):
        if ref.split('/')[-1].startswith('Development'):
            assert (ref, RDF.type, OWL.Class) in union, f'Unresolved prior DE class {ref}'

def test_complete_repo_external_reuse(graph):
    # Deliberately strict: no special casing of missing repository files or external W3ID.
    expected = {
      'Entity':'ontology/foundations/entity.ttl',
      'InformationContent':'ontology/foundations/entity.ttl',
      'Context':'ontology/foundations/entity.ttl',
      'SourceVersion':'ontology/foundations/context.ttl',
      'EvidenceItem':'ontology/foundations/context.ttl',
      'ModelSpecification':'ontology/foundations/context.ttl',
      'Proposition':'ontology/foundations/epistemology.ttl',
      'EconomicMechanismRecord':'ontology/core/decisions.ttl',
      'EconomicMeasurementRecord':'ontology/core/measurement.ttl',
      'InstitutionalRule':'ontology/core/agents.ttl',
      'InternationalFundingArrangementDescription':'ontology/domains/international-economics-finance/international-financial-markets-exposures.ttl',
      'ProductionStructureDescription':'ontology/domains/international-economics-finance/trade-production-networks.ttl',
      'TradeProductionComparison':'ontology/domains/international-economics-finance/trade-production-networks.ttl',
      'PublicFinanceArrangementSpecification':'ontology/domains/public-economics/public-finance-arrangements.ttl',
      'ContingentFinancialSupportSpecification':'ontology/domains/financial-support/contingent-financial-support.ttl',
      'TechnologyAdoptionAccount':'ontology/domains/industrial-organisation/industrial-organisation-dynamics.ttl',
    }
    for term,path in expected.items():
        source=ROOT / path
        assert source.is_file(), f'Missing full EFFO prerequisite: {source}'
        other=Graph().parse(source, format='turtle')
        assert (E[term], RDF.type, OWL.Class) in other, f'Incorrect EFFO reference {term} in {source}'

def test_owl_dl_syntactic_guardrails(graph):
    for term in signature(graph, OWL.Class):
        assert not (term, RDF.type, OWL.ObjectProperty) in graph
    forbidden = (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
                 OWL.propertyChainAxiom, OWL.hasKey, OWL.disjointUnionOf,
                 OWL.inverseOf, OWL.oneOf)
    assert not any(list(graph.triples((None, p, None))) for p in forbidden)
    for kind in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,
                 OWL.TransitiveProperty, OWL.Restriction):
        assert not list(graph.subjects(RDF.type,kind))
    assert not list(graph.triples((None, RDF.type, OWL.NamedIndividual)))

def test_positive_rdfs_inference_and_non_truth(graph,previous):
    ex = Namespace('urn:effo:de7:example:')
    g=Graph(); g+=graph
    for old in previous: g+=old
    g.add((ex.aid_account, E.developmentAssistanceAccountProvider, ex.donor))
    g.add((ex.aid_account, E.developmentAssistanceAccountMeasure, ex.grant_equivalent))
    g.add((ex.assessment, E.developmentExternalVulnerabilityAssessmentEvidence, ex.uncertain_evidence))
    entailed=rdfs_step(g)
    assert (ex.aid_account,RDF.type,E.DevelopmentAssistanceAccount) in entailed
    assert (ex.aid_account,RDF.type,E.InformationContent) in entailed
    assert (ex.grant_equivalent,RDF.type,E.EconomicMeasurementRecord) in entailed
    assert (ex.assessment,RDF.type,E.DevelopmentExternalVulnerabilityAssessment) in entailed
    assert (ex.assessment,RDF.type,E.DevelopmentDiagnosticAssessment) in entailed
    assert not list(entailed.triples((ex.aid_account,E.hasDisbursedAid,None)))
    assert not list(entailed.triples((ex.assessment,E.hasExperiencedCrisis,None)))

def test_unseen_cross_domain_mechanisms_and_rival_explanations(graph):
    ex=Namespace('urn:effo:de7:unseen:')
    kg=Graph(); kg+=graph
    for mechanism in (ex.ai_enabled_crop_knowledge,ex.community_energy_licences,ex.supply_chain_learning):
        kg.add((ex.comparison,E.developmentExternalMechanismComparisonCandidate,mechanism))
    kg.add((ex.technology_path,E.developmentTechnologyDiffusionAccountTechnology,ex.ai_enabled_crop_knowledge))
    kg.add((ex.technology_path,E.developmentTechnologyDiffusionAccountClaim,ex.effect_is_conditional))
    kg.add((ex.environment,E.developmentEnvironmentalConstraintAssessmentEnvironmentClaim,ex.drought_scenario_claim))
    kg.add((ex.exchange,E.developmentExternalExchangeAccountClaim,ex.trade_gain_hypothesis))
    assert len(set(kg.objects(ex.comparison,E.developmentExternalMechanismComparisonCandidate))) == 3
    assert not list(kg.triples((None,E.causesDevelopment,None)))
    assert not list(kg.triples((None,E.establishedTradeGain,None)))

def test_aid_eligibility_not_disbursement_or_effect(graph):
    ex=Namespace('urn:effo:de7:aid:')
    kg=Graph();kg+=graph
    kg.add((ex.proposed_grant,E.developmentAssistanceAccountEligibilityRule,ex.dac_2026_rule))
    kg.add((ex.proposed_grant,E.developmentAssistanceAccountClaim,ex.oda_classification_claim))
    kg.add((ex.proposed_grant,E.developmentAssistanceAccountClaim,ex.not_yet_disbursed_claim))
    assert len(set(kg.objects(ex.proposed_grant,E.developmentAssistanceAccountClaim))) == 2
    assert not list(kg.triples((None,E.disbursedTo,None)))
    assert not list(kg.triples((None,E.improvesWelfare,None)))

def test_climate_finance_no_automatic_legal_compliance(graph):
    ex=Namespace('urn:effo:de7:climate:')
    kg=Graph();kg+=graph
    kg.add((ex.climate_pledge,E.developmentAssistanceAccountSource,ex.paris_agreement_version))
    kg.add((ex.climate_pledge,E.developmentAssistanceAccountClaim,ex.pledge_claim))
    kg.add((ex.environment,E.developmentEnvironmentalConstraintAssessmentEnvironmentContext,ex.vulnerable_coastal_context))
    assert not list(kg.triples((None,E.isCompliantWithParisAgreement,None)))
    assert not list(kg.triples((None,E.hasPaidClimateFinance,None)))

def test_technology_transfer_not_productivity_increase(graph):
    ex=Namespace('urn:effo:de7:tech:')
    kg=Graph();kg+=graph
    kg.add((ex.pathway,E.developmentTechnologyDiffusionAccountAdoption,ex.adoption_proposal))
    kg.add((ex.pathway,E.developmentTechnologyDiffusionAccountClaim,ex.productivity_hypothesis))
    assert not list(kg.triples((None,E.realisedProductivityIncrease,None)))
    assert not list(kg.triples((None,E.innovationOccurred,None)))

def test_orthogonal_criteria_prevent_collapse(graph):
    ex=Namespace('urn:effo:de7:alternatives:')
    kg=Graph();kg+=graph
    for option in (ex.solar_microgrid,ex.diesel_power,ex.no_intervention):
        kg.add((ex.assessment,E.developmentSustainabilityTradeoffAssessmentAlternative,option))
    for criterion in (ex.household_access,ex.fiscal_cost,ex.biodiversity,ex.reliability):
        kg.add((ex.assessment,E.developmentSustainabilityTradeoffAssessmentCriterion,criterion))
    assert len(set(kg.objects(ex.assessment,E.developmentSustainabilityTradeoffAssessmentAlternative))) == 3
    assert len(set(kg.objects(ex.assessment,E.developmentSustainabilityTradeoffAssessmentCriterion))) == 4
    assert not list(kg.triples((ex.assessment,E.isUniversallyOptimal,None)))
