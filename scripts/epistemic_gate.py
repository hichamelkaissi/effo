"""Decide a structured proposed use against a separately reviewed Turtle snapshot."""
import argparse
import json

from rdflib import Graph, Literal, RDF, URIRef

from scripts.scoped_conditional_reasoning import E, _single_iri


def status(graph, record, predicate):
    values = set(graph.objects(record, predicate))
    if len(values) == 1:
        value = values.pop()
        if isinstance(value, Literal):
            return str(value)
    return None


def decide(graph, use, proposition, scope, record, *, explain=False):
    """scope is the cited source version for attribution, the review context otherwise."""
    grounds = {record}
    limitations = set()

    premises = {}
    evidence = {}
    challenges = set()
    warrants = {}
    model = None

    def result(decision, reason):
        answer = {"decision": decision, "reason": reason, "use": use,
                "proposition": str(proposition), "scope": str(scope),
                "grounds": sorted(map(str, grounds)), "limitations": sorted(limitations)}
        if explain:
            answer.update(record=str(record), model=str(model) if model is not None else None,
                          premises=premises, evidence=evidence, warrants=warrants,
                          challenges=sorted(map(str, challenges)))
        return answer

    def one(subject, predicate):
        return _single_iri(graph, subject, predicate)

    def typed(subject, cls):
        return (subject, RDF.type, cls) in graph

    if use == "attribution":
        if not typed(record, E.AssertionRecord) or one(record, E.assertsContent) != proposition:
            return result("unresolved", "Missing exact assertion of this proposition.")
        for provenance in graph.objects(record, E.hasProvenance):
            if (typed(provenance, E.ProvenanceRecord) and typed(scope, E.SourceVersion)
                    and one(provenance, E.sourceVersion) == scope):
                grounds.update((provenance, scope))
                return result("allow-as-attributed", "The reviewed assertion cites this source version.")
        return result("unresolved", "Missing matching source-version provenance.")

    if use == "model":
        model = one(record, E.ruleApplicationAssessmentModel)
        rule = one(record, E.ruleApplicationAssessmentRule)
        if (not typed(record, E.ConditionalRuleApplicationAssessment) or model is None or rule is None
                or one(record, E.ruleApplicationCandidateConclusion) != proposition
                or one(record, E.ruleApplicationAssessmentContext) != scope
                or not typed(rule, E.ScopedInferenceRule)
                or one(rule, E.ruleSpecification) != model or one(rule, E.ruleContext) != scope
                or one(rule, E.ruleConclusion) != proposition):
            return result("unresolved", "No matching scoped rule and application assessment.")
        grounds.update((model, rule))
        required = set(graph.objects(rule, E.rulePremise))
        states = {p: set() for p in required}
        for assessment in graph.objects(record, E.ruleApplicationPremiseAssessment):
            premise = one(assessment, E.assessedProposition)
            if (premise in required and typed(assessment, E.AssumptionAssessment)
                    and one(assessment, E.modelAssumptionAssessment) == model):
                grounds.update((assessment, premise))
                states[premise].add(status(graph, assessment, E.assumptionDisposition))
        premises.update({str(term): sorted(value for value in states[term] if value is not None)
                         for term in sorted(required, key=str)})
        if any("rejected" in values for values in states.values()):
            return result("blocked-for-application", "A required premise has a recorded rejection.")
        overall = set(map(str, graph.objects(record, E.premiseApplicabilityStatus)))
        if (not required or any(values != {"adopted"} for values in states.values())
                or overall - {"assumptions-satisfied"}):
            return result("unresolved", "The record lacks consistent adoption of all required premises.")
        return result("allow-conditionally", "All required premises are adopted within this application.")

    if use != "empirical-cause":
        raise ValueError(f"Unknown proposed use: {use}")
    # A single, current review snapshot is supplied by the caller. A generic
    # evidential warrant alone cannot license an empirical causal use.
    if (not typed(record, E.GuardianEpistemicDisposition)
            or one(record, E.guardianDispositionProposition) != proposition
            or one(record, E.guardianDispositionContext) != scope
            or status(graph, record, E.guardianDispositionStatus) != "supported"):
        return result("unresolved", "No supported disposition for this proposition and context.")
    reviews = {r for r in graph.subjects(E.guardianDispositionProposition, proposition)
               if (r, E.guardianDispositionContext, scope) in graph}
    if any(status(graph, r, E.guardianDispositionStatus) != "supported" for r in reviews):
        grounds.update(reviews)
        return result("unresolved", "The snapshot contains competing or incomplete dispositions.")
    reviewed_warrants = set(graph.objects(record, E.guardianDispositionWarrant))
    if not reviewed_warrants:
        return result("unresolved", "No reviewed causal-identification warrant.")
    for warrant in sorted(reviewed_warrants, key=str):
        grounds.add(warrant)
        limitations.update(map(str, graph.objects(warrant, E.guardianWarrantLimitation)))
        warrant_premises = set(graph.objects(warrant, E.guardianWarrantPremise))
        warrants[str(warrant)] = sorted(map(str, warrant_premises))
        grounds.update(warrant_premises)
        challenges.update(graph.subjects(E.guardianChallengeWarrant, warrant))
        grounds.update(challenges)
        items = set(graph.objects(warrant, E.guardianWarrantEvidence))
        if explain:
            for item in sorted(items, key=str):
                source = one(item, E.evidenceSource)
                if typed(item, E.EvidenceItem) and source is not None and typed(source, E.SourceVersion):
                    evidence[str(item)] = str(source)
        if (challenges or not typed(warrant, E.GuardianInferenceWarrant)
                or not typed(warrant, E.CausalIdentificationArgument)
                or one(warrant, E.guardianWarrantConclusion) != proposition
                or one(warrant, E.guardianWarrantContext) != scope
                or status(graph, warrant, E.guardianWarrantDisposition) != "supported"
                or not warrant_premises or not items):
            return result("unresolved", "A warrant lacks causal grounds or has a recorded challenge.")
        for item in sorted(items, key=str):
            source = one(item, E.evidenceSource)
            if source is None or not typed(source, E.SourceVersion) or not typed(item, E.EvidenceItem):
                return result("unresolved", "Warrant evidence lacks identifiable source-version provenance.")
            grounds.update((item, source))
    return result("allow-as-reviewed", "Report the causal assessment within its reviewed scope.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", help="Locally reviewed Turtle graph")
    parser.add_argument("use", choices=("attribution", "model", "empirical-cause"))
    for field in ("proposition", "scope", "record"):
        parser.add_argument(field, type=URIRef)
    args = parser.parse_args()
    graph = Graph().parse(args.snapshot, format="turtle")
    print(json.dumps(decide(graph, args.use, args.proposition, args.scope, args.record), indent=2))


if __name__ == "__main__":
    main()
