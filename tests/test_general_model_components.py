"""Cross-model retrieval without conflating a model and its outputs."""
from rdflib import Namespace, RDF, RDFS, OWL
from scripts.effo_migrate import catalog, read_schema

E = Namespace("https://w3id.org/effo/")


def test_model_component_generalisations_in_authoring_closure():
    graph = read_schema([catalog()["entry_points"]["lean"]], "lean")
    pairs = [
        (E.SolowSwanModel, E.GrowthModelSpecification),
        (E.RamseyCassKoopmansModel, E.GrowthModelSpecification),
        (E.DiamondOverlappingGenerationsModel, E.GrowthModelSpecification),
        (E.SolowDynamicLaw, E.DynamicLawSpecification),
        (E.RamseyDynamicEquation, E.DynamicLawSpecification),
        (E.DiamondCapitalLaw, E.DynamicLawSpecification),
        (E.SolowGrowthParameter, E.ModelParameterSpecification),
        (E.RamseyParameter, E.ModelParameterSpecification),
        (E.RamseyEulerCondition, E.ModelOptimalityCondition),
        (E.DiamondEulerCondition, E.ModelOptimalityCondition),
        (E.DiamondBudgetConstraint, E.ModelFeasibilityConstraint),
        (E.RamseyFeasibilityConstraint, E.ModelFeasibilityConstraint),
        (E.FinancialNetworkENModel, E.FinancialNetworkPaymentModel),
        (E.FinancialNetworkStrategicRepaymentModel, E.FinancialNetworkPaymentModel),
        (E.FinancialNetworkStrategicBankParameters, E.ModelParameterSpecification),
        (E.FinancialNetworkStressTransmissionHypothesis, E.RiskTransmissionSpecification),
    ]
    for child, parent in pairs:
        assert (parent, RDF.type, OWL.Class) in graph
        assert parent in set(graph.transitive_objects(child, RDFS.subClassOf))
        assert child not in set(graph.transitive_objects(parent, RDFS.subClassOf))
    for component in (E.FinancialNetworkENCandidate, E.FinancialNetworkENNodePayment,
                      E.FinancialNetworkStrategicCandidate, E.FinancialNetworkStrategicNodeDecision):
        assert E.FinancialNetworkPaymentModel not in set(graph.transitive_objects(component, RDFS.subClassOf))
