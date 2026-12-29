"""Confirm the declared vocabulary used in the comparison of subject areas."""
from pathlib import Path
import sys

from rdflib import Graph, Namespace
from rdflib.namespace import OWL, RDF, RDFS

ontology = Graph().parse(Path(sys.argv[1]) / "effo-complete.ttl", format="turtle")
e = Namespace("https://w3id.org/effo/")
classes_by_domain = {
    "Digital finance": (
        "SmartContractCodeSpecification", "SmartContractExecutionAccount",
        "SmartContractExecutionOccurrence", "LiquidityPoolArrangementAccount",
        "CentralBankDigitalMoneyProposal",
    ),
    "Actuarial science": (
        "ClaimDevelopmentObservationAccount", "UnpaidClaimEstimate",
        "ClaimsReserveAdequacyAssessment", "LongevityExperienceAccount",
        "MortalityImprovementModelAccount",
    ),
    "Behavioural economics": (
        "AttentionAllocationRecord", "HeuristicProcedureSpecification",
        "BeliefRevisionAccount",
    ),
    "Law and economics": ("ContractTermsAccount", "ContractPerformanceAccount", "RemedyAccount"),
    "Health economics": (
        "HealthEconomicComparisonAccount", "HealthEconomicAlternativeAccount",
        "HealthCostAccount", "HealthOutcomeMeasureAccount",
    ),
}
for domain, terms in classes_by_domain.items():
    for term in terms:
        assert (e[term], RDF.type, OWL.Class) in ontology, (domain, term)
for role in (e.healthComparisonCandidateAlternative, e.healthComparisonReferenceAlternative):
    assert (role, RDF.type, OWL.ObjectProperty) in ontology
    assert (role, RDFS.domain, e.HealthEconomicComparisonAccount) in ontology
    assert (role, RDFS.range, e.HealthEconomicAlternativeAccount) in ontology
print("Verified the specialist vocabulary in all five rows of the domain table.")
