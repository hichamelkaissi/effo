import pytest
from owlrl import DeductiveClosure, RDFS_Semantics
from rdflib import Graph, Namespace, RDF, RDFS


EFFO = Namespace("https://w3id.org/effo/")
CASE = Namespace("urn:effo:domain-competency:")

# For each domain, an independently specified classification consumers can use
# in queries over a new record and a similarly situated, more general record.
DOMAIN_COMPETENCIES = {
    "accounting": ("AccountingTaggedFact", "InformationContent"),
    "actuarial-finance-insurance": ("InsuranceCapitalAdequacyAssessment", "EvidenceAssessment"),
    "asset-pricing": ("PricingMechanismRecord", "EconomicMechanismRecord"),
    "banking": ("FundingLiquidityScenarioSpecification", "InformationContent"),
    "behavioural-economics": ("ChoiceFrameSpecification", "ChoiceEnvironmentSpecification"),
    "corporate-finance": ("ResourceAllocationSpecification", "InformationContent"),
    "derivatives": ("ForwardArrangement", "EconomicAgreement"),
    "development-economics": ("DevelopmentEnvironmentalConstraintAssessment", "DevelopmentConstraintAssessment"),
    "economic-geography-and-spatial-economics": ("EconomicAccessibilityAssessment", "SpatialAccessibilityAssessment"),
    "energy-natural-resource-economics": ("ElectricityMarket", "EnergyMarket"),
    "entrepreneurial-finance": ("EntrepreneurialFinanceAccessAssessment", "EntrepreneurialFinanceAccount"),
    "environmental-climate-economics": ("ClimateRiskSituationSpecification", "RiskSituationSpecification"),
    "financial-institutions-regulation": ("InstitutionalFunctionSpecification", "InformationContent"),
    "financial-instruments-markets": ("ClearingSettlementSpecification", "InformationContent"),
    "financial-mathematics": ("FinancialArbitrageAssessment", "FinancialMathematicalValidationAssessment"),
    "financial-networks": ("FinancialNetworkENModel", "ModelSpecification"),
    "financial-support": ("ContingentFinancialSupportSpecification", "InformationContent"),
    "financial-technology-digital-finance": ("CrowdfundingArrangementAccount", "AlternativeFinanceArrangementAccount"),
    "fixed-income-credit": ("ObligationPerformanceAssessment", "EvidenceAssessment"),
    "game-theory": ("AgentKnowledgeAttribution", "InformationContent"),
    "health-economics": ("HealthEconomicEvaluation", "HealthEconomicAssessment"),
    "household-finance": ("HouseholdDebtAccount", "HouseholdFinancialPositionAccount"),
    "industrial-organisation": ("CompetitionPolicyInquiry", "IndustrialOrganisationInquiry"),
    "information-economics-and-mechanism-design": ("InformationAsymmetryAccount", "InformationStructureAccount"),
    "institutional-economics-economic-history": ("HistoricalCounterfactualAssessment", "EvidenceAssessment"),
    "international-economics-finance": ("ExpectedExchangeRateDescription", "InternationalRelativeComparisonDescription"),
    "labour-economics": ("CollectiveLabourAgreementDescription", "LabourContractDescription"),
    "law-and-economics": ("LegalSystemAccount", "InstitutionalConfigurationAccount"),
    "machine-learning": ("MachineLearningActivity", "Occurrence"),
    "macroeconomics": ("DiamondConditionalClaim", "MacroTheoreticalClaim"),
    "market-microstructure": ("ExecutionEvaluationRecord", "InformationContent"),
    "microeconomics": ("ConsumerExpenditureMinimisation", "OptimisationProblem"),
    "monetary-economics": ("CentralBankOperationAssessmentSpecification", "InformationContent"),
    "political-economy": ("PoliticalBargainingAccount", "CollectiveDecisionAccount"),
    "public-economics": ("CollectiveProvisionAssessmentSpecification", "InformationContent"),
    "real-estate-urban-economics": ("RealEstateMarket", "Market"),
    "risk-management": ("RiskAggregationSpecification", "InformationContent"),
    "statistics": ("StatisticalSample", "Entity"),
    "systemic-risk-and-financial-contagion": ("SystemicLiquidityStressAssessment", "SystemicRiskAssessment"),
}


def test_each_published_domain_has_a_competency_case(ontology_modules):
    domains = {path.split("/")[2] for path in ontology_modules if path.startswith("ontology/domains/")}
    assert domains == DOMAIN_COMPETENCIES.keys()


@pytest.mark.parametrize("domain", DOMAIN_COMPETENCIES)
def test_domain_knowledge_generalises_without_reverse_typing(domain, ontology_modules, schema_for):
    specialised, broader = (EFFO[name] for name in DOMAIN_COMPETENCIES[domain])
    roots = [
        path
        for path, graph in ontology_modules.items()
        if path.startswith(f"ontology/domains/{domain}/") and next(graph.objects(specialised, RDFS.subClassOf), None)
    ]
    assert roots, f"No module in {domain} supplies the classification of {specialised}"
    schema = schema_for(*roots)
    data = Graph()
    for seed in (specialised, broader):
        for ancestor in schema.transitive_objects(seed, RDFS.subClassOf):
            for parent in schema.objects(ancestor, RDFS.subClassOf):
                data.add((ancestor, RDFS.subClassOf, parent))
    data.add((CASE.specialisedRecord, RDF.type, specialised))
    data.add((CASE.generalRecord, RDF.type, broader))

    DeductiveClosure(RDFS_Semantics).expand(data)

    assert (CASE.specialisedRecord, RDF.type, broader) in data
    assert (CASE.generalRecord, RDF.type, specialised) not in data
