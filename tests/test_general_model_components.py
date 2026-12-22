"""Named model families and open-world, independently identifiable components."""
from rdflib import Dataset, Literal, Namespace, OWL, RDF, RDFS

from scripts.authoring_generalisation import EFFO as E, VOCAB
from scripts.effo_migrate import catalog, generalise, read_schema

EX = Namespace("urn:effo:test:model:")


def test_models_conditions_and_calibrations_are_distinct():
    graph = read_schema([catalog()["entry_points"]["lean"]], "lean")
    data = Dataset()
    cases = data.default_context
    pairs = ((EX.r1, E.RamseyCassKoopmansModel, E.GrowthModelSpecification),
             (EX.r2, E.RamseyCassKoopmansModel, E.GrowthModelSpecification),
             (EX.d, E.DiamondOverlappingGenerationsModel, E.GrowthModelSpecification),
             (EX.s, E.SolowSwanModel, E.GrowthModelSpecification),
             (EX.e, E.FinancialNetworkENModel, E.FinancialNetworkPaymentModel),
             (EX.strategic, E.FinancialNetworkStrategicRepaymentModel, E.FinancialNetworkPaymentModel),
             (EX.euler1, E.RamseyEulerCondition, E.ModelOptimalityCondition),
             (EX.euler2, E.DiamondEulerCondition, E.ModelOptimalityCondition),
             (EX.boundary, E.RamseyTransversalityCondition, E.ModelOptimalityCondition),
             (EX.law, E.DiamondCapitalLaw, E.DynamicLawSpecification),
             (EX.budget, E.DiamondBudgetConstraint, E.ModelFeasibilityConstraint),
             (EX.vector, E.FinancialNetworkENCandidate, E.CandidateDescription))
    for node, old, _ in pairs:
        cases.add((node, RDF.type, old))
    cases.add((EX.r1, EX.calibration, Literal("sample A")))
    cases.add((EX.r2, EX.calibration, Literal("sample B")))
    # A retained data property supplies the component type without an explicit type assertion.
    cases.add((EX.implicit, E.ramseyBoundaryText, Literal("limiting marginal value")))
    generalise(data)
    for node, old, target in pairs:
        assert (old, RDF.type, OWL.Class) not in graph
        assert (target, RDF.type, OWL.Class) in graph and (node, RDF.type, target) in cases
    assert (EX.implicit, RDF.type, E.ModelOptimalityCondition) in cases
    assert set(cases.objects(EX.r1, EX.calibration)) != set(cases.objects(EX.r2, EX.calibration))
    family = VOCAB["family/ramsey-cass-koopmans"]
    assert (family, RDF.type, E.ModelFamily) in graph
    def qualifiers(node):
        return {(scope, topic) for c in cases.objects(node, E.hasClassification)
                for scope in cases.objects(c, E.classificationScope) for topic in cases.objects(c, E.classificationTopic)}
    assert (family, VOCAB["topic/euler-condition"]) in qualifiers(EX.euler1)
    assert (family, VOCAB["topic/transversality-condition"]) in qualifiers(EX.implicit)
    assert qualifiers(EX.boundary).isdisjoint(qualifiers(EX.euler1))
    assert (EX.vector, RDF.type, E.PaymentActivity) not in cases
    assert (EX.vector, RDF.type, E.FinancialNetworkPaymentModel) not in cases
    assert not list(cases.triples((None, OWL.sameAs, None)))
