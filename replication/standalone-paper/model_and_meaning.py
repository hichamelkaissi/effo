"""Inspect local adoption of price differentiability and the demand curation boundary."""
import argparse
import json
import sys
from pathlib import Path

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, RDFS

E = Namespace("https://w3id.org/effo/")
X = Namespace("urn:production:paper:")
D = Namespace("urn:demand:")
G = Namespace("urn:effo:gate:")


def inspect(root):
    sys.path.insert(0, str(root))
    from scripts.epistemic_gate import decide

    graph = Graph().parse(root / "effo-complete.ttl", format="turtle")
    children = sorted(str(subject).removeprefix(str(E))
                      for subject in graph.subjects(RDFS.subClassOf, E.ModelParameterSpecification))
    expected_children = ["FinancialNetworkStrategicBankParameters", "RamseyParameter", "SolowGrowthParameter"]
    assert children == expected_children

    models = {}
    for model, setting, assessment in ((X.smooth, X.positivePrices, "adopted"),
                                       (X.discrete, X.priceTie, "rejected"),
                                       (X.discrete, X.priceTie, None)):
        prefix = "smooth" if model == X.smooth else "discrete"
        rule, app, review = (X[prefix + suffix] for suffix in ("Rule", "Application", "Review"))
        data = Graph()
        for triple in ((app, RDF.type, E.ProductionRuleApplication),
                       (app, RDF.type, E.ConditionalRuleApplicationAssessment),
                       (app, E.ruleApplicationAssessmentModel, model),
                       (app, E.ruleApplicationAssessmentContext, setting),
                       (app, E.ruleApplicationAssessmentRule, rule),
                       (app, E.ruleApplicationCandidateConclusion, X.useCostGradient),
                       (app, E.ruleApplicationPremiseAssessment, review),
                       (rule, RDF.type, E.ScopedInferenceRule),
                       (rule, E.ruleSpecification, model), (rule, E.ruleContext, setting),
                       (rule, E.rulePremise, X.differentiabilityAtPrice),
                       (rule, E.ruleConclusion, X.useCostGradient),
                       (review, RDF.type, E.AssumptionAssessment),
                       (review, E.modelAssumptionAssessment, model),
                       (review, E.assessedProposition, X.differentiabilityAtPrice)):
            data.add(triple)
        if assessment is not None:
            data.add((review, E.assumptionDisposition, Literal(assessment)))
        result = decide(data, "model", X.useCostGradient, setting, app)
        models[assessment or "unassessed"] = result["decision"]
    assert models == {"adopted": "allow-conditionally", "rejected": "blocked-for-application",
                      "unassessed": "unresolved"}

    path = root / "validation/examples/epistemology/demand_meaning_comparison.ttl"
    demand = Graph().parse(path, format="turtle")
    args = ("contradiction", D.papersDisagree, D.reviewSetting, D.comparison)
    original = decide(demand, *args)["decision"]
    measures_before = set(demand.subject_objects(G.operationalMeasure))
    demand.set((D.comparison, G.meaningOutcome, Literal("equivalent")))
    demand.set((D.comparison, G.meaningRationale,
                Literal("Both authors call the measure demand, so units purchased and spending are equivalent.")))
    demand.set((D.comparison, G.findingRelation, Literal("contradiction")))
    after = decide(demand, *args)["decision"]
    assert measures_before == set(demand.subject_objects(G.operationalMeasure))
    assert (original, after) == ("unresolved", "allow-as-contradiction")
    return dict(parameter_classes=children, model_decisions=models,
                reviewed_comparison=original, erroneous_curation=after)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path, help="EFFO checkout at 11f655e626c7")
    print(json.dumps(inspect(parser.parse_args().repository.resolve()), indent=2))
