"""Compare source-local meanings for one reviewed conclusion and setting."""
from itertools import combinations, product

from rdflib import Namespace, RDFS, URIRef

from scripts.scoped_conditional_reasoning import E

G = Namespace("urn:effo:gate:")


def interpretation(review, node):
    """Identify the actual assertion, passage, concept and optional operational measure."""
    assertion = review.one(node, E.scopedReferentInterpretationRecordRepresentation)
    prop = review.one(node, E.scopedReferentInterpretationRecordProposition)
    context = review.one(node, E.scopedReferentInterpretationRecordContext)
    concept = review.one(node, E.scopedReferentInterpretationRecordCandidateReferent)
    source = review.one(assertion, E.representationSource)
    if (not review.typed(node, E.ScopedReferentInterpretationRecord)
            or not review.typed(assertion, E.AssertionRecord) or not prop or not context or not concept
            or review.one(assertion, E.assertsContent) != prop or not review.typed(source, E.SourceVersion)):
        return None
    passages = set()
    for provenance in review.terms(assertion, E.hasProvenance):
        locator = review.literal(provenance, E.sourceLocator)
        if (locator and review.typed(provenance, E.ProvenanceRecord)
                and review.one(provenance, E.sourceVersion) == source):
            passages.add(locator)
    if not passages:
        return None
    return dict(interpretation=str(node), assertion=str(assertion), proposition=str(prop),
                context=str(context), concept=str(concept), source=str(source), passages=sorted(passages),
                terms=sorted(map(str, review.terms(assertion, RDFS.label))),
                measures=sorted(map(str, review.terms(node, G.operationalMeasure))))


def assessed_pair(review, node, prop, scope):
    source = review.one(node, E.scopedGeneralisationAssessmentSourceInterpretation)
    target = review.one(node, E.scopedGeneralisationAssessmentTargetInterpretation)
    left, right = interpretation(review, source), interpretation(review, target)
    outcome = review.literal(node, G.meaningOutcome)
    rationale = review.literal(node, G.meaningRationale)
    condition = review.literal(node, G.meaningCondition)
    error = None
    if (not review.typed(node, E.ScopedGeneralisationAssessment)
            or review.one(node, E.scopedGeneralisationAssessmentCandidateConclusion) != prop
            or review.one(node, E.scopedGeneralisationAssessmentReviewContext) != scope):
        error = "Missing meaning assessment for this conclusion and review context."
    elif not left or not right or source == target:
        error = "The two interpretations need distinct records with passage-level source provenance."
    elif any(review.terms(node, predicate) and review.one(node, predicate) != URIRef(side["context"])
             for predicate, side in ((E.scopedGeneralisationAssessmentSourceContext, left),
                                     (E.scopedGeneralisationAssessmentTargetContext, right))):
        error = "The declared comparison settings conflict with the source-specific interpretations."
    elif not rationale or outcome not in {"equivalent", "conditional", "different", "unclear"}:
        error = "The meaning review needs a single scoped outcome and rationale."
    elif outcome == "conditional" and not condition:
        error = "The comparison needs its reviewed condition or conversion."
    elif outcome != "conditional" and review.terms(node, G.meaningCondition):
        error = "A comparison with a recorded condition needs an explicit conditional outcome."
    elif outcome in {"different", "unclear"}:
        error = f"The meanings are {outcome} for this conclusion. {rationale}"
    return dict(review=str(node), left=left, right=right, outcome=outcome, rationale=rationale,
                condition=condition, issue=error)


def check_pairs(review, nodes, prop, scope, out, required=None, *, use):
    """Each required pair identifies source-local claims, in transfer direction when applicable."""
    def endpoints(node):
        return frozenset((review.one(node, E.scopedGeneralisationAssessmentSourceInterpretation),
                          review.one(node, E.scopedGeneralisationAssessmentTargetInterpretation)))

    named_pairs = {endpoints(node) for node in nodes}
    nodes = nodes | {other for other in review.graph.subjects(E.scopedGeneralisationAssessmentCandidateConclusion, prop)
                     if review.one(other, E.scopedGeneralisationAssessmentReviewContext) == scope
                     and endpoints(other) in named_pairs}
    findings = [assessed_pair(review, node, prop, scope) for node in sorted(nodes, key=str)]
    out["meaning_reviews"] = findings
    if not findings:
        return "Cross-source comparison needs a passage-grounded meaning review."
    covered = set()
    for finding in findings:
        out["grounds"].append(finding["review"])
        left, right = finding["left"], finding["right"]
        for side in (left, right):
            if side:
                out["grounds"].extend([side["interpretation"], side["assertion"], side["source"]])
        if finding["issue"]:
            return finding["issue"]
        if use == "corroboration":
            relation_values = review.terms(URIRef(finding["review"]), G.findingRelation)
            if relation_values or left["proposition"] != right["proposition"]:
                if review.literal(URIRef(finding["review"]), G.findingRelation) != "agreement":
                    return "Independent arguments need agreement on the finding being corroborated."
        key = tuple((s["source"], s["proposition"]) for s in (left, right))
        if use == "transfer":
            if (left["context"], right["context"]) != (out["transfer"]["origin"], str(scope)):
                return "The reviewed interpretations do not match the direction and settings of the transfer."
        else:
            if left["source"] == right["source"]:
                return "A cross-source comparison requires two distinct source versions."
            key = tuple(sorted(key))
        covered.add(key)
        if finding["condition"]:
            out["limitations"].append(finding["condition"])
    if required is not None and (not required <= covered or (use != "inference" and covered != required)):
        return "The reviewed meanings do not cover the source versions and claims being combined."
    return None


def source_claims(review, evidence, default_prop):
    """Use the source-local claim when recorded, otherwise the nominated warrant conclusion."""
    return {(str(source), str(p)) for item, source in evidence.items()
            for p in (review.terms(URIRef(item), E.referencesProposition) or {default_prop})}


def cross_source_check(review, record, prop, scope, use, out):
    nodes = review.terms(record, G.meaningReview)
    if use == "corroboration":
        claims = source_claims(review, out["evidence"], prop)
        required = {tuple(sorted((a, b))) for a, b in combinations(claims, 2) if a[0] != b[0]}
    else:
        source = out["transfer"]["source"]
        origin = source_claims(review, source["evidence"], source["proposition"])
        # Formal models may have documentary provenance on the assessment or model itself.
        for node in (source["record"], source["model"]):
            if node:
                origin.update((str(v), source["proposition"]) for v in review.terms(URIRef(node), E.representationSource))
        target = source_claims(review, out["evidence"], prop)
        required = {(a, b) for a, b in product(origin, target) if a[0] != b[0] or nodes}
        if not required and not nodes:
            return None
    return check_pairs(review, nodes, prop, scope, out, required, use=use)


def documentary_comparison(review, record, prop, scope, use, out):
    """Comparable definitions alone cannot establish agreement or contradiction of findings."""
    error = check_pairs(review, {record}, prop, scope, out, use=use)
    if error:
        return error
    if any(review.literal(URIRef(pair["review"]), G.findingRelation) != use for pair in out["meaning_reviews"]):
        return f"The comparable passages lack a consistent reviewed finding of {use}."
    return None


def linked_meanings(review, source_gates, target):
    """Check cross-paper premises of an otherwise licensed inference between answer spans."""
    def claims(gate):
        prop = gate["proposition"]
        result = source_claims(review, gate["evidence"], prop)
        record = URIRef(gate["record"])
        result.update((str(source), prop) for source in review.terms(record, E.representationSource))
        return result

    target_claims = claims(target)
    required = {tuple(sorted((a, b))) for source in source_gates
                for a, b in product(claims(source), target_claims) if a[0] != b[0]}
    if not required:
        return None, None
    out = dict(grounds=[], limitations=[])
    error = check_pairs(review, review.terms(URIRef(target["record"]), G.meaningReview),
                        URIRef(target["proposition"]), URIRef(target["scope"]), out, required, use="inference")
    return error, out
