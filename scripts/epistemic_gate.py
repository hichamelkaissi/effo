"""Decide a structured proposed use against a separately reviewed Turtle snapshot."""
import argparse
from functools import partial
import json

from rdflib import Graph, Literal, RDF, URIRef, XSD

from scripts.evidence_review import USES, evaluate
from scripts.scoped_conditional_reasoning import E, _single_iri
from scripts.validate_expressions import iri


def status(graph, record, predicate):
    values = set(graph.objects(record, predicate))
    if len(values) == 1:
        value = values.pop()
        if isinstance(value, Literal) and not value.language and value.datatype in (None, XSD.string):
            return str(value)
    return None


def decide(graph, use, proposition, scope, record, *, explain=False, evaluation_context=None,
           strict_fidelity=False):
    from scripts.faithfulness import review_gate, assess
    if use == "attribution":
        return review_gate(graph, _decide(graph, use, proposition, scope, record, explain=explain),
                           record, scope, evaluation_context)
    # Inspect only explicitly reported evidence-to-source dependencies.
    result = _decide(graph, use, proposition, scope, record, explain=True, strict_fidelity=strict_fidelity)
    checks = {}
    material = {**result.get("evidence", {}), **result.get("bridge_evidence", {}),
                **result.get("supporting_evidence", {})}
    for item, source in material.items():
        if not isinstance(source, str):
            continue
        target, reference = URIRef(item), URIRef(source)
        if (target, RDF.type, E.EvidenceItem) not in graph or (reference, RDF.type, E.SourceVersion) not in graph:
            continue
        if _single_iri(graph, target, E.evidenceSource) != reference:
            continue
        checks[item] = assess(graph, target, reference, scope)
    if checks:
        result["evidence_faithfulness"] = checks
        allowed = {"faithful"} if strict_fidelity else {"faithful", "unassessed"}
        defects = {item: check for item, check in checks.items() if check["status"] not in allowed}
        if defects and result["decision"].startswith("allow-"):
            result["decision"] = "unresolved"
            result["reason"] = "A reported evidence dependency has a material encoding faithfulness defect."
            result["grounds"] = sorted(set(result["grounds"]) | defects.keys()
                                       | {r["record"] for check in defects.values() for r in check["reviews"]})
    if not explain:
        keys = {"decision", "reason", "use", "proposition", "scope", "grounds", "limitations", "evidence_faithfulness"}
        return {k: v for k, v in result.items() if k in keys}
    return result


def _decide(graph, use, proposition, scope, record, *, explain=False, strict_fidelity=False):
    """scope is the cited source version for attribution, the review context otherwise."""
    if use not in USES:
        raise ValueError(f"Unknown proposed use: {use}")
    if use not in {"model", "attribution"}:
        return evaluate(graph, use, proposition, scope, record, explain,
                        partial(decide, strict_fidelity=strict_fidelity), strict_fidelity=strict_fidelity)
    grounds = {record}
    limitations = set()

    premises = {}
    evidence = {}
    challenges = set()
    warrants = {}
    dependencies = set()
    model = None

    def result(decision, reason):
        answer = {"decision": decision, "reason": reason, "use": use,
                "proposition": str(proposition), "scope": str(scope),
                "grounds": sorted(map(str, grounds)), "limitations": sorted(limitations)}
        if explain:
            answer.update(record=str(record), model=str(model) if model is not None else None,
                          premises=premises, evidence=evidence, warrants=warrants,
                          challenges=sorted(map(str, challenges)), material_records=sorted(map(str, dependencies)))
        return answer

    def one(subject, predicate):
        return _single_iri(graph, subject, predicate)

    def typed(subject, cls):
        return (subject, RDF.type, cls) in graph

    if use == "attribution":
        if not typed(record, E.AssertionRecord) or one(record, E.assertsContent) != proposition:
            return result("unresolved", "Missing exact assertion of this proposition.")
        review = set(graph.objects(record, E.reviewStatus))
        if review == {E.Candidate}:
            return result("held-for-review", "The assertion is a candidate awaiting review.")
        if review == {E.Rejected}:
            return result("blocked-rejected", "The assertion was rejected.")
        if review != {E.Approved}:
            return result("unresolved", "The assertion has no unambiguous approval.")
        declared = set(graph.objects(record, E.representationSource))
        if declared and (scope not in declared or not all(typed(source, E.SourceVersion) for source in declared)):
            return result("unresolved", "The nominated source version conflicts with the recorded attribution.")
        for provenance in sorted(graph.objects(record, E.hasProvenance), key=str):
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
        dependencies.update((model, rule))
        required = set(graph.objects(rule, E.rulePremise))
        if proposition in required or not all(map(iri, required)):
            return result("unresolved", "The rule has a circular conclusion or malformed premise.")
        dependencies.update(required)
        states = {p: set() for p in required}
        for assessment in graph.objects(record, E.ruleApplicationPremiseAssessment):
            premise = one(assessment, E.assessedProposition)
            if (premise in required and typed(assessment, E.AssumptionAssessment)
                    and one(assessment, E.modelAssumptionAssessment) == model
                    and one(assessment, E.hasScopeContext) == scope):
                grounds.update((assessment, premise))
                states[premise].add(status(graph, assessment, E.assumptionDisposition))
                dependencies.add(assessment)
        premises.update({str(term): sorted(value for value in states[term] if value is not None)
                         for term in sorted(required, key=str)})
        if any("rejected" in values for values in states.values()):
            return result("blocked-for-application", "A required premise has a recorded rejection.")
        overall = status(graph, record, E.premiseApplicabilityStatus)
        if (not required or any(values != {"adopted"} for values in states.values())
                or overall != "assumptions-satisfied"):
            return result("unresolved", "The record lacks consistent adoption of all required premises.")
        return result("allow-conditionally", "All required premises are adopted within this application.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", help="Locally reviewed Turtle graph")
    parser.add_argument("use", choices=USES)
    for field in ("proposition", "scope", "record"):
        parser.add_argument(field, type=URIRef)
    parser.add_argument("--explain", action="store_true", help="Include the reviewed arguments and their findings")
    args = parser.parse_args()
    graph = Graph().parse(args.snapshot, format="turtle")
    print(json.dumps(decide(graph, args.use, args.proposition, args.scope, args.record, explain=args.explain), indent=2))


if __name__ == "__main__":
    main()
